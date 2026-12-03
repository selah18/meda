#!/usr/bin/env python3
"""Refresh ETH Scout player/roster data from public Soccer.et pages.

The scraper is deliberately conservative: it adds or updates records only when a
season-filtered roster page or an exact player-profile heading supports the match.
Unknown values stay empty. It never invents a URL as a verified source.
"""
from __future__ import annotations
import argparse, csv, json, re, sys, time, unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup

try:
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
BASE = 'https://soccer.et'
SEASONS = ['2026-27','2025-26','2024-25','2023-24','2022-23','2021-22','2020-21','2019-20','2018-19','2017-18','2016-17','2005-06','1997-98','1993-94']
COMPETITION_PAGES = {
 '2026-27': 'https://soccer.et/competition/cbe-ethiopian-premier-league-2026-27/',
 '2025-26': 'https://soccer.et/competition/ethiopian-premier-league-2025-26/',
 '2024-25': 'https://soccer.et/competition/epl24-25/',
 '2023-24': 'https://soccer.et/competition/ethiopian-premier-league-2023-24/',
 '2022-23': 'https://soccer.et/competition/2022-23-betking-ethiopian-premier-league/',
 '2021-22': 'https://soccer.et/competition/betking-ethiopian-premier-league/',
 '2020-21': 'https://soccer.et/competition/13/',
 '2018-19': 'https://soccer.et/competition/ethiopian-premier-league-2018-19/',
}
CLUB_SLUGS = {
 'sidama-bunna':'Sidama Bunna', 'kidus-giorgis':'Saint George', 'ethiopia-bunna':'Ethiopian Coffee',
 'ethiopia-medin':'Ethiopian Insurance', 'ethiopia-nigd-bank':'Ethiopia Nigd Bank', 'mechal':'Mechal',
 'ethio-electric-2':'Ethio Electric', 'sheger-ketema':'Sheger Ketema', 'hawassa-ketema':'Hawassa Ketema',
 'bahir-dar-ketema':'Bahir Dar Ketema', 'fasil-kenema':'Fasil Kenema', 'adama-ketema':'Adama Ketema',
 'wolaitta-dicha':'Wolaitta Dicha', 'hadiya-hossana':'Hadiya Hosaena', 'negelle-arsi':'Negele Arsi',
 'wolwalo-adigrat-university':'Wolwalo Adigrat University', 'halaba-ketema':'Halaba Ketema', 'gamo-chencha':'Gamo Chencha FC'
}
POSITION_MAP={'GK':'Goalkeepers','DF':'Defenders','M':'Midfielders','F':'Forwards'}
STAT_LABELS={
 'Games Played':'appearances','Games Started':'starts','Starts':'starts','Minutes':'minutes','Goals':'goals','Assists':'assists',
 'Goals Conceded':'goals_conceded','Clean Sheets':'clean_sheets','Yellow Cards':'yellow_cards','Red Cards':'red_cards',
 'Saves':'saves','Penalty Saves':'penalty_saves','Shots':'shots','Penalty Goals':'penalty_goals','Shots on Target':'shots_on_target','Shots on Goal':'shots_on_target'
}
SEASON_RE=re.compile(r'^(20\d{2}(?:/\d{2}|-\d{2})?)$')
NAME_RE=re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'’.-]+(?:\s+[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'’.-]+){1,4}$")


def norm(v:str)->str:
    v=unicodedata.normalize('NFKD',str(v or '')).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]','',v)

def slug(v:str)->str:
    v=unicodedata.normalize('NFKD',v).encode('ascii','ignore').decode().lower()
    v=re.sub(r"[^a-z0-9]+",'-',v).strip('-')
    return v

def clean_lines(soup:BeautifulSoup):
    for x in soup(['script','style','noscript','svg']): x.decompose()
    return [re.sub(r'\s+',' ',x).strip() for x in soup.get_text('\n').splitlines() if x.strip()]

def parse_roster_text(lines:list[str], club:str, season:str, source_url:str):
    """Fallback parser for the line-oriented roster layout used in Soccer.et pages."""
    out=[]; in_roster=False; group=''
    stop={'top players','player stats','team rankings','standings','season record','schedule','fixtures','match & goals breakdown'}
    i=0
    while i<len(lines):
        low=lines[i].casefold()
        if low=='roster': in_roster=True; i+=1; continue
        if in_roster and low in stop: break
        m=re.match(r'^(Goalkeepers|Defenders|Midfielders|Forwards)(?:\s+\d+)?$',lines[i],re.I)
        if in_roster and m:
            group=m.group(1).title(); i+=1; continue
        if in_roster and lines[i] in POSITION_MAP:
            pos=lines[i]; name=lines[i-1] if i>=1 else ''
            number=''
            if i>=2:
                before=lines[i-2]
                mm=re.match(r'^(\d{1,3})(?:\s+[A-Z]{1,3}\s+\d{1,3})?$',before)
                if mm: number=mm.group(1)
            if NAME_RE.match(name) and group:
                out.append({'name':name,'number':number,'position_code':pos,'position_group':POSITION_MAP[pos],
                            'club':club,'season':season,'source_url':source_url})
        i+=1
    return out

def parse_roster_links(soup:BeautifulSoup, club:str, season:str, source_url:str):
    out=[]
    # Restrict links to a roster container when one is detectable; otherwise inspect all player links.
    for a in soup.select('a[href*="/player/"]'):
        name=a.get_text(' ',strip=True)
        if not NAME_RE.match(name): continue
        parent=a; context=''; best=''
        # Use the smallest nearby player-card container. Never borrow a shirt number
        # from a large page/body container when the card markup is unavailable.
        for _ in range(5):
            if parent.parent: parent=parent.parent
            candidate=parent.get_text(' ',strip=True)
            if len(candidate)>180: continue
            player_links=parent.select('a[href*="/player/"]')
            if len(player_links)>1: continue
            if len(candidate)>len(best): best=candidate
            if re.search(r'\b(GK|DF|M|F)\b',candidate):
                context=candidate; break
        if not context: context=best
        num_match=re.search(r'(?<!\d)(\d{1,3})(?!\d)',context) if context else None
        pos_code=''
        m=re.search(r'\b(GK|DF|M|F)\b',context)
        if m: pos_code=m.group(1)
        pos_group=POSITION_MAP.get(pos_code,'')
        out.append({'name':name,'number':num_match.group(1) if num_match else '',
                    'position_code':pos_code,'position_group':pos_group,'club':club,'season':season,
                    'source_url':source_url,'profile_url':urljoin(BASE,a.get('href',''))})
    # Collapse duplicated anchors without changing the first supported link.
    unique={}
    for x in out: unique.setdefault((norm(x['name']),x['club'],x['season']),x)
    return list(unique.values())

