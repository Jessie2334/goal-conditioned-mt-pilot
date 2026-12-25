# Original 12-passage baseline

[Project overview](../README.md) · [Three worked examples](examples/README.md) · [Model settings](data/models.csv)

This first experiment measured how often a reader’s decision agreed with a draft answer key after full translation. It preceded the 40-word pilot. Every response parsed successfully and 265 of 288 matched the draft key.

| Qwen2.5 translator | Gemma 3 reader | Neutral | Matched | Other goal |
|---|---|---:|---:|---:|
| 7B | 12B | 21/24 | 22/24 | 21/24 |
| 7B | 27B | 22/24 | 23/24 | 21/24 |
| 32B | 12B | 22/24 | 22/24 | 22/24 |
| 32B | 27B | 23/24 | 23/24 | 23/24 |

Both questions that improved under the matched condition also improved with the other goal. With Qwen 32B, each reader gave the same answer across conditions on every question. These results leave little room to detect improvements and do not establish whether the English supports a correct decision.

## Follow one response

The [12 passages](data/passages.csv) each have two [questions](data/tasks.csv). Find `S004A` in the [reader responses](data/decisions.csv). Join on `translator` and `job` to find the [English translation](data/translations.csv). For question A, `S004_A` is matched, `S004_N` is neutral and `S004_B` uses the other goal. The [translator](prompts/translator.txt) and [reader](prompts/reader.txt) templates show which information each model saw.

## Reproduce the totals

Run from the repository root with Python 3.10 or later.

```sh
python3 baseline/scripts/reproduce.py --export
```

The [script](scripts/reproduce.py) verifies 360 prompt hashes, applies the [parser](scripts/schema.py) and writes `summary.csv` and `contrasts.csv` to `baseline/derived/`. The restricted analysis excludes S007B, S009B and S012B, where the initial reviewers disagreed. The 288 responses share questions and translations, so treating them as independent trials would understate uncertainty.

## Source credit

The [source table](data/passages.csv) links each Chinese excerpt to its revision on [Chinese Wikivoyage](https://zh.wikivoyage.org/). Credit goes to the Wikivoyage contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). S011 combines three adjacent list fields with line breaks and removes list markers. The English texts are machine translations of the excerpts. Travel information may be outdated.
