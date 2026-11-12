
import pandas as pd

# Load reviewed evidence
df = pd.read_csv("community_annotation_review.csv").fillna("")

# Use corrected categories where available
df["final_category"] = df["corrected_category"].where(
    df["corrected_category"] != "",
    df["concern_category"]
)

# Prepare research summary
summary = df[[
    "source_id",
    "city",
    "project",
    "final_category",
    "source_text_verified",
    "review_status",
    "source_url"
]].copy()

summary.to_csv(
    "community_evidence_for_paper.csv",
    index=False,
    encoding="utf-8-sig"
)

print("=== COMMUNITY EVIDENCE FOR RESEARCH PAPER ===")
print(summary.to_string(index=False))

print("\nSaved: community_evidence_for_paper.csv")

print("\nIMPORTANT:")
print("These are documented concern categories.")
print("They are NOT numerical public acceptance scores.")
print("Independent annotation review is still pending.")
