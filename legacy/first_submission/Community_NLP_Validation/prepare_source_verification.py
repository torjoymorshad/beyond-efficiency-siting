
import pandas as pd

df = pd.read_csv("nlp_dataset_review.csv").fillna("")

# Create a verification checklist
review = df.copy()

review["headline_matches_source"] = ""
review["source_type_confirmed"] = ""
review["concern_supported_by_text"] = ""
review["corrected_labels"] = ""
review["reviewer_notes"] = ""

# Keep all labels pending until independently checked
review["independent_review"] = "Pending"

review.to_csv(
    "source_verification_checklist.csv",
    index=False,
    encoding="utf-8-sig"
)

print("SOURCE VERIFICATION CHECKLIST")
print("=" * 40)
print("Records:", len(review))
print("Case groups:", review["case_group"].nunique())
print("Pending independent reviews:", len(review))
print("\nSaved: source_verification_checklist.csv")
