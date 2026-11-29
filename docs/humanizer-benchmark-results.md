# Humanizer paired detector benchmark — results log

Status: Sapling, GPTZero Basic, ZeroGPT, and Copyleaks each cover all five pairs (10 texts). QuillBot returned verified results for Pairs 1A and 1B; Scribbr returned one result for Pair 1A. Phrasly returned three verified results before its free guest limit was reached. GPTZero also has an Advanced Scan for Pair 1A, recorded separately from the Basic results.

## Sample and method

The paired texts are in [humanizer-benchmark-pairs.md](humanizer-benchmark-pairs.md), with individual input files in benchmark-inputs/. The assistant wrote five original English mini-essays and applied blader/humanizer v4.0.0 once to each. Original texts are AI-generated; Humanizer versions remain AI-assisted. These are not human-authored controls.

Each submitted text was sent as-is to the detector. Scores below are the site's own model outputs, not ground-truth estimates of authorship. The experiment measures whether detectors react differently to the Humanizer transformation in this small set. It does not establish detection accuracy or a universal reduction in an essay's "AI percentage."

## Full paired set: Sapling

All ten Sapling scans completed. Its output was an AI-detection score; the site labels these high values as likely AI-generated.

| Pair | Original A | Humanizer B | Change B − A |
|---|---:|---:|---:|
| 1 — campus street | 97.7% | 97.5% | −0.2 pp |
| 2 — group projects | 97.8% | 97.4% | −0.4 pp |
| 3 — library zones | 97.8% | 97.6% | −0.2 pp |
| 4 — meal-plan rollover | 97.8% | 97.6% | −0.2 pp |
| 5 — AI literacy | 97.9% | 97.5% | −0.4 pp |
| **Mean** | **97.80%** | **97.52%** | **−0.28 pp** |

Across these five pairs, Sapling's score decreased in every Humanizer version, by 0.2–0.4 percentage points (mean decrease 0.28 pp). Both the originals and edited versions still scored in a narrow, very high range. With only five AI-generated pairs and no human-authored control, this is descriptive evidence for these samples only; the small score shift should not be presented as a meaningful change in true AI authorship.

Sapling result pages were left open in the browser for all 10 texts.

## Full paired set: GPTZero Basic

All ten Basic scans completed. GPTZero returned AI 100%, Mixed 0%, Human 0% for every original and Humanizer version. The page labeled the result “We are highly confident this text was AI generated.”

| Pair | Original A | Humanizer B | Change B − A |
|---|---:|---:|---:|
| 1 — campus street | AI 100% | AI 100% | 0 pp |
| 2 — group projects | AI 100% | AI 100% | 0 pp |
| 3 — library zones | AI 100% | AI 100% | 0 pp |
| 4 — meal-plan rollover | AI 100% | AI 100% | 0 pp |
| 5 — AI literacy | AI 100% | AI 100% | 0 pp |

Mean AI classification was 100% for both A and B. The result is GPTZero's category score for these samples, not a measurement of the share of words written by AI. All ten Basic result pages were left open in Edge.

## Full paired set: ZeroGPT

All ten ZeroGPT submissions completed and showed “Your Text is AI/GPT Generated” at 100%. The visible page also highlighted the submitted sentences as AI/GPT. The page accepted up to 15,000 characters per scan; every sample was below that limit.

| Pair | Original A | Humanizer B | Change B − A |
|---|---:|---:|---:|
| 1 — campus street | 100% AI/GPT | 100% AI/GPT | 0 pp |
| 2 — group projects | 100% AI/GPT | 100% AI/GPT | 0 pp |
| 3 — library zones | 100% AI/GPT | 100% AI/GPT | 0 pp |
| 4 — meal-plan rollover | 100% AI/GPT | 100% AI/GPT | 0 pp |
| 5 — AI literacy | 100% AI/GPT | 100% AI/GPT | 0 pp |

Mean displayed score was 100% for both A and B. This is ZeroGPT's model output, not an estimate that every word was literally written by AI. All ten observed outputs are recorded here. ZeroGPT's single-page checker was reused for the later scans, so the browser retains the earlier Pair 1A/1B/2A results and the final Pair 5B result rather than ten separate ZeroGPT result tabs.

## Full paired set: Copyleaks

All ten Copyleaks scans completed on its public AI Detector page. Every result showed 100% AI content, 0 human words, and sensitivity 2/3. The page also listed AI-phrase counts for each sample. The site's result is a model classification and word count, not evidence that the text was literally authored by AI.

| Pair | Original A: AI words / phrases | Humanizer B: AI words / phrases | Displayed AI score (A/B) |
|---|---:|---:|---:|
| 1 — campus street | 300 / 10 | 266 / 5 | 100% / 100% |
| 2 — group projects | 306 / 12 | 260 / 9 | 100% / 100% |
| 3 — library zones | 317 / 14 | 280 / 14 | 100% / 100% |
| 4 — meal-plan rollover | 315 / 6 | 274 / 5 | 100% / 100% |
| 5 — AI literacy | 308 / 18 | 257 / 12 | 100% / 100% |

Across these five pairs, Copyleaks showed no change in the displayed 100% AI score after Humanizer. It reported fewer AI words in every B text, but the page provides no calibrated authorship fraction; those word counts should be treated as detector output only. Pair 1A, Pair 1B, and Pair 5B result pages remain open, while all ten outputs are recorded here.

## Other completed detector results

