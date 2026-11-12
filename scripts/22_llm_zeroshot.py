"""Optional zero-shot LLM baseline (reviewer step 4.2, optional).

Requires ANTHROPIC_API_KEY. Applies the codebook-v2 concern definitions to each
gold-corpus document and writes results/llm_zeroshot.csv (doc_id + 0/1 per
concern), which 20_train_eval.py --llm can evaluate on the same documents.
Record the exact model string and date in the manuscript.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, requests
from lib.io import path
from lib.codebook import CONCERNS

MODEL = os.environ.get("LLM_MODEL", "claude-sonnet-4-6")
codebook = open(path("codebook/CODEBOOK_v2.md"), encoding="utf-8").read()
g = pd.read_csv(path("data/corpus/gold.csv"), encoding="utf-8-sig")
SYSTEM = ("You annotate Korean news and public documents about data centers using the codebook below. "
          "Return ONLY a JSON object with keys " + ", ".join(CONCERNS) + " and values 0 or 1.\n\n" + codebook)
rows = []
for _, r in g.iterrows():
    body = {"model": MODEL, "max_tokens": 200, "temperature": 0, "system": SYSTEM,
            "messages": [{"role": "user", "content": f"제목: {r.title}\n본문: {r.text}"}]}
    for attempt in range(3):
        try:
            res = requests.post("https://api.anthropic.com/v1/messages", json=body, timeout=60,
                                headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                                         "anthropic-version": "2023-06-01", "content-type": "application/json"})
            txt = res.json()["content"][0]["text"]
            lab = json.loads(txt[txt.find("{"): txt.rfind("}") + 1]); break
        except Exception:
            time.sleep(2); lab = {}
    rows.append({"doc_id": r.doc_id, **{c: int(lab.get(c, 0)) for c in CONCERNS}})
pd.DataFrame(rows).to_csv(path("results/llm_zeroshot.csv"), index=False)
print("wrote results/llm_zeroshot.csv with model", MODEL)
