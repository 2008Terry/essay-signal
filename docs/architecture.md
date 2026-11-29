# Essay Signal design

## User and job

Essay Signal is a self-check for an author reviewing one final essay. The author pastes a finished draft, starts a scan, and receives a concise card with detector-marked shares, marked passages, detector agreement, and signal-strength notes.

## Boundary

The output describes how configured detectors label the supplied text. It does not estimate verified authorship, prove a policy violation, or identify who wrote a passage. A result must show provider/model versions and scope limitations.

## Flow

1. The browser shows that the full essay will be sent to external providers and asks the author to start the scan.
2. A local-only server validates that the essay is nonempty and within provider limits.
3. The selected primary detector returns segment labels and character ranges. The server normalizes them into a shared span schema.
4. The selected secondary detector analyzes the same text independently. It can corroborate the primary result but cannot change the primary shares.
5. The server calculates word-weighted shares and overlap when both tools return located segments. If the secondary has only a document verdict, the report shows document-level agreement instead.
6. The browser displays the report and marked passages. Neither essay text nor scan history is persisted by the app.

## Metric contract

- `ai_generated_share = primary_words_labeled_ai_generated / analyzable_words`
- `ai_assisted_share = primary_words_labeled_ai_assisted / analyzable_words`
- `segment_agreement = same_category_flagged_word_intersection / flagged_word_union`, when both providers return located spans.
- The second detector is a corroboration signal, never part of either share's numerator or denominator.
- “Strong / moderate / weak” describes detector agreement and input eligibility, not a probability that AI wrote the text.
- When segment comparison is available, the initial heuristic bands are strong at 70% or above, moderate from 40% to under 70%, and weak below 40%. These are readability bands, not benchmark-calibrated confidence thresholds.

The denominator is all lexical units in the submitted text; the UI reports the exact denominator and notes that titles and references are included. A conservative writing-script check can lower the signal label, but it does not claim to identify the essay's language. Unsupported scripts, short inputs, missing spans, and provider errors appear as limitations instead of fabricated percentages.

## Local and external data

- Bind only to `127.0.0.1` by default.
- Keep provider keys in the local process environment; never return them to the browser.
- Do not write essays, provider request bodies, or results to disk or application logs.
- Before analysis, state which providers receive the complete text and link their current retention documentation.
- Closing the page clears the visible draft/result from the browser tab; the provider's own storage policy is outside this app's control.

## Interface direction

Use a quiet graphite-and-cyan “proofing instrument” visual language. The writing surface remains the largest element; the report reads like annotated copy-editing marks, with categories encoded by labels and color so color is not the only cue. Keep the scan action explicit and the external-transfer notice directly beside it.

## Providers

Provider selection remains user-configurable. Adapters map provider-specific responses into a common document result, span list, version string, and eligibility notes. A service is eligible as primary only if it supplies the segment labels required for the two separate share metrics.

The first adapters are Pangram (segment-level primary) and GPTZero (document-level cross-check). This is a practical first pair, not a claim that the tools are interchangeable or universally best. Add another primary adapter when it returns both generated/assisted span labels and offsets.