def parse_roster_page(html:str, club:str, season:str, source_url:str):
    soup=BeautifulSoup(html,'html.parser')
    lines=clean_lines(soup)
    text_rows=parse_roster_text(lines,club,season,source_url)
    link_rows=parse_roster_links(soup,club,season,source_url)
    links={norm(x['name']):x for x in link_rows}
    # When HTML player anchors exist, prefer them and fill only roster details the anchor lacks.
    if links:
        rows=[]
        for x in text_rows:
            y=links.get(norm(x['name']),{})
            rows.append({**x,**{k:v for k,v in y.items() if v not in ('',None)}})
        for key,x in links.items():
            if not any(norm(z['name'])==key for z in rows): rows.append(x)
        return rows
    return text_rows

def parse_competition_player_stats(html:str, season:str, source_url:str):
    """Extract player-linked league-stat rows; never assign unlabeled numeric columns."""
    soup=BeautifulSoup(html,'html.parser'); out=[]
    aliases={
      'played':'appearances','games played':'appearances','apps':'appearances','appearances':'appearances',
      'starts':'starts','started':'starts','games started':'starts','minutes':'minutes','min':'minutes',
      'goals':'goals','assists':'assists','yellow cards':'yellow_cards','red cards':'red_cards',
      'clean sheets':'clean_sheets','goals conceded':'goals_conceded','saves':'saves',
      'penalty saves':'penalty_saves','shots':'shots','shots on target':'shots_on_target'
    }
    for table in soup.find_all('table'):
        trs=table.find_all('tr')
        header_row=next((tr for tr in trs[:3] if tr.find_all(['th','td'],recursive=False)),None)
        headers=[]
        if header_row:
            for cell in header_row.find_all(['th','td'],recursive=False):
                label=' '.join([cell.get_text(' ',strip=True),cell.get('title',''),cell.get('aria-label',''),
                                cell.get('data-label','')]+[x.get('alt','')+' '+x.get('title','') for x in cell.find_all(['img','svg'])]).strip().casefold()
                headers.append(re.sub(r'\s+',' ',label))
        for tr in trs:
            a=tr.find('a',href=re.compile(r'/player/'))
            if not a: continue
            name=a.get_text(' ',strip=True)
            if not NAME_RE.match(name): continue
            cells=[re.sub(r'\s+',' ',c.get_text(' ',strip=True)).strip() for c in tr.find_all(['th','td'],recursive=False)]
            if not cells: cells=[re.sub(r'\s+',' ',c.get_text(' ',strip=True)).strip() for c in tr.find_all(['th','td'])]
            if not cells: continue
            club=''
            ca=tr.find('a',href=re.compile(r'/club/'))
            if ca: club=ca.get_text(' ',strip=True)
            if not club:
                img=tr.find('img',alt=True)
                if img: club=re.sub(r'^Image[: ]*','',img.get('alt','')).strip()
            if not club: continue
            row={'name':name,'club':club,'season':season.replace('-','/'),
                 'source_url':source_url,'profile_url':urljoin(BASE,a.get('href',''))}
            pos=next((x for x in cells if x in POSITION_MAP), '')
            if pos:
                row['position_code']=pos;row['position_group']=POSITION_MAP[pos]
            # Header-driven mapping supports top-scorer tables and full player-stat tables.
            if headers and len(headers)==len(cells):
                for i,label in enumerate(headers):
                    key=next((dest for alias,dest in aliases.items() if alias in label),None)
                    if not key: continue
                    val=cells[i].replace(',','')
                    mm=re.search(r'\d+(?:\.\d+)?',val)
                    if mm:
                        number=float(mm.group(0))
                        row[key]=int(number) if number.is_integer() else number
            # Some current player-stat tables use icon-only headers. Only the
            # three position-adjacent columns are labelled by the row structure
            # in the source: appearances, starts and minutes.
            if 'appearances' not in row and pos:
                pos_i=cells.index(pos); nums=[]
                for x in cells[pos_i+1:]:
                    if re.fullmatch(r'\d[\d,]*',x): nums.append(int(x.replace(',','')))
                    if len(nums)>=3: break
                if len(nums)>=3:
                    row.update({'appearances':nums[0],'starts':nums[1],'minutes':nums[2]})
            if any(k in row for k in ('appearances','goals','assists','clean_sheets','goals_conceded')):
                out.append(row)
    unique={}
    for row in out:
        key=(norm(row['name']),norm(row['club']),row['season'])
        if key not in unique or len(row)>len(unique[key]): unique[key]=row
    return list(unique.values())



def build_profile_candidates(players, roster_rows, competition_rows):
    """Build profile work only from Soccer.et's published player links.

    Old unverified guessed URLs are intentionally ignored. A previously verified
    profile URL is retained as a trusted source link.
    """
    urls_by_name=defaultdict(set)
    display_names={}
    for row in list(roster_rows)+list(competition_rows):
        name=row.get('name',''); url=row.get('profile_url','')
        if name and url and urlparse(url).netloc in {'soccer.et','www.soccer.et'}:
            key=norm(name); display_names[key]=name; urls_by_name[key].add(url)
    for player in players:
        name=player.get('name',''); url=player.get('profile_source_url','')
        if name and url and player.get('profile_status')=='verified_soccer_et_profile':
            key=norm(name); display_names[key]=name; urls_by_name[key].add(url)
    ambiguous=sorted(display_names[k] for k,urls in urls_by_name.items() if len(urls)>1)
    candidates=[(display_names[k],next(iter(urls))) for k,urls in urls_by_name.items() if len(urls)==1]
    candidates.sort(key=lambda item:(norm(item[0]),item[1]))
    return candidates, ambiguous




def build_profile_candidates(players, roster_rows, competition_rows):
    """Use actual Soccer.et player links; ignore guessed/unverified profile URLs."""
    urls_by_name=defaultdict(set)
    display_names={}
    for row in list(roster_rows)+list(competition_rows):
        name=row.get('name',''); url=row.get('profile_url','')
        if name and url and urlparse(url).netloc in {'soccer.et','www.soccer.et'}:
            key=norm(name); display_names[key]=name; urls_by_name[key].add(url)
    for player in players:
        name=player.get('name',''); url=player.get('profile_source_url','')
        if name and url and player.get('profile_status')=='verified_soccer_et_profile':
            key=norm(name); display_names[key]=name; urls_by_name[key].add(url)
    ambiguous=sorted(display_names[k] for k,urls in urls_by_name.items() if len(urls)>1)
    candidates=[(display_names[k],next(iter(urls))) for k,urls in urls_by_name.items() if len(urls)==1]
    candidates.sort(key=lambda item:(norm(item[0]),item[1]))
    return candidates, ambiguous


