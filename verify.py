"""Recalculate the six-document pilot and 100-document delivery snapshot offline."""
import csv
import json
import sys
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import mean, stdev, median

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "scale100"))
import plan


def pilot(name):
    with (root / "pilot" / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check_pilot():
    tasks = {t["item"]: t for t in pilot("tasks.csv")}
    responses = pilot("decisions.csv")
    scores = pilot("by_document.csv")
    conditions = ["matched", "neutral", "mismatched"]
    assert len(tasks) == 12 and len(scores) == 18
    assert len({(r["item"], r["condition"], r["translator"]) for r in responses}) == len(responses) == 72
    for r in responses:
        assert {"7B": "27B", "32B": "12B"}[r["translator"]] == r["reader"]
        if int(r["delivered"]):
            parsed = plan.parse(r["response"])
            assert parsed and parsed["decision"] == r["decision"] and r["english"]
        else:
            assert r["decision"] == "UNDELIVERED" and not r["english"]
    rates = {}
    for s in scores:
        d, c = s["document"], s["condition"]
        group = [r for r in responses if r["item"][:-1] == d and r["condition"] == c]
        assert len(group) == int(s["planned"]) == 4
        assert sum(int(r["delivered"]) for r in group) == int(s["delivered"])
        assert sum(tasks[r["item"]]["key"] == r["decision"] for r in group) == int(s["correct"])
        assert 0 <= int(s["success"]) <= min(int(s[k]) for k in ("correct", "reader_valid", "sufficient"))
        rates[d, c] = int(s["success"]) / len(group)
    print("Pilot counts out of 24 (sufficient, correct, supported)")
    for c in conditions:
        print(c, [sum(int(s[k]) for s in scores if s["condition"] == c)
                  for k in ("sufficient", "correct", "success")])
    docs = sorted({d for d, _ in rates})
    assert len(docs) == 6
    diff = [rates[d, "matched"] - rates[d, "neutral"] for d in docs]
    margin = 2.5705818366 * stdev(diff) / sqrt(6)  # t(.975, df=5)
    print(f"Paired difference {mean(diff):+.1%}, 95% interval {mean(diff)-margin:+.1%} to {mean(diff)+margin:+.1%}")
    assert [round(x * 100, 1) for x in (mean(diff), mean(diff)-margin, mean(diff)+margin)] == [16.7, -15.1, 48.4]


def check_scale():
    cfg = json.loads((plan.root / "results/qwen7_config.json").read_text(encoding="utf-8"))
    assert plan.plan_hash == cfg["plan"] and plan.spec("mt", "7") == (cfg["model"], cfg["revision"])
    docs = {d["doc"]: d for d in plan.docs}
    assert len(docs) == 100 and len(plan.items) == len(plan.tasks) == 200
    for d in docs.values():
        assert plan.digest(d["source_zh"]) == d["document_sha256"]
    for t in plan.tasks:
        assert t["source_anchor"] in t["evidence_window"] in docs[t["doc"]]["source_zh"]
    draws = plan.load("draws.csv")
    selected = {(r["doc"], r["pair"]): r["rep"] for r in draws}
    assert len(draws) == len(selected) == 200
    for d in docs:
        for pair in ("7", "32"):
            assert int(selected[d, pair]) == 1 + int(plan.digest(f"231226/{d}/{pair}")[:8], 16) % 5
    rows = plan.load("results/qwen7_slots.csv")
    assert sorted(r["slot"] for r in rows) == sorted(plan.mtqueue()) and len(rows) == 1500
    for r in rows:
        d, budget, arm, draw = r["slot"].split("_")
        assert (d, budget, arm, draw) == (r["document"], "limit", r["goal"], r["draw"])
        assert r["feature"] == docs[d]["feature"] and r["title"] == docs[d]["title"]
        assert int(r["primary"]) == (draw == selected[d, "7"])
        assert 1 <= int(r["attempts"]) <= 8
        if r["delivered"] == "1":
            screen = plan.gate(r["slot"], r["english"])
            assert screen["ok"] and int(r["accepted_words"]) == screen["words"] <= 40
            assert not r["rejected_final_attempt"]
        else:
            assert r["delivered"] == "0" and not r["english"] and r["attempts"] == "8"
            assert "language" in plan.gate(r["slot"], r["rejected_final_attempt"])["issues"]
    print("Qwen 7B rendering (delivered / planned, median word count)")
    for arm in "NAB":
        group = [r for r in rows if r["goal"] == arm]
        words = [int(r["accepted_words"]) for r in group if r["english"]]
        print(arm, len(words), "/", len(group), median(words))
    failures = [r for r in rows if not r["english"]]
    assert len(failures) == 40 and sum(int(r["attempts"]) for r in rows) == 2425
    assert sum(r["attempts"] == "1" for r in rows) == 1138
    assert Counter(r["goal"] for r in failures if r["primary"] == "1") == {"A": 3, "B": 4, "N": 1}
    print("Final translations verified. 1,460 delivered and 40 exhausted the retry budget.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep checks enabled.")
    check_pilot()
    check_scale()
