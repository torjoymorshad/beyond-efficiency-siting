import pandas as pd

# Load our previous Korean NLP results
df = pd.read_csv("ML_Pilot_Predictions_Char.csv")

# 1. Check dataset
print("=== NLP DATASET SUMMARY ===")
print("Total segments:", len(df))
print("Total articles:", df["article_id"].nunique())
print("Distinct case groups:", df["case_group"].nunique())

# 2. Check classifier performance
correct = (
    df["noise_label"] == df["predicted_noise_label"]
)

print("\n=== CLASSIFIER PERFORMANCE ===")
print("Correct predictions:", correct.sum())
print("Incorrect predictions:", (~correct).sum())
print("Accuracy:", round(correct.mean() * 100, 2), "%")

# 3. Group observations by development case
summary = df.groupby("case_group").agg(
    total_segments=("segment_id", "count"),
    actual_noise=("noise_label", "sum"),
    predicted_noise=("predicted_noise_label", "sum")
).reset_index()

print("\n=== COMMUNITY CONCERN SUMMARY ===")
print(summary.to_string(index=False))

# 4. Save results
summary.to_csv(
    "community_concern_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSuccess! community_concern_summary.csv created.")