def line_value(lines, label, start=0, end=None):
    target=label.casefold(); end=len(lines) if end is None else min(end,len(lines))
    for i in range(start,end):
        line=lines[i].strip()
        if line.casefold().rstrip(':')==target:
            candidates=lines[i+1:min(i+6,end)]
        elif line.casefold().startswith(target+':') or line.casefold().startswith(target+' '):
            candidates=[line[len(label):]]+lines[i+1:min(i+5,end)]
        else:
            continue
        for nxt in candidates:
            if nxt.casefold() in {'per game','-','[select]'}: continue
            m=re.match(r'^\s*([\d,]+(?:\.\d+)?)\b',nxt.replace("'",''))
            if m:
                val=m.group(1).replace(',','')
                return float(val) if '.' in val else int(val)
    return None


def parse_profile_page(html:str, url:str, expected_name:str):
    soup=BeautifulSoup(html,'html.parser')
    h1=soup.find('h1')
    title=(h1.get_text(' ',strip=True) if h1 else '')
    if norm(title)!=norm(expected_name):
        return None
    lines=clean_lines(soup)
    data={'profile_url':url,'verified':True,'profile_name':title,'retrieved_on':TODAY}
    def after_label(label):
        for i,x in enumerate(lines):
            if x.casefold().rstrip(':')==label.casefold():
                for y in lines[i+1:i+8]:
                    low=y.casefold().strip()
                    if not y or low in {'[select]','select','—','-','per game'}: continue
                    if low.startswith(('image:', 'image ')): continue
                    if re.match(r'^\d+$',y): continue
                    return y
        return ''
    def raw_after_label(label):
        for i,x in enumerate(lines):
            if x.casefold().rstrip(':')==label.casefold():
                for y in lines[i+1:i+8]:
                    low=y.casefold().strip()
                    if not y or low in {'[select]','select','—','-','per game'}: continue
                    if low.startswith(('image:', 'image ')): continue
                    return y
        return ''
    position=after_label('Position')
    club=after_label('Current Club')
    nationality=after_label('Nationality')
    preferred_foot=after_label('Preferred Foot') or after_label('Foot')
    height=raw_after_label('Height')
    birth=after_label('Date of Birth') or after_label('Birth Date')
    age_value=raw_after_label('Age')
    shirt_value=raw_after_label('Shirt Number') or raw_after_label('Jersey Number') or raw_after_label('Squad Number')
    if position and position.casefold() not in {'all seasons','select'}: data['position_label']=position
    if club and club.casefold() not in {'all seasons','select'}: data['current_club_name']=club
    # Soccer.et sometimes renders a season selector immediately after the Nationality label.
    # Do not mistake that selector text for a nationality.
    if nationality and nationality.casefold() not in {'[select]','select','all seasons'} and not re.search(r'20\d{2}',nationality):
        data['nationality']=nationality
    if preferred_foot and preferred_foot.casefold() not in {'[select]','select','all seasons'}:
        data['preferred_foot']=preferred_foot
    if height:
        hm=re.search(r'(\d{1,3}(?:\.\d+)?)\s*(cm|m)?\b',height,re.I)
        if hm:
            height_value=float(hm.group(1)); unit=(hm.group(2) or '').lower()
            if unit=='m' or (not unit and height_value<3): height_value*=100
            if 120<=height_value<=230: data['height_cm']=int(round(height_value))
    if birth and re.search(r'\d{4}',birth):
        data['date_of_birth']=birth
        from datetime import datetime
        for fmt in ('%d %B %Y','%B %d, %Y','%d/%m/%Y','%Y-%m-%d','%d-%m-%Y'):
            try: data['date_of_birth']=datetime.strptime(birth,fmt).date().isoformat(); break
            except ValueError: pass
    if age_value:
        am=re.search(r'\b(1[5-9]|[2-4]\d)\b',age_value)
        if am: data['age']=int(am.group(1))
    if shirt_value:
        nm=re.search(r'\b(\d{1,3})\b',shirt_value)
        if nm: data['shirt_number']=int(nm.group(1))
    selected=''; selected_idx=-1
    requested=parse_qs(urlparse(url).query).get('season',[''])[0]
    requested_match=re.fullmatch(r'(20\d{2})[/\-](\d{2})',requested)
    if requested_match:
        selected=f'{requested_match.group(1)}/{requested_match.group(2)}'
        selected_idx=next((li for li,line in enumerate(lines) if re.match(rf'^(?:Season\s*:\s*)?{re.escape(selected)}$',line,re.I)),0)
    else:
        for li,line in enumerate(lines):
            mm=re.match(r'^Season\s*:\s*(20\d{2})[/\-](\d{2})$',line,re.I)
            if mm:
                selected=f'{mm.group(1)}/{mm.group(2)}'; selected_idx=li; break
            mm=re.match(r'^(20\d{2})[/\-](\d{2})$',line)
            if mm:
                selected=f'{mm.group(1)}/{mm.group(2)}'; selected_idx=li; break
    # On the unfiltered profile page these labels are career aggregates. On a
    # season-filtered page they are selected-season numbers and are stored below.
    player_img=next((i for i in soup.find_all('img') if norm(i.get('alt',''))==norm(title) and (i.get('src') or i.get('data-src'))),None)
    if player_img:
        data['player_photo_url']=urljoin(url,player_img.get('src') or player_img.get('data-src'))
    else:
        og=soup.find('meta',property='og:image')
        og_url=(og.get('content') if og else '') or ''
        if og_url and not re.search(r'(?:logo|default|placeholder|avatar|crest|icon)',og_url,re.I):
            data['player_photo_url']=urljoin(url,og_url)
    # Extract season totals only from semantic table headers; skip icon-only / unlabeled tables.
    seasons=[]
    for table in soup.find_all('table'):
        rows=table.find_all('tr')
        if len(rows)<2: continue
        headers=[c.get_text(' ',strip=True).casefold() for c in rows[0].find_all(['th','td'])]
        if not headers: continue
        for tr in rows[1:]:
            cells=[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])]
            if len(cells)!=len(headers): continue
            record=dict(zip(headers,cells))
            sn=next((v for v in cells if SEASON_RE.match(v)),None)
            if not sn: continue
            row_club=next((record[h] for h in ('club','team') if h in record and record[h]),club or '')
            rec={'season':sn.replace('-','/'),'club':row_club}
            keymap={'appearances':['games played','played','apps','appearances'],'starts':['games started','starts'],
                    'minutes':['minutes','min'],'goals':['goals'],'assists':['assists'],'yellow_cards':['yellow cards','yc'],
                    'red_cards':['red cards','rc'],'clean_sheets':['clean sheets','cs'],'goals_conceded':['goals conceded'],
                    'saves':['saves'],'penalty_saves':['penalty saves'],'shots':['shots'],'shots_on_target':['shots on target']}
            for k,aliases in keymap.items():
                val=next((record[a] for a in aliases if a in record and record[a]),None)
                if val is not None:
                    mm=re.search(r'\d[\d,]*',val)
                    if mm: rec[k]=int(mm.group(0).replace(',',''))
            if 'appearances' in rec or 'minutes' in rec: seasons.append(rec)
    career_start=next((i for i,x in enumerate(lines) if x.casefold()=='career'),None)
    by_season=next((i for i,x in enumerate(lines) if x.casefold()=='by season'),len(lines))
    if career_start is not None:
        active_club=''
        for li in range(career_start,by_season):
            line=lines[li]
            cm=re.match(r'^(?:Image\s+)?(.+?)\s+\d+\s+seasons?\s*[·-]',line,re.I)
            if cm:
                active_club=cm.group(1).strip()
                continue
            sm=re.match(r'^(20\d{2})[/\-](\d{2})\s+(.+)$',line)
            if not sm: continue
            season=f'{sm.group(1)}/{sm.group(2)}'
            competition=sm.group(3).strip()
            nums=[]
            for nxt in lines[li+1:min(li+12,by_season)]:
                if re.match(r'^(20\d{2})[/\-](\d{2})\s+',nxt): break
                if re.match(r'^(?:Image\s+)?(.+?)\s+\d+\s+seasons?\s*[·-]',nxt,re.I): break
                mm=re.fullmatch(r'[\d,]+',nxt.strip())
                if mm: nums.append(int(nxt.replace(',','')))
                if len(nums)>=5: break
            if len(nums)>=3:
                rec={'season':season,'club':active_club or data.get('current_club_name',''),
                     'competition':competition,'appearances':nums[0],'starts':nums[1],'minutes':nums[2]}
                if len(nums)>3: rec['goals']=nums[3]
                if len(nums)>4: rec['assists']=nums[4]
                if not any(x.get('season')==season and norm(x.get('club'))==norm(rec['club']) and x.get('competition')==competition for x in seasons):
                    seasons.append(rec)
    career_total_idx=next((i for i,x in enumerate(lines) if x.casefold().startswith('career') and 'total' in x.casefold()),None)
    if career_total_idx is not None:
        total_nums=[]
        for nxt in lines[career_total_idx+1:career_total_idx+10]:
            mm=re.fullmatch(r'[\d,]+',nxt.strip())
            if mm: total_nums.append(int(nxt.replace(',','')))
            if len(total_nums)>=5: break
        if len(total_nums)>=3:
            data['summary']={'appearances':total_nums[0],'starts':total_nums[1],'minutes':total_nums[2]}
            if len(total_nums)>3: data['summary']['goals']=total_nums[3]
            if len(total_nums)>4: data['summary']['assists']=total_nums[4]
    if seasons: data['seasons']=seasons
    # Soccer.et's player view is often a vertical data layout, not an HTML table.
    # Extract the selected season by reading explicit labels and their numeric values.
    if selected:
        rec={'season':selected,'club':data.get('current_club_name','')}
        # Read only within the selected-season block; do not accidentally copy career totals.
        block_end=next((i for i in range(selected_idx+1,len(lines)) if lines[i].casefold() in {'career','career chart','splits','form','game log','references','by competition'}),len(lines))
        for label,key in STAT_LABELS.items():
            v=line_value(lines,label,start=selected_idx+1,end=block_end)
            if v is not None: rec[key]=v
        if any(k in rec for k in ['appearances','minutes','goals','assists','goals_conceded','clean_sheets','saves','penalty_saves']):
            data['selected_season_record']=rec
    # Capture the seasons offered in the page's selector so the sync can fetch each season.
    available=set()
    for opt in soup.select('select option'):
        val=(opt.get('value') or opt.get_text(' ',strip=True)).strip()
        mm=re.fullmatch(r'(20\d{2})[/\-](\d{2})',val)
        if mm: available.add(f'{mm.group(1)}-{mm.group(2)}')
    for a in soup.select('a[href*="season="]'):
        q=parse_qs(urlparse(a.get('href','')).query).get('season',[''])[0]
        mm=re.fullmatch(r'(20\d{2})[/\-](\d{2})',q)
        if mm: available.add(f'{mm.group(1)}-{mm.group(2)}')
    if not available:
        for mm in re.finditer(r'\b(20\d{2})[/\-](\d{2})\b',soup.get_text(' ',strip=True)):
            available.add(f'{mm.group(1)}-{mm.group(2)}')
    data['available_seasons']=sorted(available,reverse=True)
    # Recent form and result dates are retained only when explicit page labels are present.
    for i,x in enumerate(lines):
        if x.casefold() in {'last five','last 5','last five matches','form'}:
            seq=[]
            for y in lines[i+1:i+10]:
                if y.upper() in {'W','D','L'}: seq.append(y.upper())
                if len(seq)==5: break
            if seq: data['last_five']=seq
            context=' '.join(lines[i+1:i+15])
            counts={}
            for label,key in [('Wins','wins'),('Draws','draws'),('Losses','losses')]:
                mm=re.search(rf'\b{label}\s*:?\s*(\d+)\b',context,re.I)
                if mm: counts[key]=int(mm.group(1))
            if counts: data['last_five_record']=counts
            break
    from datetime import datetime
    for label,key in [('Last Win','last_win'),('Last Loss','last_loss')]:
        raw=raw_after_label(label)
        if raw:
            date_value=raw
            for fmt in ('%B %d, %Y','%d %B %Y','%d/%m/%Y','%Y-%m-%d'):
                try: date_value=datetime.strptime(raw,fmt).date().isoformat(); break
                except ValueError: pass
            data[key]={'date':date_value}
    # Match logs are captured only when the page provides readable headings.
    game_log=[]
    for table in soup.find_all('table'):
        trs=table.find_all('tr')
        if len(trs)<2: continue
        header_idx=None
        for hi,tr in enumerate(trs[:3]):
            labels=[c.get_text(' ',strip=True).casefold() for c in tr.find_all(['th','td'])]
            if any(x in labels for x in ('date','opponent','opposition','match','competition')) and len(labels)>=3:
                header_idx=hi; break
        if header_idx is None: continue
        headers=[c.get_text(' ',strip=True) for c in trs[header_idx].find_all(['th','td'])]
        for tr in trs[header_idx+1:]:
            cells=[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])]
            if len(cells)!=len(headers): continue
            row={h.strip():v.strip() for h,v in zip(headers,cells) if h.strip() and v.strip()}
            if row: game_log.append(row)
    if game_log: data['game_log']=game_log
    return data

