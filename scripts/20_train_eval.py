"""Train and evaluate concern classifiers on the authentic gold corpus.

  python scripts/20_train_eval.py            # TF-IDF baselines only (CPU)
  python scripts/20_train_eval.py --klue     # + fine-tuned klue/roberta-base (GPU advised)
  python scripts/20_train_eval.py --llm results/llm_zeroshot.csv   # + optional LLM run

Protocol (reported in the manuscript):
  * one binary classifier per codebook-v2 concern with >= MIN_POS positives;
  * StratifiedGroupKFold (k=5) with groups = dispute_id, so no dispute appears
    in both training and test folds; same folds for every model;
  * metrics computed ONCE on pooled out-of-fold predictions (not averaged
    over folds, which is unstable when a fold has few positives);
  * 95% CIs by cluster bootstrap over disputes (5,000 resamples);
  * model comparison: exact McNemar on per-document correctness and a paired
    cluster-bootstrap test of the F1 difference.
"""
import sys, os, argparse, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, precision_score, recall_score
from lib.io import path, put_values
from lib.stats import bootstrap_metric, paired_bootstrap_diff, mcnemar_exact
from lib.codebook import CONCERNS

ap = argparse.ArgumentParser()
ap.add_argument("--klue", action="store_true")
ap.add_argument("--llm", default=None)
ap.add_argument("--k", type=int, default=5)
ap.add_argument("--min_pos", type=int, default=10)
a = ap.parse_args()

g = pd.read_csv(path("data/corpus/gold.csv"), encoding="utf-8-sig")
g["input"] = (g.title.fillna("") + " " + g.text.fillna("")).str.strip()
groups = g.dispute_id.values
cats = [c for c in CONCERNS if g[c].sum() >= a.min_pos]
skipped = [c for c in CONCERNS if c not in cats]

def tfidf(analyzer, ngr):
    return make_pipeline(TfidfVectorizer(analyzer=analyzer, ngram_range=ngr, sublinear_tf=True, min_df=2),
                         LogisticRegression(max_iter=2000, class_weight="balanced", C=1.0))

def klue_predict(train_txt, train_y, test_txt):
    """Fine-tune klue/roberta-base for one binary label; returns 0/1 predictions."""
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    torch.manual_seed(2026)
    name = "klue/roberta-base"; dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2).to(dev)
    enc = lambda t: tok(list(t), truncation=True, max_length=256, padding=True, return_tensors="pt")
    X = enc(train_txt); y = torch.tensor(np.asarray(train_y), dtype=torch.long)
    pos_w = (len(y) - y.sum()) / max(1, y.sum())
    lossf = torch.nn.CrossEntropyLoss(weight=torch.tensor([1.0, float(pos_w)]).to(dev))
    opt = torch.optim.AdamW(model.parameters(), lr=2e-5, weight_decay=0.01)
    model.train(); bs = 16
    for _ in range(4):
        perm = torch.randperm(len(y))
        for i in range(0, len(y), bs):
            ix = perm[i:i + bs]
            out = model(input_ids=X["input_ids"][ix].to(dev), attention_mask=X["attention_mask"][ix].to(dev))
            loss = lossf(out.logits, y[ix].to(dev)); loss.backward(); opt.step(); opt.zero_grad()
    model.eval(); T = enc(test_txt); preds = []
    with torch.no_grad():
        for i in range(0, len(test_txt), 32):
            out = model(input_ids=T["input_ids"][i:i + 32].to(dev), attention_mask=T["attention_mask"][i:i + 32].to(dev))
            preds += out.logits.argmax(-1).cpu().tolist()
    return np.array(preds)

