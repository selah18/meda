import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.sync_soccer_et import parse_profile_page,parse_roster_page
html='''<html><head><meta property="og:image" content="https://soccer.et/photo.png"></head><body><h1>Sample Player</h1><div>Position</div><div>Goalkeeper</div><div>Current Club</div><div>Kidus Giorgis</div><div>Nationality</div><div>All Seasons 2026 2025/26 2024/25</div><div>Games Played</div><div>10</div><div>-</div><div>Per Game</div><div>Games Started</div><div>8</div><div>0.8</div><div>Per Game</div><div>Minutes</div><div>700</div><div>70</div><div>Per Game</div></body></html>'''
p=parse_profile_page(html,'https://soccer.et/player/sample-player/','Sample Player')
assert p['position_label']=='Goalkeeper'
assert p['current_club_name']=='Kidus Giorgis'
assert 'nationality' not in p, p
assert p['summary']['appearances']==10 and p['summary']['minutes']==700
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
