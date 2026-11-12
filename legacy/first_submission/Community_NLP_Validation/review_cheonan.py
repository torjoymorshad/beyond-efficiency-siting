
import pandas as pd

file = "community_annotation_review.csv"

df = pd.read_csv(file).fillna("")

mask = df["source_id"] == "CH-02"

df.loc[mask, "source_text_verified"] = "Yes"
df.loc[mask, "corrected_category"] = "ENERGY;WATER;EMPLOYMENT"
df.loc[mask, "review_notes"] = (
    "Checked against Yonhap News, 2026-09-28. "
    "The statement was attributed to the Chungnam Environmental "
    "Movement Federation. It concerns regional electricity demand, "
    "water use, and limited local employment benefits. "
    "Cheonan was one of several cities mentioned. "
    "This is not evidence of representative Cheonan resident opinion. "
    "Independent annotation review remains pending."
)

df.loc[mask, "review_status"] = "Pending"

df.to_csv(file, index=False, encoding="utf-8-sig")

print("Cheonan/Chungnam source check recorded successfully.")
print("Corrected categories: ENERGY;WATER;EMPLOYMENT")
print("Independent annotation review: Pending")
