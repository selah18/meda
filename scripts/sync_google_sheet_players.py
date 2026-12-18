#!/usr/bin/env python3
"""Refresh 2019 E.C. player records from the public Google Sheet CSV exports."""
import csv, io, json, os, re, sys
from pathlib import Path
from urllib.parse import urlencode
import requests

ROOT=Path(__file__).resolve().parents[1]
SHEET_ID=os.environ.get('GOOGLE_SHEET_ID','1v1B0PeOgeOJWV8NI7lq4u1ICkgtsilzoVk5c9Or0pTg')
SHEETS=[
 ('አዳማ','Adama City'),('ባህር ዳር','Bahir Dar Kenema'),('ባንክ','Ethiopia Nigd Bank'),
 ('ኤሌክትሪክ','Ethio Electric'),('ቡና','Ethiopia Bunna'),('መድን','Ethiopian Insurance'),
 ('ፋሲል','Fasil Kenema'),('ጋሞ','Gamo Chencha'),('ሀዲያ','Hadiya Hossana'),
 ('ሀላባ','Halaba Ketema'),('ሀዋሳ','Hawassa'),('መቻል','Mechal'),
 ('ነገሌ','Negele Arsi Ketema'),('ቅዱስ ጊዮርጊስ','St. George'),('ሸገር','Sheger Ketema'),
 ('ሲዳማ','Sidama Bunna'),('ወላይታ ዲቻ','Welayta Dicha'),('ወልዋሎ','Welwalo Adigrat')]

def number(value):
    if value is None: return None
    s=str(value).strip()
    if not s: return None
    m=re.search(r'-?\d+(?:\.\d+)?',s)
    if not m: return None
    n=float(m.group())
    return int(n) if n.is_integer() else n

def parse_sheet(name,club,session):
    url=f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?{urlencode({"format":"csv","sheet":name})}'
    r=session.get(url,timeout=30); r.raise_for_status()
    if 'text/html' in r.headers.get('content-type','').lower() or r.text.lstrip().lower().startswith('<!doctype html'):
        raise RuntimeError(f'{name}: Google returned an HTML permission/login page; make the spreadsheet viewable to anyone with the link.')
    rows=list(csv.reader(io.StringIO(r.text)))
    if len(rows)<4: raise RuntimeError(f'{name}: sheet export has too few rows.')
    out=[]
    for row in rows[3:]:
        row=(row+['']*7)[:7]
        raw=(row[0] or '').strip()
        if not raw: continue
        m=re.match(r'^(\d{1,3})\s+(.+?)\s*$',raw)
        number_shirt=m.group(1) if m else None
        player_name=m.group(2).strip() if m else raw
        appearance=minutes=None
        mm=re.search(r'(\d+)\s*/\s*(\d+)',row[2] or '')
        if mm: appearance,minutes=map(int,mm.groups())
        red=number(row[4])
        if red is None and '/' in (row[4] or ''): red=number((row[4] or '').split('/')[-1])
        out.append({'club':club,'name':player_name,'position':(row[1] or '').strip() or 'Unknown',
          'season':'2026/27','season_label':'2019 E.C. (2026/27)','shirt_number':number_shirt,'number':number_shirt,
          'appearances':appearance,'minutes':minutes,'yellow_cards':number(row[3]),'red_cards':red,
          'goals':number(row[5]),'penalty_goals':number(row[6]),'source_scope':'2019 E.C. club worksheet',
          'source_file':'Google Sheets · 2019 E.C. Ethiopian Premier League Players Data','profile_status':'source_sheet_record'})
    if not out: raise RuntimeError(f'{name}: no player records were parsed; refusing to replace existing data.')
    return out

def main():
    session=requests.Session(); session.headers['User-Agent']='Meda-2019EC-Player-Sync/1.0'
    records=[]
    for sheet,club in SHEETS:
        found=parse_sheet(sheet,club,session); print(f'{sheet}: {len(found)} players'); records.extend(found)
    if len(records)<300: raise RuntimeError(f'Only {len(records)} players parsed; refusing to replace the current season dataset.')
    # Keep historic/season-unassigned data, but replace all 2026/27 records exclusively with this sheet.
    players_path=ROOT/'players.json'
    players=json.loads(players_path.read_text(encoding='utf-8'))
    historic=[p for p in players if p.get('season') not in ('2026/27','2026-27','2026-2027')]
    combined=historic+records
    (ROOT/'season_players_2019_ec.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    players_path.write_text(json.dumps(combined,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    html_path=ROOT/'index.html'; html=html_path.read_text(encoding='utf-8')
    match=re.search(r'const\s+players\s*=\s*',html)
    if not match: raise RuntimeError('Embedded players array not found in index.html')
    start=match.end(); _,end=json.JSONDecoder().raw_decode(html[start:])
    html=html[:start]+json.dumps(combined,ensure_ascii=False,separators=(',',':'))+html[start+end:]
    html_path.write_text(html,encoding='utf-8')
    print(f'Updated {len(records)} current-season players across {len(SHEETS)} clubs; retained {len(historic)} historic records.')

if __name__=='__main__': main()
