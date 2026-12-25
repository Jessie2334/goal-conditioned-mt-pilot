# 100 documents and 200 traveller questions

[Project overview](../README.md) · [Chinese documents](documents.csv) · [Questions and draft keys](tasks_draft.csv) · [Qwen 7B results](results/qwen7_slots.csv)

## What was available on 25 December 2026

At the 11:00 UTC snapshot, Qwen2.5 7B had finished. Qwen2.5 32B and both Gemma 3 readers were queued. This release covers translation delivery only. Reader accuracy and supported decisions remain unmeasured.

| Input to Qwen 7B | Passed first attempt | Delivered within eight attempts | Median words delivered |
|---|---:|---:|---:|
| Neutral (N) | 365/500 | 484/500 | 23 |
| Goal A | 395/500 | 489/500 | 18 |
| Goal B | 378/500 | 487/500 | 18 |
| **Total** | **1,138/1,500** | **1,460/1,500** | **20** |

Across 2,425 attempts, retries recovered 322 translations. The [screen](gate.py) enforces the 40-word cap using the largest of the original whitespace, normalized whitespace and lexical counts. It also checks script, formatting, truncation and patterns suggesting an inserted answer. The patterns can miss leakage or reject useful text.

All 40 final failures retained Chinese characters, sometimes within place names. D088, D030 and D054 contributed 26 failures. Filter the [results](results/qwen7_slots.csv) on `delivered=0` to see each last rejected attempt. The `primary=1` subset contains eight failed translations. They account for 16 of 600 planned primary decisions for this pair, split across seven matched, seven other-goal and two neutral decisions.

### One exception that passed the screen but disappeared in English

For **D001**, the museum posts “週一休館，逢國定假日或特別活動等照常開放”. It closes on Mondays but opens on national holidays or for special events. Question A concerns an ordinary Monday. Question B concerns a national holiday on a Monday.

The [preselected draw](draws.csv) for Qwen 7B is 4. In `D001_limit_B_4`, the translator sees the goal “Plan the holiday trip” and writes the following.

> The Tianren Tea Culture Pavilion offers ten themed zones on tea culture, from Tuesday to Sunday, 9:00-17:30.

All three versions in this draw pass the screen. All three omit the holiday exception. This example illustrates why the study evaluates evidence separately from delivery. It was selected after inspecting the translations.

## Design fixed on 24 December

The 100 Traditional Chinese documents cover 50 exceptions, 25 scope restrictions and 25 hedges. Each has two questions. The translators see the source and either no goal or one of the two goals. The [reader](prompts/reader.txt) sees its own goal, situation, question and the English. For question A, translation A is matched and B is other-goal. For question B those roles reverse. Neutral serves both questions.

- **Models.** Qwen2.5 7B Instruct → Gemma 3 27B IT and Qwen2.5 32B Instruct → Gemma 3 12B IT. The two models change together, limiting attribution to either component.
- **Sampling.** Five draws per document, input and pair at temperature 0.7, top-p 0.9 and top-k 0 yield 3,000 planned translations and 6,000 reader decisions. The [planner](plan.py) progressively shortens the requested length on retries. The hard cap remains 40 words.
- **Primary comparison.** One [preselected draw](draws.csv) per document and model pair is shared across both questions and all three conditions. This gives 1,200 planned evaluation records. Average matched minus neutral supported decisions within each document across both questions and model pairs. Report the mean of the 100 paired differences with a two-sided 95% interval. The other-goal comparison is secondary.
- **Supported decisions.** Check correctness locally against the draft key. Require sufficient accurate evidence, valid reasoning and no new case-specific answer. Undelivered translations and invalid reader responses score zero. Report answer accuracy over all 6,000 planned decisions separately.
- **Evaluation.** The plan uses Claude in independent [evidence](prompts/evidence.txt) and [reasoning](prompts/reasoning.txt) sessions. Withhold keys, model and condition identifiers, prior labels and sibling answers. Only the reasoning evaluator sees the reader response. Record the evaluator version, settings and prompt hashes before scoring. Keep the first valid judgment, retry transport or schema failures at most twice and report bounds for unresolved labels.
- **Sensitivity checks.** All 25 UNKNOWN keys occur among the 26 questions beginning with “Will”. Each reader receives 200 empty-passage controls. Report decisions and abstentions by reader, key and wording, then repeat the comparison excluding these 26 questions. Also check clustering by the 22 provider codes. Questions and keys await independent verification.

## Reproduce the checks

Run `python3 verify.py` at the repository root with Python 3.10 or later. It checks document hashes, evidence anchors, the plan hash and selected draws, then screens each final translation or last rejected attempt. Intermediate attempts and cluster logs are omitted.

The [settings](settings.json) pin the models and screening cues. The [Qwen 7B configuration](results/qwen7_config.json) records the original runner hash and software environment. The [portable runner](runner.py) uses the public files here, so its own file hash differs. The study uses double-quantized NF4 weights with FP32 computation and eager attention. The smaller pilot used BF16.

For a new GPU run, cache the pinned model revisions locally with appropriate access. Use one CUDA GPU per Slurm allocation and set `BASE` to a fresh persistent output directory shared between stages. Slurm supplies `SLURM_JOB_ID`. Run the reader after the corresponding translator finishes. Replace `7` with `32` for the second pair.

```sh
python3 scale100/runner.py mt 7 study
python3 scale100/runner.py read 7 study
```

These commands generate model outputs and controls. Claude evaluation is a separate step. Hardware and library differences can affect sampling.

## Source and selection

Credit goes to the Taiwan Tourism Administration and contributing public agencies for [景點－觀光資訊資料庫, dataset 7777](https://data.gov.tw/dataset/7777), under the [Taiwan Open Government Data License v1.0](https://data.gov.tw/license). The [Chinese archive](https://media.taiwan.net.tw/XMLReleaseAll_public/v2.0/Zh_tw/Attraction-json.zip) was retrieved on 23 December 2026. Its SHA-256 was `d11d4bd16cfa20c4f4d32248e2334f26102b52edae87bfe5c6710d5604e3ee21`. Later downloads may differ.

The study purposefully selected 100 of 5,946 visitor records before translation. Each excerpt combines the attraction name and text from that record with normalized whitespace. The document table records the original ID, zero-based index and character spans with exclusive end offsets. The AI-assisted scenarios, questions and draft labels are research adaptations. Use the texts as historical reading tasks. Shared policies and repeated wording may limit independence, and the sample cannot represent travel advice in general.