models = {"TFIDF_CHAR": lambda: tfidf("char_wb", (2, 4)), "TFIDF_WORD": lambda: tfidf("word", (1, 2))}
names = list(models) + (["KLUE_ROBERTA"] if a.klue else [])
oof = {m: {} for m in names}
for c in cats:
    y = g[c].values
    folds = list(StratifiedGroupKFold(n_splits=a.k, shuffle=True, random_state=2026).split(g, y, groups))
    for m in names:
        pred = np.zeros(len(g), int)
        for tr, te in folds:
            if m == "KLUE_ROBERTA":
                pred[te] = klue_predict(g.input.values[tr], y[tr], g.input.values[te])
            else:
                clf = models[m](); clf.fit(g.input.values[tr], y[tr]); pred[te] = clf.predict(g.input.values[te])
        oof[m][c] = pred
    fold_pos = [int(y[te].sum()) for _, te in folds]
    print(f"{c}: positives per test fold {fold_pos}")
if a.llm:
    L = pd.read_csv(a.llm).set_index("doc_id").loc[g.doc_id]
    names.append("LLM_ZEROSHOT"); oof["LLM_ZEROSHOT"] = {c: L[c].values.astype(int) for c in cats}

def f1(t, p):
    """Fast binary F1 (positive class), 0 when undefined."""
    tp = np.sum((t == 1) & (p == 1)); d = np.sum(t == 1) + np.sum(p == 1)
    return 0.0 if d == 0 else 2.0 * tp / d
rows, vals = [], {}
for c in cats:
    y = g[c].values
    for m in names:
        p = oof[m][c]
        F, lo, hi = bootstrap_metric(y, p, f1, groups)
        rows.append(dict(category=c, model=m, n_pos=int(y.sum()),
                         precision=round(precision_score(y, p, zero_division=0), 3),
                         recall=round(recall_score(y, p, zero_division=0), 3),
                         f1=round(F, 3), f1_lo=round(lo, 3), f1_hi=round(hi, 3)))
        vals[f"NLP_F1_{m}_{c}"] = f"{F:.2f} [{lo:.2f}, {hi:.2f}]"
    for cm in [m for m in ("KLUE_ROBERTA", "LLM_ZEROSHOT") if m in names]:
        pk, pb = oof[cm][c], oof["TFIDF_CHAR"][c]
        b = int(((pk == y) & (pb != y)).sum()); cc = int(((pk != y) & (pb == y)).sum())
        d, lo, hi, pv = paired_bootstrap_diff(y, pk, pb, f1, groups)
        pm = mcnemar_exact(b, cc)
        vals[f"NLP_CMP_{cm}_{c}"] = f"ΔF1 = {d:+.2f} [{lo:+.2f}, {hi:+.2f}], paired-bootstrap p = {pv:.3f}; McNemar p = {pm:.3f}"
        for r in rows:
            if r["category"] == c and r["model"] == cm:
                r.update(vs_char_dF1=round(d, 3), vs_char_paired_p=round(pv, 4), vs_char_McNemar_p=round(pm, 4))
# macro-F1 across evaluated categories
for m in names:
    mf = np.mean([f1(g[c].values, oof[m][c]) for c in cats])
    vals[f"NLP_MACROF1_{m}"] = f"{mf:.2f}"
out = pd.DataFrame(rows); out.to_csv(path("results/nlp_results.csv"), index=False)
pd.DataFrame({f"{m}__{c}": oof[m][c] for m in names for c in cats}).assign(doc_id=g.doc_id.values)\
  .to_csv(path("results/nlp_oof_predictions.csv"), index=False)
print(out.to_string(index=False))
for c in skipped:
    for m in names:
        vals[f"NLP_F1_{m}_{c}"] = f"– (<{a.min_pos} positives)"
for c in CONCERNS:
    vals[f"NLP_NPOS_{c}"] = int(g[c].sum())
vals.update({"NLP_K": a.k, "NLP_CATS": ", ".join(cats), "NLP_SKIPPED": ", ".join(skipped) or "none",
             "NLP_N_DISPUTES": g.dispute_id.nunique()})
put_values(vals)
