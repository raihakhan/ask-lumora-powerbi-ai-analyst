"""Print answers that need a hand mark (non-answerable types, name checks, and automatic fails)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
run, qset = sys.argv[1], sys.argv[2]
key = {q["id"]: q for q in json.loads((ROOT / "tests" / f"answers_{qset}.json").read_text(encoding="utf-8"))}
for r in json.loads((ROOT / "results" / f"{run}-{qset}" / "answers.json").read_text(encoding="utf-8")):
    q = key[r["id"]]
    if q["type"] == "answerable" and not q["note"] and "--all" not in sys.argv:
        continue
    a = (r["answer"] or "").replace("\n", " ").encode("ascii", "replace").decode()
    print(f"{r['id']} [{q['type']}] {q['question'][:70]}\n   EXP: {q['expected'][:160]}\n   GOT: {a[:420]}")
