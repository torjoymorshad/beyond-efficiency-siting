from pathlib import Path
import pandas as pd

two = pd.read_csv("pareto_results.csv")
three = pd.read_csv("pareto_three_objectives.csv")
integration = pd.read_csv("integration_summary.csv")
nlp = pd.read_csv("ML_Pilot_Predictions_Char.csv")

correct = (
    nlp["noise_label"] == nlp["predicted_noise_label"]
)

two_cities = two.loc[
    two["pareto_optimal"], "city"
].tolist()

three_cities = three.loc[
    three["pareto_optimal_3obj"], "city"
].tolist()

report = f"""EXPLORATORY RESEARCH RESULTS

1. DATASET
Three study cities: Cheonan, Gimhae, Daegu.
Environmental indicators cover different years (2023–2025).

2. TWO-OBJECTIVE PARETO ANALYSIS
Objectives: minimize population density and annual mean temperature.
Non-dominated cities: {", ".join(two_cities)}.

3. THREE-OBJECTIVE PARETO ANALYSIS
Additional objective: minimize water leakage rate.
Non-dominated cities: {", ".join(three_cities)}.

4. KOREAN NLP PILOT
Text segments: {len(nlp)}
Distinct case groups: {nlp["case_group"].nunique()}
Correct predictions: {correct.sum()}
Accuracy: {correct.mean():.1%}

5. INTEGRATION AUDIT
{integration.to_string(index=False)}

6. LIMITATIONS
- Population density is not a direct measure of community acceptance.
- Temperature is not measured data-center cooling energy.
- Water leakage is not available cooling-water capacity.
- Electricity demand does not establish spare grid capacity.
- Existing citywide emissions are not projected data-center emissions.
- NLP texts are preliminary analyst-written paraphrases.
- The NLP cases do not match the three study cities.
- No validated city-level social objective has been implemented.
- Results demonstrate the method, not a final siting recommendation.
"""

Path("research_results_summary.txt").write_text(
    report,
    encoding="utf-8"
)

print(report)
print("\nSaved: research_results_summary.txt")