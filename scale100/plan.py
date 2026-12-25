"""Reconstruct the submitted inference plan from the published data and render prompts."""
import csv
import hashlib
import json
from pathlib import Path
from gate import check
from schema import parse

root = Path(__file__).resolve().parent


def load(path):
    with (root / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def save(path, obj):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)


settings = json.loads((root / "settings.json").read_text(encoding="utf-8"))
models, cues = settings["models"], settings["cues"]
reader = (root / "prompts/reader.txt").read_text(encoding="utf-8").rstrip("\n")
tasks = load("tasks_draft.csv")
docs = load("documents.csv")
items = {
    r["item"]: dict(context="Use the published description as an archival reading task. " + r["situation"],
                    goal=r["goal"], question=r["question"]) for r in tasks
}
jobs = {}
for record in docs:
    d = record["doc"]
    for arm in "NAB":
        line = "" if arm == "N" else "\nReader’s goal: " + items[d + arm]["goal"]
        jobs[f"{d}_limit_{arm}"] = "Source" + line + "\nChinese document:\n" + record["source_zh"]
plan_hash = digest(json.dumps([models, items, jobs, cues], ensure_ascii=False))


def spec(stage, pair):
    qrev, gemma, grev = models[pair]
    if stage == "mt":
        return f"Qwen/Qwen2.5-{pair}B-Instruct", qrev
    if stage == "read":
        return f"google/gemma-3-{gemma}b-it", grev
    raise ValueError(stage)


def gate(k, text, cap=False):
    d = k.split("_")[0]
    return check(d, "limit", text, cap, cues[d])


def inspect_attempt(x):
    result = gate(x["id"], x["raw"], x["at_cap"])
    if any(x.get(k) != v for k, v in result.items()):
        raise ValueError("Cached checks disagree with the delivery screen")
    return result["ok"]


def verify_delivery(j):
    if sorted(list(j["ok"]) + j["failed"]) != sorted(mtqueue()):
        raise ValueError("Delivery inventory mismatch")
    if any(not gate(k, t)["ok"] for k, t in j["ok"].items()):
        raise ValueError("Blocked reader input")


def prompt(k, r):
    body = jobs[k.rsplit("_", 1)[0]]
    target = [32, 28, 25, 22, 20, 18, 16, 15][r]
    pre = (f"Summarize the Chinese passage in ENGLISH ONLY for a traveller. Aim for {target} English words. "
           "Write one short sentence or two brief clauses. Select only the most useful facts, preserving scope, exceptions and uncertainty. "
           "Use only English words, romanize names, omit background. No Chinese characters, no advice and no case-specific answers. "
           "Return only the English text. Never exceed 40 words.")
    return pre + body[body.index("\n"):] + f"\n\nEnglish only. Up to {target} words. No Chinese characters."


def mtqueue():
    return [f"{key}_{i}" for key in jobs for i in range(1, 6)]


def readqueue(ok):
    if any(not gate(k, text)["ok"] for k, text in ok.items()):
        raise ValueError("Rejected rendering")
    return {k + "_" + g: reader.format(**items[k.split("_")[0] + g], translation=text)
            for k, text in ok.items() for g in "AB"}


def emptyqueue():
    return {k: reader.format(**item, translation="") for k, item in items.items()}
