# Beyond Efficiency: A Socio-Technical Framework and Exploratory Evidence for Community-Aware AI Data Center Siting in South Korea. — code and data

Code, data and annotation materials for *Beyond Efficiency: A Socio-Technical
Framework and Exploratory Evidence for Community-Aware AI Data Center Siting in
South Korea*.

The paper proposes a four-component framework (regional indicators, Korean
community-concern evidence, multi-objective comparison, participatory
explanation) and reports three **exploratory** analyses. The repository has two
parts, kept separate so that nothing here implies an experiment was run when it
was not:

1. **Reproducible now:** the three exploratory analyses reported in the paper.
2. **Proposed pipeline:** scripts, codebook and templates for the full study.
   They are written and documented but have **not** been run on real data, and
   the paper reports no results from them.

## 1. Analyses reported in the paper

```bash
pip install -r requirements.txt
python scripts/00_round0_agreement.py     # Table 4, Fig. 2
python scripts/01_pilot30_reanalysis.py   # Table 5 (Wilson CIs, baseline, McNemar bound)
python scripts/02_legacy_pareto_raw.py    # Table 2, Fig. 4
```

| Script | Input | Output | Paper |
|---|---|---|---|
| `00_round0_agreement.py` | `data/annotation/round0_table6_marginals.csv` (per-category positives and κ from the first round) | `results/round0_agreement.csv`, `results/fig_round0_alpha.png` | Sec. 4.1, Table 4, Fig. 2 |
| `01_pilot30_reanalysis.py` | `data/pilot30/pilot30_char_predictions.csv` (stored labels and predictions; the 30 sentence texts were not retained) | values in `results/manuscript_values.json` | Sec. 4.2, Table 5, Fig. 3 |
| `02_legacy_pareto_raw.py` | `legacy/first_submission/environmental_data.csv` | `results/legacy_pareto_raw.csv`, `results/fig_legacy_pareto_raw.png` | Sec. 4.3, Table 2, Fig. 4 |

`data/annotation/round0_register_16.csv` lists the 16 first-round records
(identifier, region, date, short Korean excerpt, URL). The two first-round coders
are identified only as coder A and coder B.

`data/regions/fiscal_self_reliance_2026.csv` holds the 2026 fiscal self-reliance
of the ten candidate regions (paper Appendix B). It is the only framework
indicator compiled so far.

**Reconstruction note.** For every first-round category, the reported Cohen's κ
equals the maximum attainable given the two coders' marginals. That happens only
when one coder's positives are a subset of the other's, so each 2×2 table is
fully determined by the marginals; `00_round0_agreement.py` checks this and
rebuilds the tables before computing Krippendorff's α (10,000 unit-bootstrap
replicates, seed 2026).

**Known discrepancy.** `legacy/first_submission/environmental_data.csv` differs
from Table 1 of the first submission in two values (Daegu density 1,583.86 vs
1,606.07; Cheonan mean temperature 13.0 vs 13.1 °C). Neither changes either
frontier. The paper uses the file values and notes the difference.

## 2. Proposed pipeline for the full study (not yet run)

| Step | Script | Needs |
|---|---|---|
| Corpus | `10_build_corpus.py` | BigKinds exports, council minutes, petitions in `data/corpus/raw/` |
| Annotation sheets | `11_make_annotation_sheets.py --round calibration\|main` | corpus |
| Agreement | `12_agreement.py --round calibration\|main` | two coders' completed workbooks |
| Adjudication | `13_adjudication.py build\|merge` | decisions of a non-author, non-coder adjudicator |
| Classifiers | `20_train_eval.py [--klue]` | gold corpus; CUDA GPU for `--klue` (untested) |
| Transfer test | `21_transfer_test.py` | the 30 pilot sentences (not available) |
| LLM baseline (optional) | `22_llm_zeroshot.py` | API key; disclosed baseline only, never gold labels |
| Free-cooling hours | `30_free_cooling_hours.py` | KMA ASOS hourly CSVs |
| Pareto | `31_pareto_siting.py --set technical\|integrated` | filled `data/regions/indicators.csv` |
| Concern scores | `32_aggregate_concerns.py` | gold corpus |
| Frontier comparison | `33_compare_frontiers.py` | both frontiers |

Codebook v2 and the annotation protocol are in `codebook/`. Indicator
definitions and directions are in `data/regions/objectives.csv`; fill
`data/regions/indicators_TEMPLATE.csv` with a source and year for every cell.

| Indicator | Official source |
|---|---|
| Grid headroom (MW) | KEPCO connection-capacity data (한전ON) |
| Free-cooling hours (h/yr) | KMA ASOS hourly temperature |
| Water supply margin (%) | Waterworks statistics (상수도통계) |
| Fiscal self-reliance (%) | Local Finance 365 (지방재정365) |

`tools/fill_manuscript.py` belongs to the proposed pipeline and is not used by
the current paper.

## Copyright and privacy

Korean news texts are not redistributed; records carry URLs and short excerpts
only. Personal names of private individuals must be removed from petitions and
complaints before annotation or release.

## Layout

`lib/` shared code · `scripts/` analyses · `codebook/` codebook v2 and protocol ·
`data/` inputs and templates · `results/` generated outputs ·
`legacy/first_submission/` scripts and data behind the first submission, kept
for traceability.

## Licence

Code: MIT. Annotations and derived data: CC BY 4.0.
