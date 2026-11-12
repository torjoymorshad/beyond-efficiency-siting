# Beyond Efficiency — reproducibility package

Code, data and annotation materials for *Beyond Efficiency: A Socio-Technical
Machine Learning Framework for Reconciling AI Data Center Expansion with
Environmental and Community Concerns in South Korea* (revised submission).

Every number in the revised manuscript that comes from an analysis is written
by a script below into `results/manuscript_values.json`, under the same key as
the «KEY» placeholder in the manuscript. `tools/fill_manuscript.py` writes the
values into the .docx and lists any that are still missing.

## Run order

| Step | Command | Needs (you provide) | Produces |
|---|---|---|---|
| 0 | `python scripts/00_round0_agreement.py` | — (included) | α + CIs for the 16-record round-0 register; Fig. S1 |
| 1 | `python scripts/01_pilot30_reanalysis.py` | — (included) | Wilson CIs, McNemar bound for the 30-segment pilot |
| 2 | `python scripts/10_build_corpus.py` | BigKinds .xlsx exports / CSVs in `data/corpus/raw/` | `data/corpus/corpus.csv` |
| 3 | `python scripts/11_make_annotation_sheets.py --round calibration --n 30` | corpus | blind coder workbooks |
| 4 | `python scripts/12_agreement.py --round calibration` | coded calibration workbooks | calibration α; revise codebook |
| 5 | `python scripts/11_make_annotation_sheets.py --round main` then `12_agreement.py --round main` | coded main workbooks | Table 4, Fig. 4 |
| 6 | `python scripts/13_adjudication.py build` / `merge` | adjudicator decisions | `data/corpus/gold.csv` |
| 7 | `python scripts/20_train_eval.py [--klue] [--llm results/llm_zeroshot.csv]` | gold corpus (+GPU for `--klue`) | Table 5 |
| 7b | `python scripts/22_llm_zeroshot.py` (optional) | `ANTHROPIC_API_KEY` | zero-shot baseline |
| 8 | `python scripts/21_transfer_test.py` | `data/pilot30/pilot30_texts.csv` (the 30 segments) | transfer test, cue-word shares |
| 9 | `python scripts/30_free_cooling_hours.py` | KMA ASOS hourly CSVs in `data/regions/kma/` | free-cooling hours |
| 10 | fill `data/regions/indicators.csv` from the template | official values + source/year per cell | Table 2 |
| 11 | `python scripts/31_pareto_siting.py --set technical` | indicators | Fig. 2, Fig. 3 |
| 12 | `python scripts/32_aggregate_concerns.py` | gold corpus | region concern scores |
| 13 | `python scripts/31_pareto_siting.py --set integrated` then `33_compare_frontiers.py` | — | Table 6, Fig. 5 |
| 14 | `python tools/fill_manuscript.py in.docx out.docx` | — | filled manuscript |

`pip install -r requirements.txt`. Steps 0–1 and 9–14 run on a laptop. The
`--klue` option fine-tunes `klue/roberta-base` once per category and fold
(4 epochs, lr 2e-5, max length 256); use a CUDA GPU. This option was written
against the Hugging Face Transformers API but could not be executed in the
environment where the package was assembled, so run it once on a small subset
before the full run.

## Data sources to collect (step 10)

| Column | Official source | Notes |
|---|---|---|
| grid_headroom_mw | KEPCO published substation / feeder connection-capacity data (한전ON) | sum of available capacity of substations serving the unit; record substation list |
| free_cooling_hours | KMA ASOS hourly temperature (data.kma.go.kr) | nearest ASOS station; ≥ 5 recent complete years |
| water_margin_pct | Ministry of Environment Waterworks Statistics (상수도통계) | (facility capacity − peak daily supply) / capacity |
| fiscal_self_reliance_pct | Ministry of the Interior and Safety, Local Finance 365 (지방재정365) | 재정자립도, same year for all units |
| population_density | KOSIS resident registration / cadastral area | context only, not an objective |

Fill `*_source` and `*_year` for every cell: this is the source-to-cell
register the reviewers asked for. Use one spatial unit per region and state it.

## Corpus collection (step 2)

BigKinds (bigkinds.or.kr) news search, 2018-01-01 to the collection date, query
`데이터센터 AND (주민 OR 반대 OR 우려 OR 민원 OR 소음 OR 전자파 OR 허가)` plus each
region name; export to Excel. Add council minutes (지방의회 회의록 검색) and
petitions/civil complaints as CSV (`doc_id,date,source,doc_type,title,text,url`).
Target: 200–400 documents after de-duplication.

**Copyright.** News text is not redistributed. The public release contains
metadata, URLs, the 200-character BigKinds lede, labels and evidence spans.

## Known issue carried over from the first submission

`legacy/first_submission/environmental_data.csv` differs from Table 1 of the
first submission (e.g., Daegu density 1,583.86 vs 1,606.07; Cheonan mean
temperature 13.0 vs 13.1 °C). The revised analysis does not use these values;
the legacy files are kept only so the first-submission results stay traceable.

## Layout

`lib/` shared code · `scripts/` analysis steps · `codebook/` codebook v2 and
annotation protocol · `data/` inputs and templates · `results/` generated ·
`legacy/first_submission/` scripts and data behind the first submission.

## Licence

Code: MIT. Annotations and derived data: CC BY 4.0.
