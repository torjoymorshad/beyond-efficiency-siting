
import pandas as pd
from pathlib import Path

files = {
    "Environmental Data": "environmental_data.csv",
    "Two-Objective Pareto": "pareto_results.csv",
    "Three-Objective Pareto": "pareto_three_objectives.csv",
    "Pareto Comparison": "pareto_model_comparison.csv",
    "Sensitivity Analysis": "sensitivity_results.csv",
    "Hypothetical Social Scenarios": "integrated_scenario_results.csv",
    "Community Evidence": "Community_NLP_Validation/community_evidence_for_paper.csv",
}

report = ["SECTION 5 - RESEARCH RESULTS", "=" * 50]

for title, filename in files.items():
    report.append(f"\n=== {title} ===")

    if Path(filename).exists():
        df = pd.read_csv(filename)
        report.append(df.to_string(index=False))
        print(f"Loaded: {filename}")
    else:
        report.append(f"Missing file: {filename}")
        print(f"Missing: {filename}")

report.extend([
    "",
    "RESEARCH LIMITATIONS",
    "Community concern scores in the Pareto scenarios are hypothetical.",
    "Three source records are insufficient for independent NLP validation.",
    "Community evidence is not a city-level public acceptance measurement."
])

Path("section5_results_summary.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nSUCCESS!")
print("Created: section5_results_summary.txt")
