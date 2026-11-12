
import pandas as pd

df = pd.read_csv("community_annotation_review.csv").fillna("")

report = [
    "KOREAN COMMUNITY EVIDENCE AUDIT",
    "=" * 45,
    f"Total records: {len(df)}",
    f"Source text checked: {(df['source_text_verified'] == 'Yes').sum()}",
    f"Independent reviews completed: {(df['review_status'] == 'Verified').sum()}",
    "",
]

for _, row in df.iterrows():
    report.extend([
        f"Source: {row['source_id']}",
        f"Location: {row['city']}",
        f"Project: {row['project']}",
        f"Original category: {row['concern_category']}",
        f"Reviewed category: {row['corrected_category']}",
        f"Source checked: {row['source_text_verified']}",
        f"Review status: {row['review_status']}",
        f"Notes: {row['review_notes']}",
        f"URL: {row['source_url']}",
        "-" * 45,
    ])

report.extend([
    "",
    "LIMITATIONS",
    "1. Three records are insufficient for meaningful NLP validation.",
    "2. Independent annotation review remains pending.",
    "3. Sources represent different projects and stakeholder groups.",
    "4. No city-level public acceptance scores were established.",
    "5. Source checks do not establish the truth of reported concerns.",
])

with open("community_evidence_audit.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report))

print("\n".join(report))
print("\nSaved: community_evidence_audit.txt")