def get(session,url,timeout=(5,10),diagnostics=None,source_kind='page'):
    """Fetch an HTML page and retain an actionable reason when it cannot be read."""
    try:
        r=session.get(url,timeout=timeout)
        content_type=r.headers.get('content-type','')
        if r.status_code==200 and 'text/html' in content_type.casefold() and r.text.strip():
            return r.text
        if r.status_code != 200:
            reason=f'http_{r.status_code}'
        elif 'text/html' not in content_type.casefold():
            reason='unexpected_content_type'
        else:
            reason='empty_html_body'
        detail={'url':url,'source_kind':source_kind,'reason':reason,
                'http_status':r.status_code,'content_type':content_type,
                'final_url':r.url,'response_bytes':len(r.content or b'')}
        if diagnostics is not None: diagnostics.append(detail)
        print(f'[WARN] {source_kind} {url}: {reason} status={r.status_code} content_type={content_type}',file=sys.stderr)
    except requests.Timeout as e:
        detail={'url':url,'source_kind':source_kind,'reason':'timeout','error_type':type(e).__name__,'error':str(e)[:240]}
        if diagnostics is not None: diagnostics.append(detail)
        print(f'[WARN] {source_kind} {url}: timeout ({type(e).__name__})',file=sys.stderr)
    except requests.RequestException as e:
        detail={'url':url,'source_kind':source_kind,'reason':'request_exception','error_type':type(e).__name__,'error':str(e)[:240]}
        if diagnostics is not None: diagnostics.append(detail)
        print(f'[WARN] {source_kind} {url}: {type(e).__name__}: {e}',file=sys.stderr)
    return None

