"""Provider adapter contract; implementations normalize responses into scoring.DetectorResult."""

from __future__ import annotations

import json
import os
import time
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .scoring import DetectorResult, Span, count_units, supported_script


class DetectorAdapter(Protocol):
    id: str
    label: str
    primary_capable: bool

    def ready(self) -> bool:
        """Return whether local configuration contains the provider's API key."""

    def analyze(self, text: str) -> DetectorResult:
        """Send text to the configured provider and return normalized output."""


class PangramAdapter:
    id = "pangram"
    label = "Pangram"
    primary_capable = True
    base_url = "https://text.external-api.pangram.com"

    def ready(self) -> bool:
        return bool(os.environ.get("PANGRAM_API_KEY"))

    def analyze(self, text: str) -> DetectorResult:
        if count_units(text) < 50:
            raise ValueError("Pangram 面向至少 50 词的长文本；这篇稿件太短，比例可能不稳定。")
        key = os.environ["PANGRAM_API_KEY"]
        model = os.environ.get("PANGRAM_MODEL", "pangram-4")
        task = self._request(
            "POST",
            "/task",
            key,
            {"text": text, "model": model, "public_dashboard_link": False},
        )
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not task_id:
            raise RuntimeError("Pangram did not return a task ID")

        deadline = time.monotonic() + 120
        result: dict[str, object] = {}
        while time.monotonic() < deadline:
            result = self._request("GET", f"/task/{task_id}", key)
            stage = result.get("stage")
            if stage == "STAGE_SUCCESS":
                break
            if stage == "STAGE_FAILED":
                raise RuntimeError("Pangram scan failed")
            time.sleep(2)
        else:
            raise RuntimeError("Pangram scan timed out")

        raw_windows = result.get("windows")
        if not isinstance(raw_windows, list):
            raise RuntimeError("Pangram response did not include text spans")
        spans: list[Span] = []
        for window in raw_windows:
            if not isinstance(window, dict):
                continue
            label_text = str(window.get("label", "")).casefold()
            if "assist" in label_text:
                label = "ai_assisted"
            elif "ai" in label_text:
                label = "ai_generated"
            elif "human" in label_text:
                label = "human"
            else:
                label = "unknown"
            try:
                start, end = int(window["start_index"]), int(window["end_index"])
            except (KeyError, TypeError, ValueError) as exc:
                raise RuntimeError("Pangram response did not include valid span offsets") from exc
            if end > len(text):
                raise RuntimeError("Pangram span is outside the submitted text")
            spans.append(Span(start, end, label, str(window.get("text", ""))))

        prediction = str(result.get("prediction_short", "")).casefold()
        document_label = (
            "ai_generated" if "ai" in prediction else
            "human" if "human" in prediction else
            "mixed" if "mixed" in prediction else
            "unknown" if prediction else None
        )
        return DetectorResult(
            provider=self.label,
            model_version=str(result.get("version", model)),
            spans=tuple(spans),
            document_label=document_label,
            language_supported=supported_script(text) is True,
        )

    def _request(self, method: str, path: str, key: str, payload: dict[str, object] | None = None) -> dict[str, object]:
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = Request(
            self.base_url + path,
            data=data,
            method=method,
            headers={"x-api-key": key, "Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=30) as response:
                body = json.loads(response.read())
        except HTTPError as exc:
            raise RuntimeError(f"Pangram API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError("Could not reach Pangram API") from exc
        if not isinstance(body, dict):
            raise RuntimeError("Pangram API returned an invalid response")
        return body


class GPTZeroAdapter:
    id = "gptzero"
    label = "GPTZero"
    primary_capable = False
    endpoint = "https://api.gptzero.me/v2/predict/text"

    def ready(self) -> bool:
        return bool(os.environ.get("GPTZERO_API_KEY"))

    def analyze(self, text: str) -> DetectorResult:
        if len(text) > 150_000:
            raise ValueError("GPTZero API 单次输入上限为 150,000 个字符。")
        request = Request(
            self.endpoint,
            data=json.dumps({"document": text}).encode("utf-8"),
            method="POST",
            headers={
                "x-api-key": os.environ["GPTZERO_API_KEY"],
                "Content-Type": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=60) as response:
                payload = json.loads(response.read())
        except HTTPError as exc:
            raise RuntimeError(f"GPTZero API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError("Could not reach GPTZero API") from exc
        if not isinstance(payload, dict):
            raise RuntimeError("GPTZero API returned an invalid response")
        documents = payload.get("documents")
        document = documents[0] if isinstance(documents, list) and documents else None
        if not isinstance(document, dict):
            raise RuntimeError("GPTZero response did not include a document result")
        predicted = str(document.get("predicted_class", "")).casefold()
        document_label = {
            "ai": "ai_generated",
            "ai_only": "ai_generated",
            "human": "human",
            "human_only": "human",
            "mixed": "mixed",
        }.get(predicted, "unknown")
        return DetectorResult(
            provider=self.label,
            model_version=str(payload.get("version", "default")),
            spans=(),
            document_label=document_label,
            language_supported=supported_script(text) is True,
            note="GPTZero 在此版本中仅用于整篇结论交叉检查，不参与片段比例计算。",
        )


PROVIDERS: dict[str, DetectorAdapter] = {
    PangramAdapter.id: PangramAdapter(),
    GPTZeroAdapter.id: GPTZeroAdapter(),
}


def available_providers() -> list[dict[str, object]]:
    return [
        {
            "id": provider.id,
            "label": provider.label,
            "ready": provider.ready(),
            "primary_capable": provider.primary_capable,
        }
        for provider in PROVIDERS.values()
    ]

