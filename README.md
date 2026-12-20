# When does a traveller’s goal help translation?

Chinese to English · Pilot 02 · December 2026 · Preliminary results for supervisor discussion

**[Read three examples](examples/README.md)** · [One-page supervisor update](results/supervisor-update.pdf) · [Browse the passages](data/passages.csv) · [Reproduce the results](#reproduce-the-results)

A restaurant menu says the NETT price includes tax and service charges. When asked to translate for a traveller interested in tipping, one translator described the price as “before tax and service charge”. Both readers then concluded that the charges were excluded. This pilot asks when the goal changes the facts available to a reader and when the reader makes a different decision even with the same evidence.

## What changed?

Each of 12 Chinese passages has two reader goals. The translator saw no goal (**neutral**), the reader’s actual goal (**matched**), or the other goal for the same passage (**mismatched**). The reader always saw the actual goal. Each cell below counts answers that matched the draft key for the same 24 questions.

| Qwen2.5 translator | Gemma 3 reader | Neutral | Matched | Mismatched |
|---|---|---:|---:|---:|
| 7B | 12B | 21/24 | 22/24 | 21/24 |
| 7B | 27B | 22/24 | 23/24 | 21/24 |
| 32B | 12B | 22/24 | 22/24 | 22/24 |
| 32B | 27B | 23/24 | 23/24 | 23/24 |

**Both matched-goal gains also occurred with the other goal.** With Qwen 7B, Gemma 12B recovered the bus-hours question and Gemma 27B recovered the check-out question. Neither recovery establishes that the *correct* goal caused the improvement. With Qwen 32B, each reader gave the same answer across conditions on every question.

![Draft matches by question and model combination. Crosses cluster on the ticket fee and museum questions.](results/comparison.png)

The four combinations produced **265 draft matches and 23 misses**. All 288 responses passed the JSON parser. The ticket-fee and museum questions account for 18 misses. Repeated questions and shared translations mean these are dependent observations. The small pilot cannot establish a general effect of model size or predict human performance.

## What still needs review?

A supported decision requires both an adjudicated answer and a reason supported by the source and displayed English. Independent fidelity and reasoning reviews and the verified-English control are pending. The two initial reviewers judged feasibility in Chinese. They agreed on 21 questions and differed on S007B, S009B and S012B. The [sensitivity analysis](results/draft_summary.csv) shows that excluding those three leaves the matched-versus-neutral pattern unchanged.

## Explore the evidence

| File | Contents |
|---|---|
| [Passages](data/passages.csv) and [tasks](data/tasks.csv) | 12 sourced Chinese passages, English situations, 24 goals, questions and draft answers |
| [Translations](data/translations.csv) | 72 full English texts, including repeated translations |
| [Decisions](data/decisions.csv) | 288 raw model responses with answers, quotes, explanations and follow-ups |
| [Matched answers](results/matches.csv) and [paired changes](results/draft_contrasts.csv) | Item-level scores, gains, losses and ties for each comparison |
| [Translator prompt](prompts/translator.txt) and [reader prompt](prompts/reader.txt) | Original prompt formats before the model chat template |
| [Model settings](data/models.csv) | Pinned model revisions, software versions and decoding parameters |

For example, `S004_B` is the translation of passage 4 for goal B. Pair it with item `S004A` for a mismatched trial. Join each decision to a translation by `translator` and `job`, to the question by `item`, and to the source by its four-character ID. The suffix `N` denotes a neutral translation. Model sizes are in billions of parameters.

## Reproduce the results

From the repository root, run Python 3.10 or later. The first command requires only the standard library and uses the saved outputs.

```sh
python3 scripts/reproduce.py
```

The script reconstructs both sets of prompts, checks all 360 prompt hashes, applies the [original strict parser](scripts/schema.py), regenerates the item-level table, and verifies the full and restricted summaries and contrasts. For each comparison, the change in percentage points is `100 × (gains − losses) / paired questions`. The optional chart requires Matplotlib.

```sh
python3 -m pip install matplotlib
python3 scripts/plot.py
```

This repository supports reanalysis of the saved inference outputs. It omits model weights, cluster configuration, human review records, interview material and private working files. Please keep it separate from blinded review packets.

## Source credit

Chinese excerpts are from [Chinese Wikivoyage](https://zh.wikivoyage.org/), credited to its contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [source table](data/passages.csv) links each passage to its revision. S011 combines three adjacent list fields with line breaks and removes list markers. English outputs are machine translations of the excerpts. The passages are research examples and may contain outdated travel information.
