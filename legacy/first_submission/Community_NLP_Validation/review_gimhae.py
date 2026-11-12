
import pandas as pd

file = "community_annotation_review.csv"
df = pd.read_csv(file).fillna("")

mask = df["source_id"] == "GI-01"

df.loc[mask, "source_text_verified"] = "Yes"
df.loc[mask, "corrected_category"] = "OPPOSITION"
df.loc[mask, "review_notes"] = (
    "Checked against OhmyNews, 2020-07-14. "
    "Opposition attributed to an environmental organization, "
    "not a representative resident survey. "
    "Independent label review still required."
)

# Keep the record pending independent review.
df.loc[mask, "review_status"] = "Pending"

df.to_csv(file, index=False, encoding="utf-8-sig")

print("Gimhae source check recorded successfully.")
print("Independent annotation review: Pending")
