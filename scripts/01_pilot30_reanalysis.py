"""Re-analysis of the 30-segment analyst-written pilot (first submission).

Adds what reviewer 1.6 asked for: Wilson 95% CIs, the majority baseline, an
exact McNemar bound for char- vs word-level models, and the fold count.
Inputs: data/pilot30/pilot30_char_predictions.csv (out-of-fold predictions).
The word-level model's per-segment predictions were not retained, so the
McNemar test is reported as the most favourable bound over all pairings
consistent with the published confusion counts.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from lib.stats import wilson_ci, mcnemar_exact
from lib.io import path, put_values

p = pd.read_csv(path("data/pilot30/pilot30_char_predictions.csv"), encoding="utf-8-sig")
n = len(p); groups = p.case_group.nunique()
correct = int(p.correct.astype(str).str.lower().eq("true").sum())
pos = p[p.noise_label == 1]; tp = int((pos.predicted_noise_label == 1).sum())
pos_groups = pos.case_group.nunique()
acc_ci = wilson_ci(correct, n); rec_ci = wilson_ci(tp, len(pos))
base = (n - len(pos)) / n
# word-level: 25/30 correct (Table 5 of first submission)
word_correct = 25
b_min = correct - word_correct            # char right & word wrong, at least
p_min = mcnemar_exact(b_min, 0)            # most favourable to a difference
print(f"n={n}, case groups={groups}, positives={len(pos)} in {pos_groups} groups")
print(f"accuracy {correct}/{n} Wilson95 [{acc_ci[0]:.2f}, {acc_ci[1]:.2f}]; majority baseline {base:.2f}")
print(f"recall {tp}/{len(pos)} Wilson95 [{rec_ci[0]:.2f}, {rec_ci[1]:.2f}]")
print(f"McNemar char vs word: smallest attainable exact p = {p_min:.2f}")
put_values({
    "P30_N": n, "P30_GROUPS": groups, "P30_POS": len(pos), "P30_POS_GROUPS": pos_groups,
    "P30_ACC": f"{correct}/{n}", "P30_ACC_CI": f"{acc_ci[0]:.2f}–{acc_ci[1]:.2f}",
    "P30_REC": f"{tp}/{len(pos)}", "P30_REC_CI": f"{rec_ci[0]:.2f}–{rec_ci[1]:.2f}",
    "P30_BASELINE": f"{base:.2f}", "P30_MCNEMAR_PMIN": f"{p_min:.2f}",
})
