"""Write analysis results into the revised manuscript.

  python tools/fill_manuscript.py Beyond_Efficiency_revised.docx Beyond_Efficiency_filled.docx

Every «KEY» placeholder (yellow-highlighted run) is replaced with the value of
KEY in results/manuscript_values.json and its highlight removed. Placeholders
without a value are left highlighted and listed, so nothing is silently blank.
"""
import sys, os, re, json, zipfile, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.io import VALUES
from xml.sax.saxutils import escape

src, dst = sys.argv[1], sys.argv[2]
vals = json.load(open(VALUES, encoding="utf-8"))
z = zipfile.ZipFile(src); xml = z.read("word/document.xml").decode("utf-8")
missing = set()
def run_sub(m):
    run = m.group(0); key = re.search(r"«([A-Z0-9_]+)»", run).group(1)
    if key not in vals:
        missing.add(key); return run
    run = re.sub(r"<w:highlight [^>]*/>", "", run)
    return run.replace(f"«{key}»", escape(vals[key]))
xml = re.sub(r"<w:r>(?:(?!</w:r>).)*?«[A-Z0-9_]+»(?:(?!</w:r>).)*?</w:r>", run_sub, xml, flags=re.S)
tmp = dst + ".tmp"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
    for item in z.infolist():
        out.writestr(item, xml if item.filename == "word/document.xml" else z.read(item.filename))
shutil.move(tmp, dst)
print("filled ->", dst)
print("still unfilled:", ", ".join(sorted(missing)) if missing else "none")
