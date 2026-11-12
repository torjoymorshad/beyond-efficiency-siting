"""Transfer test: train on the 30 analyst-written pilot segments, test on the
authentic gold corpus (NOISE). Answers reviewer 1.6 (cue-word leakage).

Needs data/pilot30/pilot30_texts.csv with columns: segment_id,case_group,text,noise_label
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, recall_score, precision_score
from lib.io import path, put_values
from lib.stats import bootstrap_metric

CUES = ["소음", "시끄", "굉음", "냉각팬", "데시벨", "dB"]
p = pd.read_csv(path("data/pilot30/pilot30_texts.csv"), encoding="utf-8-sig")
g = pd.read_csv(path("data/corpus/gold.csv"), encoding="utf-8-sig")
g["input"] = (g.title.fillna("") + " " + g.text.fillna("")).str.strip()
clf = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
                    LogisticRegression(max_iter=2000, class_weight="balanced"))
clf.fit(p.text, p.noise_label)
y, yp = g.NOISE.values, clf.predict(g.input)
def f1(t, q):
    tp = np.sum((t == 1) & (q == 1)); d = np.sum(t == 1) + np.sum(q == 1)
    return 0.0 if d == 0 else 2.0 * tp / d
F, lo, hi = bootstrap_metric(y, yp, f1, g.dispute_id.values)
has_cue = lambda s: s.apply(lambda t: any(c in str(t) for c in CUES))
cue_pilot = has_cue(p[p.noise_label == 1].text).mean()
cue_gold = has_cue(g[g.NOISE == 1].input).mean()
cue_neg_gold = has_cue(g[g.NOISE == 0].input).mean()
print(f"transfer F1 {F:.2f} [{lo:.2f},{hi:.2f}] P={precision_score(y,yp,zero_division=0):.2f} R={recall_score(y,yp,zero_division=0):.2f}")
print(f"explicit noise cue words: pilot positives {cue_pilot:.0%}, gold positives {cue_gold:.0%}, gold negatives {cue_neg_gold:.0%}")
put_values({"TR_F1": f"{F:.2f} [{lo:.2f}, {hi:.2f}]",
            "TR_P": f"{precision_score(y, yp, zero_division=0):.2f}", "TR_R": f"{recall_score(y, yp, zero_division=0):.2f}",
            "CUE_PILOT": f"{cue_pilot:.0%}", "CUE_GOLD_POS": f"{cue_gold:.0%}", "CUE_GOLD_NEG": f"{cue_neg_gold:.0%}"})
