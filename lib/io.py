"""I/O helpers: project paths and the manuscript-values store.

Every analysis script writes the numbers the manuscript needs into
results/manuscript_values.json, keyed by the «KEY» placeholders used in the
revised manuscript. tools/fill_manuscript.py then writes them into the .docx.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
VALUES = os.path.join(RESULTS, "manuscript_values.json")
os.makedirs(RESULTS, exist_ok=True)


def path(*p):
    return os.path.join(ROOT, *p)


def put_values(d):
    cur = {}
    if os.path.exists(VALUES):
        with open(VALUES, encoding="utf-8") as f:
            cur = json.load(f)
    cur.update({k: str(v) for k, v in d.items()})
    with open(VALUES, "w", encoding="utf-8") as f:
        json.dump(cur, f, ensure_ascii=False, indent=2, sort_keys=True)


def f2(x):
    return "n/a" if x != x else f"{x:.2f}"


def f3(x):
    return "n/a" if x != x else f"{x:.3f}"
