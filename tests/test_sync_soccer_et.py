import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.sync_soccer_et import parse_profile_page,parse_roster_page,build_profile_candidates,get
html='''<html><head><meta property="og:image" content="https://soccer.et/photo.png"></head><body><h1>Sample Player</h1><div>Position</div><div>Goalkeeper</div><div>Current Club</div><div>Kidus Giorgis</div><div>Nationality</div><div>All Seasons 2026 2025/26 2024/25</div><div>Games Played</div><div>10</div><div>-</div><div>Per Game</div><div>Games Started</div><div>8</div><div>0.8</div><div>Per Game</div><div>Minutes</div><div>700</div><div>70</div><div>Per Game</div></body></html>'''
p=parse_profile_page(html,'https://soccer.et/player/sample-player/','Sample Player')
assert p['position_label']=='Goalkeeper'
assert p['current_club_name']=='Kidus Giorgis'
assert 'nationality' not in p, p
assert 'summary' not in p  # avoid mistaking season-only stats for career totals
assert p['available_seasons']==['2025-26','2024-25']
assert 'selected_season_record' not in p
html2='''<html><body><h1>Sample Player</h1><div>Position</div><div>Goalkeeper</div><div>Current Club</div><div>Kidus Giorgis</div><div>Season: 2025/26</div><div>Games Played</div><div>3</div><div>-</div><div>Per Game</div><div>Games Started</div><div>3</div><div>1.0</div><div>Minutes</div><div>270</div><div>90</div></body></html>'''
p2=parse_profile_page(html2,'https://soccer.et/player/sample-player/?season=2025-26','Sample Player')
assert p2['selected_season_record']['season']=='2025/26'
assert p2['selected_season_record']['appearances']==3
assert p2['selected_season_record']['starts']==3
assert p2['selected_season_record']['minutes']==270
roster='''<html><body><h2>Roster</h2><div>Goalkeepers 1</div><div>1 AB 1</div><a href="/player/sample-player/">Sample Player</a><div>GK</div><h2>Defenders</h2><div>2 XY 2</div><a href="/player/sample-player-two/">Another Player</a><div>DF</div></body></html>'''
rows=parse_roster_page(roster,'Test Club','2026/27','https://soccer.et/club/test/?season=2026-27')
assert len(rows)>=1,rows
print('parser synthetic tests passed',p,p2,rows)

from scripts.sync_soccer_et import parse_competition_player_stats
competition='''<html><body><table><tr><th>Player</th><th>Club</th><th>Position</th><th>Played</th><th>Started</th><th>Minutes</th></tr><tr><td><a href="/player/sample-player/">Sample Player</a></td><td><a href="/club/kidus-giorgis/">Kidus Giorgis</a></td><td>GK</td><td>3</td><td>3</td><td>270</td></tr></table></body></html>'''
cstats=parse_competition_player_stats(competition,'2025-26','https://soccer.et/competition/ethiopian-premier-league-2025-26/')
assert cstats and cstats[0]['name']=='Sample Player'
assert cstats[0]['appearances']==3 and cstats[0]['starts']==3 and cstats[0]['minutes']==270
print('competition parser test passed')

# Profile parser skips image placeholder text between the club label and club name.
club_photo_html='''<html><body><h1>Photo Player</h1><div>Position</div><div>Goalkeeper</div><div>Current Club</div><div>Image: club logo</div><a href="/club/kidus-giorgis/">Kidus Giorgis</a><div>Nationality</div><div>Ethiopia</div><div>Preferred Foot</div><div>Right</div><div>Height</div><div>182 cm</div></body></html>'''
p3=parse_profile_page(club_photo_html,'https://soccer.et/player/photo-player/','Photo Player')
assert p3['current_club_name']=='Kidus Giorgis', p3
assert p3['nationality']=='Ethiopia'
assert p3['preferred_foot']=='Right'
assert p3['height_cm']==182
print('club image / personal info parser test passed')

personal_html='''<html><body><h1>Personal Data Player</h1>
<div>Position</div><div>Goalkeeper</div><div>Current Club</div><div>Kidus Giorgis</div>
<div>Nationality</div><div>Ethiopia</div><div>Age</div><div>27</div>
<div>Date of Birth</div><div>14 March 1999</div><div>Height</div><div>1.86 m</div>
<div>Preferred Foot</div><div>Right</div><div>Shirt Number</div><div>22</div>
<div>Last Five</div><div>W</div><div>L</div><div>D</div><div>W</div><div>L</div><div>Wins 2 Draws 1 Losses 2</div>
<div>Last Win</div><div>June 1, 2024</div><div>Last Loss</div><div>April 4, 2026</div>
</body></html>'''
p4=parse_profile_page(personal_html,'https://soccer.et/player/personal-data-player/','Personal Data Player')
assert p4['age']==27, p4
assert p4['date_of_birth']=='1999-03-14', p4
assert p4['height_cm']==186, p4
assert p4['preferred_foot']=='Right', p4
assert p4['shirt_number']==22, p4
assert p4['last_five']==['W','L','D','W','L'], p4
assert p4['last_five_record']=={'wins':2,'draws':1,'losses':2}, p4
assert p4['last_win']['date']=='2024-06-01' and p4['last_loss']['date']=='2026-04-04', p4
print('additional player personal/form fields test passed')