| Detector | Sample | Reported result | Notes |
|---|---|---:|---|
| QuillBot | Pair 1A | 0% AI-generated; 0% AI-refined; 100% human-written | Result page left open |
| QuillBot | Pair 1B | 18% AI-generated; 0% AI-refined; 82% human-written | Model v7.1.0; result page left open |
| Scribbr Free AI Detector | Pair 1A | 0% AI-generated; 0% human-written & AI-refined; 100% human-written | Result page left open; page report was embedded from quillbot.scribbr.com |
| Phrasly | Pair 1A, 1B, 2A | Each: 100% AI, 0% human; all sentences marked likely AI | Three verified results; after these, the page reported its free guest limit reached. No account or paid plan was started |
| Copyleaks | All 10 texts | Each: 100% AI content, 0 human words, sensitivity 2/3 | AI-word and phrase counts are listed in the full-pair table |
| ZeroGPT | All 10 texts | 100% AI/GPT | Full paired set completed; outputs recorded and representative result tabs left open |
| GPTZero | Pair 1A | Advanced Scan: AI 100%, Mixed 0%, Human 0% | This is not the Basic Scan required for a like-for-like free-tier result; do not count it as a valid GPTZero Basic result |

The ten GPTZero Basic results listed above are valid Basic-mode outputs. The earlier Advanced Scan on Pair 1A is kept as a separate observation and is not mixed into the Basic comparison.

QuillBot and Scribbr produced the same category breakdown, and Scribbr's page used a QuillBot endpoint. Count them as separate website interfaces, but not as independent model corroboration.

Phrasly's verified subset is Pair 1A, 1B, and 2A; each received 100% AI and 0% human, with every sentence labeled likely AI. Pair 2B and 3A were submitted, but neither produced a result. The page's console showed `GuestLimitError: Free limit reached. Please sign up to continue.` The remaining samples were not attempted after that explicit limit.

QuillBot Pair 1B completed after its earlier security challenge had cleared. It returned 18% AI-generated, 0% AI-refined, and 82% human-written (model v7.1.0). Copyleaks Pair 1A through Pair 5B were submitted in the public detector and returned visible results. Every sample was labeled 100% AI content, with 0 human words and sensitivity 2/3. No verification checkbox appeared during these completed scans.

## Free-tier and execution limits observed

| Service | Observed free allowance / limitation | Coverage here |
|---|---|---|
| GPTZero | Basic showed 10,000 characters per scan; the account showed 10,000 monthly free credits and 7,000 remaining after Pair 1A | All 10 Basic outputs were recorded; each new scan initially used the default Advanced flow and its free word-based credits before switching to Basic. No trial or paid plan was started |
| Copyleaks | Its [AI detector page](https://copyleaks.com/ai-detector) advertises free scans up to 25,000 characters per scan without logging in; current page copy does not state a total number of free scans | All 10 scans completed; each prepared text is 1,549–1,963 characters, within the published per-scan cap |
| QuillBot | Up to 1,200 words per scan; 6 scans/day | Pairs 1A and 1B completed; remaining pairs not covered |
| Scribbr | Free detector with a limited word count; result page used an embedded QuillBot endpoint | Only Pair 1A completed; correlated with QuillBot |
| Phrasly | Official page advertises free scans; actual session stopped at a guest limit after three results | Pair 1A, 1B, 2A only; remaining scans blocked unless signed up |
| Sapling | Up to 5,000 characters free per scan, as shown during the run | All 10 texts completed |
| ZeroGPT | Page showed 15,000 characters per scan and an account free tier | All 10 texts completed |

The first Pair 2B ZeroGPT submission could not be verified after a browser-control connection failure, so it was not counted or repeated. A later fresh page allowed the remaining unverified samples to be submitted and visually checked. The completed ten-text ZeroGPT matrix above excludes that uncertain first attempt.

Copyleaks adds a fourth detector engine with complete A/B coverage. All ten pages displayed 100% AI content and 0 human words at sensitivity 2/3. Its AI-word counts were lower for every Humanizer version, but the overall AI percentage did not change. This is descriptive evidence for these five AI-generated samples only.

## Takeaway

For this sample set, all four fully paired services scored every text as highly AI-like. Sapling's average moved down by 0.28 percentage points after Humanizer; GPTZero Basic, ZeroGPT, and Copyleaks displayed AI 100% for all five pairs. Copyleaks reported fewer AI words in each Humanizer version, while its overall percentage stayed at 100%. Phrasly's three verified results were all 100% AI, including the original and Humanizer version in Pair 1. QuillBot and Scribbr classified the Pair 1A original as human-written, but their outputs appear to share a detection backend. The observed results show strong disagreement across websites and only a small Humanizer-associated shift on Sapling; GPTZero Basic, ZeroGPT, and Copyleaks showed no change in the displayed AI percentage.

Do not interpret any vendor score as the literal fraction of an essay written by AI. This run lacks a human baseline, has only five topics, and has incomplete coverage on most sites. A more rigorous comparison would add independently human-written controls and complete A/B submissions on multiple non-correlated detector systems.

## Browser pages

The completed Sapling result pages for Pair 1A through Pair 5B, GPTZero Basic result pages for Pair 1A through Pair 5B, the ZeroGPT Pair 1A/1B/2A pages plus its final Pair 5B result page, completed Phrasly pages for Pair 1A/1B/2A, the QuillBot Pair 1A and Pair 1B results, Scribbr Pair 1A report, GPTZero Advanced Scan page, Copyleaks Pair 1A result, and Copyleaks Pair 5B result remain open in Edge. All ten ZeroGPT and Copyleaks outputs are recorded in the result log and HTML report. The QuillBot duplicate tab was closed.