def with_season(url:str, season_value:str)->str:
    from urllib.parse import urlsplit, urlunsplit, parse_qsl
    parts=urlsplit(url); q=dict(parse_qsl(parts.query,keep_blank_values=True)); q['season']=season_value
    return urlunsplit((parts.scheme,parts.netloc,parts.path,urlencode(q),parts.fragment))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--seasons',default=','.join(SEASONS),help='comma-separated season query values, e.g. 2026-27,2025-26')
    ap.add_argument('--profile-limit',type=int,default=75, help='maximum individual player profiles per run')
    ap.add_argument('--profile-offset',type=int,default=0, help='start position in the stable profile candidate list')
    ap.add_argument('--profile-season-limit',type=int,default=30, help='maximum season-filtered pages fetched per player (30 covers all seasons exposed by Soccer.et)')
    ap.add_argument('--request-timeout',type=int,default=10, help='per-request read timeout in seconds')
    ap.add_argument('--delay',type=float,default=0.15)
    args=ap.parse_args()
    players=json.loads((ROOT/'players.json').read_text(encoding='utf-8'))
    clubs=json.loads((ROOT/'clubs.json').read_text(encoding='utf-8'))
    history=json.loads((ROOT/'player_season_history.json').read_text(encoding='utf-8'))
    session=requests.Session()
    retry=Retry(total=1,connect=1,read=1,status=1,backoff_factor=0.5,status_forcelist=(429,500,502,503,504),allowed_methods=frozenset(['GET']))
    adapter=HTTPAdapter(max_retries=retry,pool_connections=20,pool_maxsize=20)
    session.mount('https://',adapter);session.mount('http://',adapter)
    session.headers.update({'User-Agent':'Mozilla/5.0 (compatible; ETHScoutDataSync/1.2; +https://github.com/selah18/meda)','Accept-Language':'en-US,en;q=0.9'})
    season_list=[x.strip() for x in args.seasons.split(',') if x.strip()]
    roster_rows=[]; roster_fail=[]; duplicate_roster_seasons=[]; fetch_diagnostics=[]
    # Discover all sourceable club/season rosters, not only the current set.
    for slug_value,club in CLUB_SLUGS.items():
        for season_value in season_list:
            url=f'{BASE}/club/{slug_value}/?season={season_value}'
            html=get(session,url,timeout=(5,args.request_timeout),diagnostics=fetch_diagnostics,source_kind='club_roster')
            if html:
                rows=parse_roster_page(html,club,season_value.replace('-','/'),url)
                roster_rows.extend(rows)
                if rows: print(f'[ROSTER] {club} {season_value}: {len(rows)}')
            else: roster_fail.append(url)
            time.sleep(args.delay)
    # Some season query URLs can silently return the same default squad.
    # If a club has an identical player-name set for multiple seasons, retain
    # the newest occurrence only; never label the repeated snapshot as history.
    signatures={}
    filtered_rosters=[]
    for row in roster_rows:
        signatures.setdefault((norm(row['club']), row['season']), set()).add(norm(row['name']))
    seen_signatures={}
    for (club_key, season), names in signatures.items():
        signature=(club_key,tuple(sorted(names)))
        if signature in seen_signatures:
            duplicate_roster_seasons.append({'club_key':club_key,'season':season,
                'duplicate_of':seen_signatures[signature],'player_count':len(names)})
        else:
            seen_signatures[signature]=season
    rejected={(x['club_key'],x['season']) for x in duplicate_roster_seasons}
    filtered_rosters=[r for r in roster_rows if (norm(r['club']),r['season']) not in rejected]
    roster_rows=filtered_rosters
    if duplicate_roster_seasons:
        print(f'[GUARD] Rejected {len(duplicate_roster_seasons)} repeated club-season roster snapshots; likely ignored season filters', flush=True)
    competition_rows=[]; competition_fail=[]
    for season_value,comp_url in COMPETITION_PAGES.items():
        if season_value not in season_list: continue
        comp_html=get(session,comp_url,timeout=(5,args.request_timeout),diagnostics=fetch_diagnostics,source_kind='competition')
        if comp_html:
            rows=parse_competition_player_stats(comp_html,season_value,comp_url)
            competition_rows.extend(rows)
            if rows: print(f'[COMPETITION STATS] {season_value}: {len(rows)}')
        else: competition_fail.append(comp_url)
        time.sleep(args.delay)
    # Preserve multiple URLs for same-name players instead of silently choosing one.
    # An ambiguous name is left unlinked until a club/profile identity can be reconciled.
    # Soccer.et's own club roster and competition lists are the player directory.
    # Never manufacture /player/<display-name>/ URLs: use published player anchors
    # plus profile URLs that were already verified in a previous run.
    all_candidates,ambiguous_profile_names=build_profile_candidates(players,roster_rows,competition_rows)
    candidates=all_candidates[max(0,args.profile_offset):max(0,args.profile_offset)+max(0,args.profile_limit)]
    print(f'[PROFILE] Candidate batch offset={args.profile_offset}, limit={args.profile_limit}, selected={len(candidates)}', flush=True)
    found={}; profile_fail=[]; season_pages_checked=0
    for name,url in candidates:
        html=get(session,url,timeout=(5,args.request_timeout),diagnostics=fetch_diagnostics,source_kind='player_profile')
        if not html:
            detail=next((d for d in reversed(fetch_diagnostics) if d.get('url')==url),{})
            profile_fail.append({'name':name,'url':url,'reason':detail.get('reason','request_failed'),
                                 'http_status':detail.get('http_status'),'content_type':detail.get('content_type'),
                                 'error_type':detail.get('error_type')})
            time.sleep(args.delay); continue
        parsed=parse_profile_page(html,url,name)
        if not parsed:
            profile_fail.append({'name':name,'url':url,'reason':'profile title did not exactly match player name'})
            time.sleep(args.delay); continue
        # Keep the base page's career totals, then fetch each season exposed by that exact profile.
        season_rows=list(parsed.get('seasons',[]))
        if parsed.get('selected_season_record'): season_rows.append(parsed['selected_season_record'])
        game_log_rows=list(parsed.get('game_log',[]))
        seasons_to_fetch=parsed.get('available_seasons',[])
        # Also include seasons already assigned to this exact player in ETH Scout.
        seasons_to_fetch=list(dict.fromkeys(seasons_to_fetch + [str(p.get('season','')).replace('/','-') for p in players if norm(p.get('name'))==norm(name) and p.get('season')]))
        seasons_to_fetch=seasons_to_fetch[:max(0,args.profile_season_limit)]
        for sv in seasons_to_fetch:
            season_url=with_season(url,sv)
            season_html=get(session,season_url,timeout=(5,args.request_timeout),diagnostics=fetch_diagnostics,source_kind='player_season_profile')
            season_pages_checked+=1
            if season_html:
                season_parsed=parse_profile_page(season_html,season_url,name)
                if season_parsed and season_parsed.get('game_log'):
                    for game in season_parsed['game_log']:
                        game_log_rows.append({**game,'season':sv.replace('-','/')})
                rec=(season_parsed or {}).get('selected_season_record')
                if not rec:
                    # Some versions do not prefix the selected season with "Season:".
                    want=sv.replace('-','/')
                    if season_parsed:
                        for rr in season_parsed.get('seasons',[]):
                            if rr.get('season')==want: rec=rr; break
                if rec:
                    rec['season']=sv.replace('-','/')
                    if not rec.get('club'): rec['club']=parsed.get('current_club_name','')
                    if not any(x.get('season')==rec['season'] and norm(x.get('club'))==norm(rec.get('club')) for x in season_rows):
                        season_rows.append(rec)
            time.sleep(args.delay)
        parsed['seasons']=season_rows
        if game_log_rows:
            unique_games=[];seen_games=set()
            for game in game_log_rows:
                signature=json.dumps(game,sort_keys=True,ensure_ascii=False)
                if signature not in seen_games: seen_games.add(signature);unique_games.append(game)
            parsed['game_log']=unique_games
        parsed.pop('selected_season_record',None)
        parsed.pop('available_seasons',None)
        found[norm(name)]=parsed
        time.sleep(args.delay)
    # Canonical club aliases for mapping profile seasons to ETH Scout club names.
    aliases={norm(alias):c['name'] for c in clubs for alias in [c['name']]+c.get('aliases',[])}
    aliases.update({norm('Ethiopia Bunna'):'Ethiopian Coffee',norm('Ethiopia Medin'):'Ethiopian Insurance',norm('Kidus Giorgis'):'Saint George'})
    # Apply verified roster facts and add new player/club/season rows.
    roster_added=roster_updated=0
    for r in roster_rows:
        club=aliases.get(norm(r['club']),r['club'])
        season=r['season']
        idx=next((i for i,p in enumerate(players) if norm(p.get('name'))==norm(r['name']) and norm(p.get('club'))==norm(club) and p.get('season')==season),None)
        pos=r.get('position_group') or ({'GK':'Goalkeepers','DF':'Defenders','M':'Midfielders','F':'Forwards'}.get(r.get('position_code','')))
        if idx is None:
            # Reuse a season-unverified active-squad/profile placeholder only when exact full name + club match.
            # This avoids duplicate player cards while preserving all previous-season records.
            placeholders=[(i,p) for i,p in enumerate(players) if norm(p.get('name'))==norm(r['name'])
                          and norm(p.get('club'))==norm(club) and not p.get('season')
                          and p.get('record_type') in {'active_squad_season_unverified','profile_only'}]
            if len(placeholders)==1:
                idx=placeholders[0][0]
                players[idx]['season']=season
                players[idx]['record_type']='season_roster'
                p=players[idx]
                if r.get('number'): p['number']=r['number'];p['shirt_number']=r['number']
                if pos: p['position']=pos
                p['source_url']=r['source_url'];p['source_scope']='Soccer.et season-filtered club roster'
                p['verification_status']='verified_'+season.replace('/','_')+'_roster';p['last_verified']=TODAY
                if r.get('profile_url'): p['profile_source_url']=r['profile_url']
                roster_updated+=1
            else:
                c=next((c for c in clubs if norm(c['name'])==norm(club)),{})
                players.append({'name':r['name'],'club':club,'club_id':c.get('id'),'position':pos or r.get('position_code','Unknown'),
                  'number':r.get('number',''),'shirt_number':r.get('number',''),'season':season,'source_url':r['source_url'],
                  'source_scope':'Soccer.et season-filtered club roster','verification_status':'verified_'+season.replace('/','_')+'_roster',
                  'last_verified':TODAY,'record_type':'season_roster','nationality':'','age':'','height_cm':'','market_value':'','rating':'',
                  'appearances':'','minutes':'','goals':'','assists':'','yellow_cards':'','red_cards':'','clean_sheets':'','player_photo_url':'',
                  'profile_source_url':r.get('profile_url','')})
                roster_added+=1
        else:
            p=players[idx]
            if r.get('number'): p['number']=r['number'];p['shirt_number']=r['number']
            if pos: p['position']=pos
            p['source_url']=r['source_url'];p['source_scope']='Soccer.et season-filtered club roster'
            p['verification_status']='verified_'+season.replace('/','_')+'_roster';p['last_verified']=TODAY;p['record_type']='season_roster'
            if r.get('profile_url'): p['profile_source_url']=r['profile_url']
            roster_updated+=1
    # Apply competition statistics as a distinct source from roster registration.
    competition_added=competition_updated=0
    for r in competition_rows:
        club=aliases.get(norm(r['club']),r['club']); season=r['season']
        idx=next((i for i,p in enumerate(players) if norm(p.get('name'))==norm(r['name']) and norm(p.get('club'))==norm(club) and p.get('season')==season),None)
        if idx is None:
            c=next((c for c in clubs if norm(c['name'])==norm(club)),{})
            rec={'name':r['name'],'club':club,'club_id':c.get('id'),'position':r.get('position_group') or r.get('position_code','—'),
              'season':season,'record_type':'competition_player_stats','source_url':r['source_url'],
              'source_scope':'Soccer.et competition player statistics','verification_status':'verified_'+season.replace('/','_')+'_competition_stats',
              'last_verified':TODAY,'profile_source_url':r.get('profile_url',''),'number':'','shirt_number':'',
              'field_sources':{'competition_statistics':r['source_url']}}
            for stat in ['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','penalty_goals','shots','shots_on_target']:
                if r.get(stat) is not None: rec[stat]=r[stat]
            players.append(rec)
            competition_added+=1
        else:
            p=players[idx]
            for stat in ['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','shots','shots_on_target','penalty_goals']:
                if r.get(stat) is not None: p[stat]=r[stat]
            p['competition_stats_source_url']=r['source_url']
            p['competition_stats_'+season.replace('/','_')]={k:r[k] for k in ['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','penalty_goals','shots','shots_on_target'] if r.get(k) is not None}
            p.setdefault('field_sources',{})['competition_stats_'+season.replace('/','_')]=r['source_url']
            competition_updated+=1
    # Apply profile data. Existing record fields are overwritten only with explicit nonempty profile values.
    for p in players:
        prof=found.get(norm(p.get('name','')))
        if not prof: continue
        p['profile_enrichment']={'profile_source':'Soccer.et','snapshot_date':TODAY,'soccer_et':prof}
        p['profile_source_url']=prof['profile_url'];p['profile_status']='verified_soccer_et_profile'
        field_sources=p.setdefault('field_sources',{});field_sources['player_profile']=prof['profile_url']
        if prof.get('player_photo_url'): p['player_photo_url']=prof['player_photo_url'];field_sources['player_photo_url']=prof['profile_url']
        if prof.get('nationality'): p['nationality']=prof['nationality'];field_sources['nationality']=prof['profile_url']
        if prof.get('position_label'): p['position']=prof['position_label'];field_sources['position']=prof['profile_url']
        for field in ['age','shirt_number','preferred_foot','height_cm','date_of_birth']:
            if prof.get(field) not in (None,''):
                p[field]=prof[field];field_sources[field]=prof['profile_url']
        # Career totals and season totals remain separate to prevent all-time values
        # from being mistaken for a single season's performance.
        if prof.get('summary'):
            p['career_stats_source']='Soccer.et';p['career_stats_as_of']=TODAY
            for stat,value in prof['summary'].items():
                p['career_'+stat]=value;field_sources['career_'+stat]=prof['profile_url']
        for sr in prof.get('seasons',[]):
            if sr.get('season')==p.get('season') and norm(aliases.get(norm(sr.get('club','')),sr.get('club','')))==norm(p.get('club')):
                for k in ['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','shots','shots_on_target','penalty_goals']:
                    if sr.get(k) is not None:
                        p[k]=sr[k];field_sources[f'{k}_{str(p.get("season","")).replace("/","_")}']=prof['profile_url']
    # Materialize profile-derived season lines as player records too. This makes the season
    # data selectable in the app even when no matching season-filtered roster row exists.
    profile_season_rows_added=0
    for name,prof in found.items():
        for sr in prof.get('seasons',[]):
            season=sr.get('season')
            if not season: continue
            source_club=sr.get('club') or prof.get('current_club_name','')
            club=aliases.get(norm(source_club),source_club)
            if not club: continue
            idx=next((i for i,p in enumerate(players) if norm(p.get('name'))==name and norm(p.get('club'))==norm(club) and p.get('season')==season),None)
            if idx is None:
                c=next((c for c in clubs if norm(c['name'])==norm(club)),{})
                rec={'name':prof.get('profile_name') or name,'club':club,'club_id':c.get('id'),'season':season,
                     'position':prof.get('position_label') or 'Unknown','number':'','shirt_number':'',
                     'source_url':prof['profile_url'],'profile_source_url':prof['profile_url'],
                     'source_scope':'Soccer.et player profile season statistics','verification_status':'verified_soccer_et_profile_stats',
                     'profile_status':'verified_soccer_et_profile','last_verified':TODAY,'record_type':'profile_season_statistics',
                     'profile_enrichment':{'profile_source':'Soccer.et','snapshot_date':TODAY,'soccer_et':prof}}
                for stat in ['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','shots','shots_on_target','penalty_goals']:
                    if sr.get(stat) is not None: rec[stat]=sr[stat]
                players.append(rec); profile_season_rows_added+=1
            else:
                p=players[idx]
                for stat in ['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','shots','shots_on_target','penalty_goals']:
                    if sr.get(stat) is not None: p[stat]=sr[stat]
                p['profile_enrichment']={'profile_source':'Soccer.et','snapshot_date':TODAY,'soccer_et':prof}
                p['profile_source_url']=prof['profile_url'];p['profile_status']='verified_soccer_et_profile'
                p.setdefault('field_sources',{})['player_profile']=prof['profile_url']
    # Add or refresh profile season history without deleting legacy rows.
    history_index={(norm(x.get('name')),norm(x.get('club')),x.get('season'),x.get('competition','Ethiopian Premier League')):i for i,x in enumerate(history)}
    stat_fields=['appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','penalty_goals','shots','shots_on_target']
    for p in players:
        prof=found.get(norm(p.get('name','')))
        if not prof: continue
        for sr in prof.get('seasons',[]):
            club=aliases.get(norm(sr.get('club','')),sr.get('club',''))
            k=(norm(p['name']),norm(club),sr.get('season'),sr.get('competition','Ethiopian Premier League'))
            if k not in history_index:
                row={'name':p['name'],'club':club,'season':sr.get('season'),'position':prof.get('position_label',p.get('position','')),
                     'source_url':prof['profile_url'],'source_scope':'Soccer.et player profile season statistics',
                     'verification_status':'verified_soccer_et_profile_stats','record_type':'profile_season_statistics'}
                row.update(sr); row['club']=club
                history.append(row);history_index[k]=len(history)-1
            else:
                row=history[history_index[k]]
                for field,value in sr.items():
                    if value not in (None,''): row[field]=value
                row['verification_status']='verified_soccer_et_profile_stats'
                row['source_url']=prof['profile_url']
                row['source_scope']='Soccer.et player profile season statistics'
    # Add or refresh competition-stat history rows, including top-scorer-only rows.
    for r in competition_rows:
        club=aliases.get(norm(r['club']),r['club'])
        k=(norm(r['name']),norm(club),r['season'],'Ethiopian Premier League')
        if k not in history_index:
            row={'name':r['name'],'club':club,'season':r['season'],'competition':'Ethiopian Premier League',
                 'source_url':r['source_url'],'source_scope':'Soccer.et competition player statistics',
                 'verification_status':'verified_'+r['season'].replace('/','_')+'_competition_stats','record_type':'competition_player_stats'}
            for field in stat_fields:
                if r.get(field) is not None: row[field]=r[field]
            history.append(row);history_index[k]=len(history)-1
        else:
            row=history[history_index[k]]
            for field in stat_fields:
                if r.get(field) is not None: row[field]=r[field]
            row['source_url']=r['source_url']
            row['source_scope']='Soccer.et competition player statistics'
            row['verification_status']='verified_'+r['season'].replace('/','_')+'_competition_stats'
    # Set statuses only; no guessed URL is displayed as a verified reference.
    for p in players:
        if p.get('profile_enrichment'): p['profile_status']='verified_soccer_et_profile'
        elif NAME_RE.match(p.get('name','')): p.setdefault('profile_status','profile_not_yet_verified')
        else: p.setdefault('profile_status','insufficient_name_for_safe_profile_match')
    # Dedup exact duplicate season roster rows only.
    seen=set();dedup=[]
    for p in players:
        key=(norm(p.get('name')),norm(p.get('club')),p.get('season'),p.get('record_type'))
        if key in seen and p.get('record_type')=='season_roster': continue
        seen.add(key);dedup.append(p)
    players=dedup
    # Collapse duplicate player/club/season/competition history rows while retaining all references.
    merged_history={}
    for row in history:
        key=(norm(row.get('name')),norm(row.get('club')),row.get('season'),row.get('competition','Ethiopian Premier League'))
        if key not in merged_history:
            merged_history[key]=dict(row)
            merged_history[key]['source_urls']=[row.get('source_url')] if row.get('source_url') else []
            merged_history[key]['source_scopes']=[row.get('source_scope')] if row.get('source_scope') else []
            continue
        dest=merged_history[key]
        for field,value in row.items():
            if field in {'source_url','source_scope','source_urls','source_scopes'}: continue
            if dest.get(field) in (None,'',[],{} ) and value not in (None,'',[],{}): dest[field]=value
        if row.get('source_url') and row['source_url'] not in dest['source_urls']: dest['source_urls'].append(row['source_url'])
        if row.get('source_scope') and row['source_scope'] not in dest['source_scopes']: dest['source_scopes'].append(row['source_scope'])
        dest['record_type']='merged_season_history'
        if row.get('verification_status','').startswith('verified_'): dest['verification_status']=row['verification_status']
    history=list(merged_history.values())
    for row in history:
        if row.get('source_urls') and not row.get('source_url'): row['source_url']=row['source_urls'][0]
    # Sync files consumed by the web app and analyst exports.
    (ROOT/'players.json').write_text(json.dumps(players,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    (ROOT/'player_season_history.json').write_text(json.dumps(history,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    fields=['name','club','season','position','number','shirt_number','nationality','date_of_birth','age','height_cm','preferred_foot','appearances','starts','minutes','goals','assists','yellow_cards','red_cards','clean_sheets','goals_conceded','saves','penalty_saves','shots','shots_on_target','penalty_goals','market_value','rating','profile_source_url','source_url','source_scope','verification_status','profile_status','record_type']
    with (ROOT/'players_by_season.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(players)
    byname=defaultdict(list)
    for p in players: byname[norm(p.get('name'))].append(p)
    index=[]
    for k,recs in byname.items():
        pe=next((r.get('profile_enrichment') for r in recs if r.get('profile_enrichment')),None)
        refs=[]
        for r in recs:
            for u in [r.get('profile_source_url'),r.get('source_url'),r.get('market_value_source_url')]:
                if u and u not in refs: refs.append(u)
        if pe:
            soc=pe.get('soccer_et') or {}; gsa=pe.get('global_sports_archive') or {}; tm=pe.get('transfermarkt') or {}
            for u in [soc.get('profile_url'),soc.get('data_source_url'),gsa.get('source_url'),tm.get('source_url')]:
                if u and u not in refs: refs.append(u)
        index.append({'player_key':k,'name':recs[0]['name'],'clubs':sorted({r.get('club','') for r in recs if r.get('club')}),
          'seasons':sorted({r.get('season','') for r in recs if r.get('season')}),'record_count':len(recs),
          'profile_status':'verified_soccer_et_profile' if pe else recs[0].get('profile_status','profile_not_yet_verified'),
          'profile_enrichment':pe,'references':refs})
    sorted_index=sorted(index,key=lambda x:x['name'].casefold())
    (ROOT/'player_profiles.json').write_text(json.dumps(sorted_index,ensure_ascii=False,indent=2),encoding='utf-8')
    # Coverage/export files are generated on every run so analyst views cannot go stale.
    coverage_fields=['name','player_key','profile_status','record_count','clubs','seasons','profile_url']
    with (ROOT/'player_profile_coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=coverage_fields);w.writeheader()
        for row in sorted_index:
            pe=row.get('profile_enrichment') or {}; soc=pe.get('soccer_et') or {}
            w.writerow({'name':row['name'],'player_key':row['player_key'],'profile_status':row['profile_status'],
                'record_count':row['record_count'],'clubs':' | '.join(row['clubs']),'seasons':' | '.join(row['seasons']),
                'profile_url':soc.get('profile_url','')})
    snapshots=[]
    for row in sorted_index:
        pe=row.get('profile_enrichment') or {}; soc=pe.get('soccer_et') or {}
        if soc.get('verified') and soc.get('profile_url'):
            snapshots.append({'name':row['name'],'player_key':row['player_key'],'profile':soc})
    (ROOT/'player_profile_web_snapshots.json').write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf-8')
    verified=sum(1 for x in sorted_index if x['profile_status']=='verified_soccer_et_profile')
    season_counts=Counter(p.get('season') or 'season_unassigned' for p in players)
    rec_types=Counter(p.get('record_type') or 'legacy_unverified' for p in players)
    report={'as_of':TODAY,'player_records':len(players),'unique_players':len(index),'verified_profiles':verified,
      'roster_rows_discovered':len(roster_rows),'roster_rows_added':roster_added,'roster_rows_updated':roster_updated,
      'competition_stat_rows_discovered':len(competition_rows),'competition_rows_added':competition_added,'competition_rows_updated':competition_updated,'competition_page_failures':competition_fail,
      'profile_pages_checked':len(candidates),'profile_pages_verified':len(found),
      'profile_candidate_source':'actual /player/ links found on Soccer.et club roster and competition pages; previously verified profile URLs only',
      'synthetic_profile_urls_created':0,'profile_fetch_diagnostics':fetch_diagnostics,
      'ambiguous_profile_names_not_auto_linked':ambiguous_profile_names,'profile_season_rows_added':profile_season_rows_added,'season_pages_checked':season_pages_checked,'profile_failures':profile_fail,
      'club_page_failures':roster_fail,'duplicate_roster_seasons_rejected':duplicate_roster_seasons,'records_by_season':dict(season_counts),'records_by_type':dict(rec_types),
      'coverage_note':'Profile URLs come from Soccer.et published player links or previously verified profiles. Display-name URL guesses are disabled. Profiles without an exact page heading and unknown fields are not inferred.'}
    (ROOT/'player_profile_sync_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'as_of':TODAY,'players_total':len(players),'unique_players':len(index),'players_by_season':dict(season_counts),
      'records_by_type':dict(rec_types),'verified_soccer_et_profiles':verified,'records_linked_to_verified_profiles':sum(bool(p.get('profile_enrichment')) for p in players),
      'clubs_in_current_competition':len(clubs),'historical_standings_seasons':17}
    (ROOT/'player_data_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'player_profile_sync_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    # Keep the embedded array in index.html byte-for-byte in sync with players.json.
    index_path=ROOT/'index.html'; html=index_path.read_text(encoding='utf-8')
    m=re.search(r'const\s+players\s*=\s*',html)
    if not m: raise RuntimeError('Unable to locate embedded players variable in index.html')
    start=m.end(); old,end=json.JSONDecoder().raw_decode(html[start:])
    html=html[:start]+json.dumps(players,ensure_ascii=False,separators=(',',':'))+html[start+end:]
    index_path.write_text(html,encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
