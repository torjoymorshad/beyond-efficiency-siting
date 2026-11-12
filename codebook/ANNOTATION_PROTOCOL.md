# Annotation protocol (calibration round, main round, blind adjudication)

Roles. Two coders (A, B) who did not design the codebook's study questions
code independently. One adjudicator who is **neither an author nor a coder**
resolves disagreements blind. Record names only in the CRediT statement.

## Step 1 — Training (≈1 hour)
Coders read CODEBOOK_v2.md and code 5 practice documents from outside the
corpus together with the codebook author. Practice documents are not scored.

## Step 2 — Calibration round (30 documents)
1. `python scripts/11_make_annotation_sheets.py --round calibration --n 30`
2. Coders code `calibration_coderA.xlsx` / `calibration_coderB.xlsx` alone.
3. `python scripts/12_agreement.py --round calibration`
4. Meeting (coders + codebook author): discuss **only** the categories with
   α < 0.667 or one-directional disagreement share > 0.75. Revise definitions
   and examples in the codebook; bump the version (v2.1) and log each change in
   CODEBOOK_CHANGELOG.md. Calibration documents are excluded from the main round
   and from model evaluation.
5. If any category still has α < 0.667 after revision, repeat with 20 new
   documents (max. two calibration rounds) or merge/drop that category, and
   report the decision.

## Step 3 — Main round
1. `python scripts/11_make_annotation_sheets.py --round main`
2. Independent coding with the frozen codebook version; no discussion.
3. `python scripts/12_agreement.py --round main` — report these numbers
   (they are the reliability of the final codebook).

## Step 4 — Blind adjudication
1. `python scripts/13_adjudication.py build` — sheet with disagreements only,
   options shown in random order without coder identities.
2. Adjudicator records `decision` and a one-line `rationale` per item.
3. `python scripts/13_adjudication.py merge` → `data/corpus/gold.csv`.

## Reporting thresholds
Krippendorff's α (nominal) with 10,000-resample unit bootstrap 95% CIs per
category; α ≥ 0.80 reliable, 0.667–0.80 tentative (Krippendorff 2018);
coefficients withheld where either coder marked ≤ 2 positives.

## Time budget (≈ 200 documents)
Calibration ≈ 2 h per coder; main round ≈ 8–10 h per coder; adjudication ≈ 3 h.
