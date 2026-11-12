import pandas as pd

# Load environmental analysis
environment = pd.read_csv("pareto_three_objectives.csv")

# Load NLP case predictions
nlp = pd.read_csv("ML_Pilot_Predictions_Char.csv")

study_cities = ["Cheonan", "Gimhae", "Daegu"]

# Check whether each study city appears in a case-group name
rows = []

for city in study_cities:
    matches = nlp[
        nlp["case_group"].str.contains(
            city, case=False, na=False, regex=False
        )
    ]

    pareto_row = environment[
        environment["city"] == city
    ].iloc[0]

    rows.append({
        "city": city,
        "environmental_pareto_status":
            bool(pareto_row["pareto_optimal_3obj"]),
        "matching_nlp_segments": len(matches),
        "community_acceptance_score": None,
        "integration_status":
            "No matching city-specific NLP evidence"
            if matches.empty
            else "Matching case found; validation required"
    })

summary = pd.DataFrame(rows)

summary.to_csv(
    "integration_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n=== ENVIRONMENTAL + NLP INTEGRATION AUDIT ===")
print(summary.to_string(index=False))

print("\nSaved: integration_summary.csv")