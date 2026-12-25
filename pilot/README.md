# What makes a correct answer useful?

[Overview](../README.md) · [Questions and sources](tasks.csv) · [Saved decisions](decisions.csv) · [Document totals](by_document.csv)

The six documents cover refund rules, museum hours, child fares, museum passes, whale watching and weather forecasts. The following cases were selected after the pilot to explain the scoring. Each identifier links the question to its source in the task table. Use the translator size and condition to find the corresponding rows in the decision table.

## 1. The same answer can rest on different evidence

**H05B · Qwen 7B → Gemma 27B · Will our particular operator provide a pre-trip briefing?**

The [Chinese source](https://www.eastcoast-nsa.gov.tw/zh-tw/travel/whale-watching/) describes a practice followed by most operators. No individual booking information is available.

| Translator input | What the English retains | Answer | Supported |
|---|---|---|---|
| Actual goal | “most operators offer pre-trip briefings” | UNKNOWN | Yes |
| No goal | Sailing times, prices and boat capacities | UNKNOWN | No |
| Other goal | Capacity limits at two ports | UNKNOWN | No |

The matched translation gives a reader a reason to check with the operator. In the other two versions even a careful reader cannot tell what the source says about briefings.

## 2. A missing condition can hide a reasoning error

**H03A · Qwen 7B → Gemma 27B · Does a seven-year-old child who is 110 cm tall and needs a separate seat qualify for free travel?**

The matched summary says “those under 115 cm tall and not needing a seat qualify for free travel.” Gemma correctly answers NO because the child needs a seat. The neutral summary drops the seat condition. Gemma also answers NO but claims the child is over 12. Accuracy treats these responses alike.

## 3. The evidence can survive while the decision fails

**H05A · Qwen 32B → Gemma 12B · Can all 50 passengers travel together from Chenggong?**

The matched English gives a capacity of 46. The reader claims 46 exceeds 50, then explains that the group cannot travel together, yet outputs YES. This is a reader error even though the translation preserved the decisive number.

## Study design and interpretation

Qwen2.5 7B → Gemma 3 27B and Qwen2.5 32B → Gemma 3 12B each used five draws per setting. A selected draw per document and pair supplied two questions across three conditions. The balanced comparison contains 70 delivered responses and two neutral failures scored zero. Eight supplemental responses and two glossary checks are excluded. The two model sizes change together, so comparisons between pipelines cannot identify a translator-only effect.

| Revised pilot counts | Matched | Neutral | Other goal |
|---|---:|---:|---:|
| Sufficient evidence | 17/24 | 9/24 | 9/24 |
| Correct decision | 16/24 | 13/24 | 14/24 |
| Supported decision | 12/24 | 8/24 | 7/24 |

The project owner supplied the revised judgments. Two reviewers agreed on 15 of 20 supported decisions before reconciliation (Cohen’s κ = 0.43). Eight agreements followed automatically from an incorrect reader answer under the shared key. On the 12 correct answers they agreed on support in seven cases. Interpret the composite outcome cautiously.

A separate exploratory Claude assessment scored 4/7 matched, 2/7 neutral and 2/6 other-goal responses as supported. Those 20 responses came from different draws on the same documents. They are excluded from the table and cannot measure agreement with a human on identical outputs.

The document table contains aggregate counts. The verification script recalculates answer accuracy and delivery from the saved model outputs. It uses the published document counts for evidence and supported success. Private reviewer records are excluded. The 95% interval uses a paired t calculation on six equally weighted document differences.

The task table credits the original publishers and gives retrieval dates and passage fingerprints. The scenarios and questions were developed with AI assistance. Publisher pages may change. For H01B, the companion’s unchanged ticket is for the new train ten days away.
