
import pandas as pd
from html import escape
from pathlib import Path

df = pd.read_csv(
    "source_verification_checklist.csv",
    dtype=str
).fillna("")

html = [
    "<!DOCTYPE html>",
    '<html lang="ko">',
    '<head><meta charset="UTF-8">',
    "<title>Korean NLP Source Verification</title>",
    "<style>",
    "body{font-family:Arial,sans-serif;margin:30px;line-height:1.5}",
    "table{border-collapse:collapse;width:100%}",
    "th,td{border:1px solid #ccc;padding:10px;text-align:left}",
    "th{background:#eee}",
    "</style></head><body>",
    "<h1>Korean NLP Source Verification</h1>",
    f"<p>Total records: {len(df)}</p>",
    "<p>Open each source and check its headline and concern labels.</p>",
    "<table><tr><th>ID</th><th>City</th>"
    "<th>Korean headline</th><th>Labels</th><th>Source</th></tr>"
]

for _, row in df.iterrows():
    url = escape(str(row["source_url"]), quote=True)

    html.append(
        "<tr>"
        f"<td>{escape(str(row['record_id']))}</td>"
        f"<td>{escape(str(row['city']))}</td>"
        f"<td>{escape(str(row['original_korean_text']))}</td>"
        f"<td>{escape(str(row['concern_labels']))}</td>"
        f'<td><a href="{url}" target="_blank" rel="noopener noreferrer">Open article</a></td>'
        "</tr>"
    )

html.extend(["</table>", "</body></html>"])

Path("source_review.html").write_text(
    "\n".join(html),
    encoding="utf-8"
)

print("SUCCESS!")
print("Created: source_review.html")
print("Records included:", len(df))
