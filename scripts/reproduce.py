"""Check the saved Pilot 02 inputs and recalculate the draft-answer comparisons."""
import csv
import hashlib
from pathlib import Path

from schema import parse

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = ("neutral", "matched", "mismatched")
PAIRS = [(t, r) for t in ("7B", "32B") for r in ("12B", "27B")]


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def keyed(name, col, count):
    rows = read("data/" + name + ".csv")
    result = {x[col]: x for x in rows}
    assert len(result) == len(rows) == count, name
    return result


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def template(name):
    return (ROOT / "prompts" / (name + ".txt")).read_text(encoding="utf-8").removesuffix("\n")


def compare(name, calculated):
    expected = read("results/" + name + ".csv")
    assert len(expected) == len(calculated)
    for old, new in zip(expected, calculated):
        assert old == {k: str(v) for k, v in new.items()}, (name, old, new)


def main():
    if not __debug__:
        raise SystemExit("Run without -O so all integrity checks are active.")
    sources = keyed("passages", "id", 12)
    tasks = keyed("tasks", "item", 24)
    assert set(tasks) == {s + g for s in sources for g in "AB"}
    mt, reader = template("translator"), template("reader")
    translations = {}
    for row in read("data/translations.csv"):
        job = row["job"]
        source, disclosure = job.split("_")
        line = "" if disclosure == "N" else "\nReader’s goal: " + tasks[source + disclosure]["goal_en"]
        p = mt.format(goal_line=line, source_zh=sources[source]["source_zh"])
        assert digest(p) == row["prompt_hash"], job
        k = (row["translator"], job)
        assert k not in translations
        translations[k] = row["english"]
    assert len(translations) == 72

    scores = {}
    invalid = set()
    for row in read("data/decisions.csv"):
        t, r, item = row["translator"], row["reader"], row["item"]
        source, disclosure = row["job"].split("_")
        assert (t, r) in PAIRS and source == item[:-1] and disclosure in ("N", "A", "B")
        condition = "neutral" if disclosure == "N" else "matched" if disclosure == item[-1] else "mismatched"
        assert condition == row["condition"]
        task = tasks[item]
        p = reader.format(context=sources[source]["context_en"], goal=task["goal_en"],
                          translation=translations[t, row["job"]], question=task["question"])
        assert digest(p) == row["prompt_hash"], (t, r, item, condition)
        key = (t, r, item, condition)
        assert key not in scores
        parsed = parse(row["raw"])
        if parsed is None:
            invalid.add(key)
        scores[key] = int(parsed is not None and parsed["decision"] == task["draft_answer"])
    assert len(scores) == 288

    summary, contrasts = [], []
    for t, r in PAIRS:
        for scope in ("all", "initial_agreement"):
            items = sorted(i for i in tasks if scope == "all" or tasks[i]["initial_agreement"] == "1")
            n = len(items)
            counts = {c: sum(scores[t, r, i, c] for i in items) for c in CONDITIONS}
            errors = sum((t, r, i, c) in invalid for i in items for c in CONDITIONS)
            summary.append(dict(translator=t, reader=r, scope=scope, n=n, **counts, invalid=errors))
            for a, b in [("neutral", "matched"), ("mismatched", "matched"), ("neutral", "mismatched")]:
                delta = {i: scores[t, r, i, b] - scores[t, r, i, a] for i in items}
                gains = [i for i in items if delta[i] == 1]
                losses = [i for i in items if delta[i] == -1]
                contrasts.append(dict(translator=t, reader=r, scope=scope, baseline=a, comparison=b,
                                      n=n, gains=len(gains), losses=len(losses), ties=n-len(gains)-len(losses),
                                      difference_pp=round(100*sum(delta.values())/n, 2),
                                      gained=" ".join(gains), lost=" ".join(losses)))
    compare("draft_summary", summary)
    compare("draft_contrasts", contrasts)

    with (ROOT / "results/matches.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["item", "condition", "reviewers_agreed"] +
                        [f"Q{t[:-1]}_G{r[:-1]}_match" for t, r in PAIRS])
        for i in sorted(tasks):
            for c in CONDITIONS:
                writer.writerow([i, c, tasks[i]["initial_agreement"]] + [scores[t, r, i, c] for t, r in PAIRS])
    print("Qwen / Gemma     Neutral   Matched   Mismatched")
    for x in summary:
        if x["scope"] == "all":
            print(f"{x['translator']:>4} / {x['reader']:<4}    " + "   ".join(f"{x[c]:>3}/{x['n']}" for c in CONDITIONS))
    print(f"{sum(scores.values())}/{len(scores)} draft matches. {len(invalid)} invalid.")
    print("All prompt hashes, summary counts and paired comparisons verified.")


if __name__ == "__main__":
    main()
