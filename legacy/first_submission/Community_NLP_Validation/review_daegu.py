
import pandas as pd

file = "community_annotation_review.csv"

df = pd.read_csv(file).fillna("")

mask = df["source_id"] == "DG-01"

df.loc[mask, "source_text_verified"] = "Yes"
df.loc[mask, "corrected_category"] = "CONSTRUCTION;TRANSPORT"
df.loc[mask, "review_notes"] = (
    "Verified against Maeil Newspaper, 2023-10-18. "
    "Residents raised concerns about transportation, parking, "
    "road access, and possible construction-related property damage. "
    "This concerns an existing government data center, "
    "not a proposed AI data center. "
    "Independent annotation review remains pending."
)

df.loc[mask, "review_status"] = "Pending"

df.to_csv(file, index=False, encoding="utf-8-sig")

print("Daegu source check recorded successfully.")
print("Corrected categories: CONSTRUCTION;TRANSPORT")
print("Independent annotation review: Pending")
