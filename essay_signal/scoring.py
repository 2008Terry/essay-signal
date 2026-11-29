"""Provider-neutral normalization and weighted-share calculations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import unicodedata
from typing import Literal

Label = Literal["ai_generated", "ai_assisted", "human", "unknown"]
DocumentLabel = Literal["ai_generated", "ai_assisted", "human", "mixed", "unknown"]
SIGNAL_LABELS = {"strong": "信号较强", "moderate": "信号一般", "weak": "信号较弱"}


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    label: Label
    text: str = ""


@dataclass(frozen=True)
class DetectorResult:
    provider: str
    model_version: str
    spans: tuple[Span, ...]
    document_label: DocumentLabel | None = None
    language_supported: bool = True
    note: str | None = None


def _units(text: str) -> list[tuple[int, int]]:
    """Return word-like units; CJK ideographs count as individual units."""
    units: list[tuple[int, int]] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char.isspace() or not char.isalnum():
            index += 1
            continue

        name = _unicode_name(char)
        if _is_single_char_script(name):
            units.append((index, index + 1))
            index += 1
            continue

        start = index
        index += 1
        while index < len(text):
            next_char = text[index]
            next_name = _unicode_name(next_char)
            if next_char.isalnum() and not _is_single_char_script(next_name):
                index += 1
            elif next_char in "-'’" and index + 1 < len(text) and text[index + 1].isalnum():
                index += 1
            else:
                break
        units.append((start, index))
    return units


def count_units(text: str) -> int:
    return len(_units(text))


def supported_script(text: str) -> bool | None:
    """Conservatively check writing scripts listed in the first providers' docs."""
    supported_markers = (
        "LATIN",
        "CJK UNIFIED IDEOGRAPH",
        "CJK COMPATIBILITY IDEOGRAPH",
        "HIRAGANA",
        "KATAKANA",
        "HANGUL SYLLABLE",
        "CYRILLIC",
        "ARABIC",
        "DEVANAGARI",
        "GREEK",
    )
    letters = [char for char in text if char.isalpha()]
    if not letters:
        return None
    return all(any(marker in _unicode_name(char) for marker in supported_markers) for char in letters)


def _unicode_name(char: str) -> str:
    return unicodedata.name(char, "")


def _is_single_char_script(name: str) -> bool:
    return any(
        marker in name
        for marker in (
            "CJK UNIFIED IDEOGRAPH",
            "CJK COMPATIBILITY IDEOGRAPH",
            "HIRAGANA",
            "KATAKANA",
            "HANGUL SYLLABLE",
        )
    )


def _labels_for_units(
    units: list[tuple[int, int]], spans: tuple[Span, ...]
) -> list[Label | None]:
    labels: list[Label | None] = [None] * len(units)
    for start, end, label in sorted((s.start, s.end, s.label) for s in spans):
        if start < 0 or end <= start:
            raise ValueError("检测器返回了无效的片段范围")
        for i, (unit_start, unit_end) in enumerate(units):
            if unit_start < end and unit_end > start:
                prior = labels[i]
                labels[i] = label if prior in (None, label) else "unknown"
    return labels


def _flagged(label: Label | None) -> bool:
    return label in ("ai_generated", "ai_assisted")


def _share(count: int, total: int) -> float:
    return round(count * 100 / total, 1) if total else 0.0


def calculate_report(
    text: str,
    primary: DetectorResult,
    secondary: DetectorResult,
) -> dict[str, object]:
    """Calculate primary shares and independent cross-check agreement."""
    units = _units(text)
    if not units:
        raise ValueError("正文中没有可分析的词或字词")
    primary_labels = _labels_for_units(units, primary.spans)
    secondary_labels = _labels_for_units(units, secondary.spans)

    generated = sum(label == "ai_generated" for label in primary_labels)
    assisted = sum(label == "ai_assisted" for label in primary_labels)
    denominator = len(units)

    has_secondary_spans = bool(secondary.spans)
    union = sum(_flagged(a) or _flagged(b) for a, b in zip(primary_labels, secondary_labels))
    same_category = sum(
        a == b and _flagged(a) for a, b in zip(primary_labels, secondary_labels)
    )
    segment_agreement = _share(same_category, union) if has_secondary_spans and union else None
    document_agreement = (
        primary.document_label == secondary.document_label
        if primary.document_label not in (None, "unknown")
        and secondary.document_label not in (None, "unknown")
        else None
    )

    if not primary.language_supported or not secondary.language_supported:
        signal = "weak"
    elif segment_agreement is not None:
        signal = "strong" if segment_agreement >= 70 else "moderate" if segment_agreement >= 40 else "weak"
    elif document_agreement is True:
        signal = "moderate"
    else:
        signal = "weak"

    return {
        "ai_generated_share": _share(generated, denominator),
        "ai_assisted_share": _share(assisted, denominator),
        "analyzable_units": denominator,
        "unit_label": "词 / 字词单位",
        "segment_agreement": segment_agreement,
        "document_agreement": document_agreement,
        "agreement_type": "segments" if has_secondary_spans else "document",
        "flagged_union_units": union if has_secondary_spans else None,
        "same_category_units": same_category if has_secondary_spans else None,
        "signal": signal,
        "signal_label": SIGNAL_LABELS[signal],
        "scanned_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "language": (
            "常见受支持文字体系（脚本初筛，不等同语言识别）"
            if primary.language_supported and secondary.language_supported
            else "文字体系未确认受支持；比例应谨慎解读"
        ),
        "primary": {
            "provider": primary.provider,
            "model_version": primary.model_version,
            "marked_spans": [
                {"start": span.start, "end": span.end, "label": span.label, "text": span.text}
                for span in primary.spans
                if span.label in ("ai_generated", "ai_assisted")
            ],
            "note": primary.note,
        },
        "secondary": {
            "provider": secondary.provider,
            "model_version": secondary.model_version,
            "document_label": secondary.document_label,
            "note": secondary.note,
        },
        "limitation": "这是检测器标记的文本比例，不是真实 AI 来源比例，也不能单独证明作者身份或违规。信号强弱分档是启发式一致性说明，不是经本系统校准的概率。",
    }