# Career chart text extraction: keep club + season + numeric career rows.
career_html = """<html><body><h1>Test Striker</h1>
<div>Position</div><div>Forward</div><div>Current Club</div><div>Sidama Bunna</div>
<h3>Career</h3><div>Club / Season</div>
<div>Image Sidama Bunna 2 seasons · 2024–2026</div>
<div>2026/27 CBE Ethiopian Premier League</div><div>1</div><div>1</div><div>90</div><div>0</div><div>0</div><div>—</div>
<div>2025/26 CBE Ethiopian Premier League</div><div>8</div><div>8</div><div>720</div><div>7</div><div>0</div><div>—</div>
<div>By season 2 seasons</div></body></html>"""
pc=parse_profile_page(career_html,'https://soccer.et/player/test-striker/','Test Striker')
assert len(pc['seasons']) == 2, pc
assert pc['seasons'][0]['club'] == 'Sidama Bunna'
assert pc['seasons'][1]['appearances'] == 8 and pc['seasons'][1]['goals'] == 7
print('career chart season extraction test passed')


# Competition top-scorer tables without position columns still provide valid stats.
scorer_html = """<html><body><table>
<tr><th>Rank</th><th>Player</th><th>Club</th><th>Played</th><th>Goals</th></tr>
<tr><td>1</td><td><a href="/player/sample-scorer/">Sample Scorer</a></td><td><a href="/club/kidus-giorgis/">Kidus Giorgis</a></td><td>12</td><td>8</td></tr>
</table></body></html>"""
scorers=parse_competition_player_stats(scorer_html,'2024-25','https://soccer.et/competition/epl24-25/')
assert scorers and scorers[0]['appearances']==12 and scorers[0]['goals']==8, scorers
print('top-scorer table extraction test passed')


# Compact selected-season stat lines are parsed from the requested season URL.
compact_html = """<html><body><h1>Compact Stats Player</h1>
<div>Position</div><div>Forward</div><div>Current Club</div><div>Sidama Bunna</div>
<div>Season Record</div><div>2026/27 2025/26 2024/25 More</div>
<div>Games Played</div><div>18 5 W 10 D 3 L</div>
<div>Starts</div><div>12 Sub In 6</div>
<div>Goals</div><div>4 0.30 / 90 min</div>
<div>Assists</div><div>2 0.10 / 90 min</div>
<div>Minutes</div><div>1,195 66 / game</div></body></html>"""
compact=parse_profile_page(compact_html,'https://soccer.et/player/compact-stats-player/?season=2024-25','Compact Stats Player')
assert compact['selected_season_record']['season']=='2024/25', compact
assert compact['selected_season_record']['appearances']==18
assert compact['selected_season_record']['starts']==12
assert compact['selected_season_record']['goals']==4
assert compact['selected_season_record']['minutes']==1195
print('compact selected-season stats test passed')


# Career aggregate is read only from the explicit career-total row.
career_total_html = """<html><body><h1>Career Total Player</h1>
<div>Career</div><div>Career — total · 2 seasons</div>
<div>154</div><div>152</div><div>13,517</div><div>79</div><div>16</div><div>13 Y</div>
</body></html>"""
ct=parse_profile_page(career_total_html,'https://soccer.et/player/career-total-player/','Career Total Player')
assert ct['summary']=={'appearances':154,'starts':152,'minutes':13517,'goals':79,'assists':16}, ct
print('explicit career total parsing test passed')


# Candidate discovery must use the exact player links published by Soccer.et.
# An old unverified/generated profile URL must never be retried.
candidate_players=[
    {'name':'T. Nigussu','profile_source_url':'https://soccer.et/player/t-nigussu/'},
    {'name':'Verified Player','profile_source_url':'https://soccer.et/player/verified-player/','profile_status':'verified_soccer_et_profile'},
]
candidate_rosters=[
    {'name':'T. Nigussu','profile_url':'https://soccer.et/player/real-soccer-slug/','club':'Test Club'},
    {'name':'Another Player','profile_url':'https://soccer.et/player/another-real-slug/','club':'Test Club'},
]
candidate_list,ambiguous=build_profile_candidates(candidate_players,candidate_rosters,[])
assert ('T. Nigussu','https://soccer.et/player/real-soccer-slug/') in candidate_list, candidate_list
assert ('T. Nigussu','https://soccer.et/player/t-nigussu/') not in candidate_list, candidate_list
assert ('Verified Player','https://soccer.et/player/verified-player/') in candidate_list, candidate_list
assert not ambiguous, ambiguous
print('Soccer.et source-link candidate test passed')


# HTTP failures now retain their actual cause rather than collapsing to "not retrievable".
class FakeResponse:
    status_code=404
    headers={'content-type':'text/html; charset=UTF-8'}
    text='<html>not found</html>'
    content=b'<html>not found</html>'
    url='https://soccer.et/player/not-a-real-slug/'
class FakeSession:
    def get(self,*args,**kwargs): return FakeResponse()
diagnostics=[]
assert get(FakeSession(),'https://soccer.et/player/not-a-real-slug/',diagnostics=diagnostics) is None
assert diagnostics[0]['reason']=='http_404' and diagnostics[0]['http_status']==404, diagnostics
print('HTTP diagnostic test passed')
