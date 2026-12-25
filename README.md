# When does a traveller’s goal improve translation?

Chinese → English · Decision-making under a 40-word limit · Updated 25 December 2026

[Three worked examples](pilot/README.md) · [100-document study](scale100/README.md) · [Original baseline](baseline/README.md) · [Reproduce the checks](#reproduce-the-checks)

A traveller wants to know whether **their** whale-watching operator will give a briefing. The Chinese source says **most** operators do. All three English versions led the reader to answer UNKNOWN. Only the version translated for that goal preserved the reason why the answer was uncertain.

This project asks when telling a translator the reader’s goal helps preserve decisive evidence, and when the reader still gets the decision wrong.

## Six-document pilot

Each document supports two questions. A **matched** translation uses the reader’s actual goal. A **neutral** translation receives no goal. An **other-goal** translation uses the second goal for that document. The reader always sees its own goal, situation and question.

![Pilot results. Matched summaries retained sufficient evidence in 17 of 24 cases and supported 12 decisions. Neutral summaries retained sufficient evidence in 9 and supported 8.](pilot/results.png)

The matched condition produced **four more supported decisions out of 24** than neutral. Across six paired documents the estimated difference was +16.7 percentage points, with a 95% interval from −15.1 to +48.4 points. Three documents improved, one declined and two tied. Both exception documents scored zero in every condition.

A supported decision requires a correct answer, sufficient evidence in the English, reasoning that follows from that English and the situation, and no added case-specific answer. The pilot suggests a benefit for evidence retention. Six documents leave considerable uncertainty about the effect.

[Compare the responses](pilot/decisions.csv) · [Inspect the questions and source links](pilot/tasks.csv) · [See the document counts](pilot/by_document.csv)

## 100-document study in progress

**Qwen 7B delivered 1,460 of 1,500 English summaries (97.3%).** As of 25 December at 11:00 UTC, Qwen 32B and both Gemma readers were queued. The larger study has no reader or supported-decision scores yet. The delivery rate measures compliance with the automatic screen.

| Study | What you can inspect |
|---|---|
| [100 new documents](scale100/README.md) | 200 questions, 1,500 Qwen 7B translation slots including 40 failures, model settings, prompts and evaluation design |
| [Six difficult documents](pilot/README.md) | 72 planned decisions, revised pilot findings, evidence and reasoning examples |
| [Original 12 passages](baseline/README.md) | 288 reader responses across four model combinations, with source attribution and scoring code |

## Reproduce the checks

From the repository root, use Python 3.10 or later. Both commands work offline with the standard library.

```sh
python3 verify.py
python3 baseline/scripts/reproduce.py
```

The first command checks the pilot counts and paired interval, rebuilds the larger study’s input plan, and replays the delivery screen on all 1,500 final outputs. The second verifies the original prompt hashes and draft answer matches. The [study notes](scale100/README.md) explain which results require a GPU or a separate evaluator.

These are historical research examples. Source credits and limitations appear with each study.
