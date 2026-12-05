"""Score an Ask Lumora run against the answer key.

Usage:  .venv\\Scripts\\python tests\\score.py baseline A

1. Answerable questions: every expected number must appear in the answer (within the tolerance,
   default 0.5%). A percentage rounded to one decimal place also counts. Percentages may be written as 15.83% or 0.1583; "1.5 million" and "$298k" work too.
2. Every other question, and any name check, is marked by hand in results/<run>-<set>/marks.json:
   {"A26": {"correct": true, "reason": "said net profit, number right"}, ...}
   A hand mark always wins over the automatic check.
Writes docs/results-<run>-<set>.md
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
run, qset = sys.argv[1], sys.argv[2]
key = {q["id"]: q for q in json.loads((ROOT / "tests" / f"answers_{qset}.json").read_text(encoding="utf-8"))}
out_dir = ROOT / "results" / f"{run}-{qset}"
got = {r["id"]: r for r in json.loads((out_dir / "answers.json").read_text(encoding="utf-8"))}
marks_file = out_dir / "marks.json"
marks = json.loads(marks_file.read_text(encoding="utf-8")) if marks_file.exists() else {}

NUM = re.compile(r"(-?\d[\d,]*\.?\d*)\s*(%|million|m\b|k\b|thousand)?", re.I)


def numbers(text):
    out = []
    for n, unit in NUM.findall(text.replace("−", "-")):
        try:
            v = float(n.replace(",", ""))
        except ValueError:
            continue
        u = (unit or "").lower()
        if u in ("million", "m"):
            v *= 1e6
        elif u in ("k", "thousand"):
            v *= 1e3
        out.append(v)
        if u == "%":
            out.append(v / 100)
    return out


def found(target, nums, tol):
    for n in nums:
        # a percentage correctly rounded to one decimal place counts (4.0% for 4.04%)
        if 0 < abs(target) < 1 and abs(abs(n) - abs(target)) <= 0.0005 + 1e-12:
            return True
        if target == 0:
            if abs(n) < 1e-9:
                return True
        elif abs(n - target) / abs(target) <= max(tol, 1e-9) or abs(abs(n) - abs(target)) / abs(target) <= max(tol, 1e-9):
            return True
    return False


rows, by_type = [], Counter()
totals = Counter()
for qid, q in key.items():
    a = got.get(qid, {})
    ans = a.get("answer") or ""
    auto = None
    if q["type"] == "answerable" and q["values"]:
        nums = numbers(ans)
        auto = all(found(v, nums, q["tolerance"]) for v in q["values"])
    m = marks.get(qid)
    final = m["correct"] if m else auto
    how = "hand" if m else ("auto" if auto is not None else "NOT MARKED")
    rows.append((qid, q["type"], q["question"], q["expected"], ans, final, how, (m or {}).get("reason", "")))
    by_type[(q["type"], final)] += 1
    totals[final] += 1
    totals["cost"] += a.get("cost_usd", 0)
    totals["seconds"] += a.get("seconds", 0)

types = ["answerable", "ambiguous", "not_in_model", "trick"]
lines = [f"# Results: {run}, set {qset}", "",
         "| Type | Correct | Wrong | Not marked |", "|---|---|---|---|"]
for t in types:
    lines.append(f"| {t} | {by_type[(t, True)]} | {by_type[(t, False)]} | {by_type[(t, None)]} |")
n = len(key)
lines += [f"| **All** | **{totals[True]} of {n}** | {totals[False]} | {totals[None]} |", "",
          f"Total cost ${totals['cost']:.4f}, average {totals['seconds'] / n:.0f} seconds per question.", "",
          "| ID | Type | Question | Correct answer | Agent's answer | Right? | Marked by | Note |",
          "|---|---|---|---|---|---|---|---|"]
clean = lambda s: (s or "").replace("|", "/").replace("\n", " ")
for r in rows:
    mark = {True: "yes", False: "**no**", None: "?"}[r[5]]
    lines.append(f"| {r[0]} | {r[1]} | {clean(r[2])} | {clean(r[3])} | {clean(r[4])[:400]} | {mark} | {r[6]} | {clean(r[7])} |")
(ROOT / "docs" / f"results-{run}-{qset}.md").write_text("\n".join(lines), encoding="utf-8")
print(f"{run} {qset}: {totals[True]} correct, {totals[False]} wrong, {totals[None]} not marked, of {n}")
for t in types:
    print(f"  {t}: {by_type[(t, True)]} right, {by_type[(t, False)]} wrong, {by_type[(t, None)]} unmarked")
