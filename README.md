# Essay Signal

A local-first essay self-check that reports detector-marked text shares and cross-checks a second detector. It is designed to show detector signals, not to claim the essay's true authorship.

## Current adapters

- **Pangram** supplies located AI-generated, AI-assisted, and human spans, so it is currently the only primary-capable adapter. Its API key needs access to a text model; the app requests `pangram-4` by default and records the returned model version.
- **GPTZero** is a document-level cross-check in this version. It never contributes to the two weighted shares.
- No provider pair is preselected. Choose different services for the primary and cross-check roles in the interface.

## Principles

- One primary detector determines the weighted AI-generated-style and AI-assisted-style shares.
- A second detector is a corroboration signal only; raw vendor scores are never averaged.
- A detector-marked share is not a ground-truth estimate of how much AI wrote.
- Essay text is sent to configured external detector services only after the user chooses to analyze it. The local app does not save essay text or scan history.
- API keys stay in the local server environment and are never sent to the browser.

## Run locally

Requires Python 3.11 or newer. No third-party Python packages are needed.

In PowerShell, set the keys in the current terminal session, then run the app:

```powershell
$env:PANGRAM_API_KEY = "your-pangram-key"
$env:GPTZERO_API_KEY = "your-gptzero-key"
python -m essay_signal
```

Open <http://127.0.0.1:8765>. API keys remain in the local server process; do not put them in a committed file. Pangram calls can consume prepaid API credits. Check both providers' current limits, fees, and data policies before scanning sensitive text.

## Provider documentation

- [Pangram REST API quickstart](https://docs.pangram.com/quickstart-rest)
- [Pangram 4.1 model card and intended-use limits](https://www.pangram.com/research/model-card/pangram-4-1)
- [GPTZero API quickstart and response fields](https://docs.gptzero.me/quickstart/)
- [GPTZero API reference](https://docs.gptzero.me/api-reference/)
- [Pangram privacy policy](https://www.pangram.com/privacy-policy)
- [GPTZero API data-retention FAQ](https://support.gptzero.me/articles/3964919691-are-you-storing-data-from-api-calls)

## Humanizer detector benchmark

- [Benchmark 操作手册：流程、故障处理、当前结论与验证缺口](docs/benchmark-playbook.md)
- [Interactive HTML report](docs/humanizer-benchmark-report.html)
- [Detailed results and limitations](docs/humanizer-benchmark-results.md)
- [Five paired samples](docs/humanizer-benchmark-pairs.md) and [individual detector inputs](benchmark-inputs/README.md)

## Known limitations

- GPTZero's `mixed` document classification is not converted to either generated or assisted text; it is compared only as a distinct whole-document class.
- The agreement bands (70% and 40%) are transparent display heuristics, not thresholds calibrated against a benchmark.
- The denominator includes all lexical units in the submitted text, including headings and references. CJK characters are counted individually; the UI labels these as word/character units.
- Language is not returned consistently by both APIs. The app only checks whether the text uses scripts listed in the current provider documentation; this script check is not language identification.
- The app does not retain submitted essays or scan results, but each selected provider receives the complete essay and applies its own current retention policy.

## License

MIT. See [LICENSE](LICENSE).

