
import pandas as pd

df = pd.read_csv("authentic_korean_nlp_dataset.csv")

# Preliminary categories requiring human verification
concern_labels = {
    "OPPOSITION",
    "SAFETY",
    "WATER",
    "ENERGY",
    "NOISE",
    "CONSTRUCTION",
    "TRANSPORT",
    "LOCATION",
    "PARTICIPATION"
}

def classify_record(labels):
    categories = set(str(labels).split(";"))

    if categories & concern_labels:
        return "Potential_Community_Concern"

    return "Project_or_Policy_Context"

df["record_type"] = df["concern_labels"].apply(classify_record)

# Preserve the fact that labels have not been independently reviewed
df["independent_review"] = "Pending"

df.to_csv(
    "nlp_dataset_review.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n=== DATASET REVIEW ===")
print("Total records:", len(df))
print("\nRecord types:")
print(df["record_type"].value_counts())

print("\n=== CASE DETAILS ===")
print(
    df[[
        "record_id",
        "city",
        "record_type",
        "concern_labels"
    ]].to_string(index=False)
)

print("\nSaved: nlp_dataset_review.csv")
