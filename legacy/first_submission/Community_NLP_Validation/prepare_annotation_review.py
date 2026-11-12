import pandas as pd

df = pd.read_csv("validated_community_evidence.csv")

# Preserve the original information
review = df.copy()

# Add fields for independent review
review["reviewer_id"] = ""
review["source_text_verified"] = ""
review["label_verified"] = ""
review["corrected_category"] = ""
review["review_notes"] = ""

review.to_csv(
    "community_annotation_review.csv",
    index=False,
    encoding="utf-8-sig"
)

print("=== ANNOTATION REVIEW PREPARED ===")
print("Records:", len(review))
print("Review columns added successfully.")
print("\nSaved: community_annotation_review.csv")