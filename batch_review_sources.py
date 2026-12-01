"""Interactive local batch review. Opens original URLs only on request; no scraping."""
import argparse
import csv
from datetime import date
from pathlib import Path
import os
import shutil
import webbrowser
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'data' / 'corpus_v2' / 'source_verification_review_queue.csv'
OUTPUT = SOURCE.with_name('source_verification_human_review.csv')
REQUIRED = {'record_id','title','date','region','url','human_verification_status','eligibility_decision','confirmed_title','confirmed_date','confirmed_region','confirmed_project_id','confirmed_event_id','text_use_permission','reviewer','reviewed_on','review_evidence_notes'}

def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames or []
    if not REQUIRED <= set(headers):
        raise ValueError('Missing columns: ' + ', '.join(sorted(REQUIRED-set(headers))))
    if len({r['record_id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate record IDs')
    return headers, rows

def save(path, headers, rows):
    temp = path.with_suffix('.tmp')
    with temp.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader(); w.writerows(rows)
    os.replace(temp, path)

def pick(rows, size, revisit=False):
    pending = [r for r in rows if r['human_verification_status'] != 'verified']
    if not revisit:
        pending = [r for r in pending if not r['reviewed_on']]
    return sorted(pending, key=lambda r: ({'P1':0,'P2':1,'P3':2}.get(r.get('review_priority'),3), r['record_id']))[:size]

def ask_confirmed(label, candidate):
    print(f'  Candidate {label}: {candidate or "(missing)"}')
    while True:
        v = input('  Enter = personally confirmed candidate; type correction; ? = unknown: ').strip()
        if v == '?': return ''
        if v: return v
        if candidate: return candidate
        print('  No candidate value. Type a value or ?.')

def valid_date(s):
    if not s: return True
    try: return date.fromisoformat(s).isoformat() == s
    except ValueError: return False

def append_note(row, note):
    old = row.get('review_evidence_notes','').strip()
    row['review_evidence_notes'] = (old + '\n' if old else '') + note

def review(row, reviewer):
    print('\n'+'='*65)
    print(f"{row['record_id']} | {row.get('source','')} | {row.get('candidate_disposition','')}")
    print(row['url']); print('Registered title:', row['title']); print('Observed page title:', row.get('page_title',''))
    print('Registered date:', row['date'], '| Observed page date:', row.get('page_date',''))
    print('Registered region:', row['region'])
    print('Audit note:', row.get('next_required_action',''))
    print('Inspect original content first. i=eligible candidate, c=context, e=exclude, u=inaccessible, p=uncertain, s=skip, q=quit')
    while True:
        choice = input('Decision: ').strip().lower()
        if choice in ('i','c','e','u','p','s','q'): break
    if choice in ('s','q'): return choice
    if choice in ('i','c','e'):
        if input('Personally inspected original source or lawful original copy? [y/N] ').strip().lower() != 'y':
            print('No decision saved. Use p or u if unresolved.'); return 's'
        title = ask_confirmed('title', row['title'])
        day = ask_confirmed('publication date (YYYY-MM-DD)', row['date'])
        while not valid_date(day):
            day = input('Enter full YYYY-MM-DD or ? if unavailable: ').strip(); day = '' if day=='?' else day
        region = ask_confirmed('region (N/A if irrelevant; ? if uncertain)', row['region'])
        if choice=='e' and not region: region='N/A'
        note = input('Short evidence note (observed content, location, reason; explain unknown fields): ').strip()
        if not note: print('No decision saved: evidence note required.'); return 's'
        if not title or not region:
            status, decision = 'pending', 'pending'
        else:
            status = 'verified'
            # Inclusion stays pending unless the event and project are established.
            decision = {'i':'pending','c':'context_only','e':'exclude'}[choice]
        if choice=='i': note = 'Candidate include; final eligibility/event grouping pending. ' + note
        row.update(confirmed_title=title, confirmed_date=day, confirmed_region=region)
        if not row.get('text_use_permission'): row['text_use_permission']='unknown'
    else:
        note = input('Short note (access problem or unresolved question): ').strip()
        if not note: print('No decision saved: note required.'); return 's'
        status, decision = ('inaccessible' if choice=='u' else 'pending'), 'pending'
    row.update(human_verification_status=status, eligibility_decision=decision, reviewer=reviewer, reviewed_on=date.today().isoformat())
    if 'annotation_ready' in row: row['annotation_ready']='no'
    append_note(row, f"[{date.today().isoformat()} | {reviewer} | {status}] {note} Source: {row['url']}")
    return 'saved'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--size',type=int,default=10,choices=range(1,21),metavar='1-20')
    ap.add_argument('--revisit',action='store_true',help='Include previously attempted unresolved records')
    args=ap.parse_args()
    headers,rows=read_csv(OUTPUT if OUTPUT.exists() else SOURCE)
    batch=pick(rows,args.size,args.revisit)
    if not batch: print('No records in this queue. Use --revisit for unresolved records.'); return
    if OUTPUT.exists():
        backup=OUTPUT.with_name(OUTPUT.stem+'_before_batch_'+date.today().isoformat()+'.csv')
        if not backup.exists(): shutil.copy2(OUTPUT,backup)
    reviewer=input('Reviewer name/ID: ').strip()
    if not reviewer: print('Reviewer required.'); return
    print('Batch:', ', '.join(r['record_id'] for r in batch))
    if input('Open these original URLs in browser tabs? [y/N] ').strip().lower()=='y':
        for row in batch:
            p=urlparse(row['url'])
            if p.scheme in ('http','https') and p.netloc: webbrowser.open_new_tab(row['url'])
    try:
        for row in batch:
            result=review(row,reviewer)
            if result=='q': break
            if result=='saved': save(OUTPUT,headers,rows); print('Saved', row['record_id'])
    except (KeyboardInterrupt,EOFError): print('\nStopped. Previously saved records retained.')
    print('\nTotal:',len(rows),'| Verified content:',sum(r['human_verification_status']=='verified' for r in rows),'| Inaccessible:',sum(r['human_verification_status']=='inaccessible' for r in rows),'| Pending:',sum(r['human_verification_status']=='pending' for r in rows))
    print('First-pass attempts (recorded date):',sum(bool(r['reviewed_on']) for r in rows))
    print('Output:',OUTPUT)
    print('Verified content is not final annotation eligibility. Unknown permissions and event IDs remain unresolved.')

if __name__=='__main__': main()
