import pandas as pd

# Load Korean community evidence
df = pd.read_csv("korean_community_evidence.csv")

print("=== COMMUNITY EVIDENCE VALIDATION ===")

print("\nTotal source records:", len(df))

print("\nLocations:")
print(df["city"].value_counts())

print("\nMissing information:")
print(df.isnull().sum())

print("\nConcern categories:")
print(df["concern_category"].value_counts())

print("\nReview status:")
print(df["review_status"].value_counts())

# Identify incomplete records
incomplete = df[
    df[["original_korean_text", "concern_category"]]
    .isnull()
    .any(axis=1)
]

print("\n=== INCOMPLETE RECORDS ===")
print(incomplete.to_string(index=False))

df.to_csv(
    "validated_community_evidence.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved: validated_community_evidence.csv")