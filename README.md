# ETH Scout — Ethiopian football scouting and match analysis

A static-first Ethiopian Premier League scouting prototype with English, Amharic and Afaan Oromoo UI, theme switch, historical champions archive, squad database search, visual analytics and a basic demo predictor.

## Contents
- `index.html`: GitHub Pages-ready app (data embedded; no runtime dependencies)
- `players.json`: extracted squad-history player records from the supplied BeSoccer workbook
- `champions.json`: RSSSF champions list dataset
- `worker.js` + `wrangler.toml`: starter Cloudflare Worker endpoints

## Deploy on GitHub Pages
1. Create a repository and upload these files to the repository root.
2. GitHub → Settings → Pages → Build and deployment → Deploy from branch.
3. Choose `main` and `/ (root)` and Save. Open the Pages URL after deployment.

## Cloudflare Worker starter
Install Wrangler, authenticate and deploy:
```sh
npm install -g wrangler
wrangler login
wrangler deploy
```
Set a provider secret when you have a licensed API:
```sh
wrangler secret put PROVIDER_API_KEY
```
The worker is a scaffold only. It does not scrape or provide live scores.

## Data and model caveats
- Player rows were extracted from the supplied workbook; season duplicates, unknown position values and club spelling aliases are retained.
- Historical champions are based on RSSSF's `Ethiopia - List of Champions`, and the archive should be credited when reused.
- The predictor is a demo, not betting advice. It is not trained or validated against an actual Ethiopian match dataset and not connected to live fixtures.
- For live scores, standings, events and player stats, connect a provider with rights to use/distribute the data. Avoid scraping sources that prohibit it.

## Offline-first upgrade

This enhanced version intentionally uses **no external APIs**. Match entries, results, shortlist selections and notes are saved in browser local storage. It includes:
- Manual fixture/result logging and removal
- Club comparison by squad entry count, mean rating and mean age (where data exists)
- Scouting watchlist with save/remove
- Notes, JSON backup export and restore
- Illustrative pitch widget

The manual records are browser-local and are not synced across devices. Export a JSON backup regularly. The demo predictor and data-derived comparisons are illustrative, not validated forecasts or official statistics.


### Standings & crest update
Imported standings snapshots for all 17 seasons from the provided Ethiopian Premier League standings workbook (overall table final available matchday per season). Team crest images supplied in Ethiopian league.zip are included locally in logos/. No API calls are made for standings or crest images.

## Analytics upgrade (offline)
- The Analysis dashboard now shows the selected/latest standings snapshot's league metrics, top scoring clubs, best defensive records, and an interactive season-by-season club explorer with points, goal difference, goals for/against, and form.
- Values are sourced only from the supplied standings workbook. Latest seasons may be incomplete snapshots.
- No API or external runtime data dependency added.


## Match history & club intelligence

Added an offline Match History & Club Intelligence view, season filtering, club-filtered historical match records and club statistics computed from matches with complete scores. Source: supplied Ethiopian Premier League HTML dataset; missing score records are not fabricated.

## ScoutLab upgrade
- Added Player Comparison Lab with side-by-side supplied dataset summaries (entries, rating, age, clubs).
- Added locally saved scout report builder and TXT export.
- Added club profile explorer combining available standings snapshot, scored historical match records, and squad dataset counts.
- Scout reports are stored locally in the browser; this feature does not add an API dependency.

## Recruitment Network upgrade
- Added Recruitment Network workspace with player name, position, club and age-range filters.
- Candidate shortlist is saved locally in browser storage; supports scout grades (1-5), status and notes.
- Export a text scouting dossier for shortlisted players.
- No external API or fabricated performance metrics. Supplied dataset attributes are displayed as-is.


## Pro club dashboards upgrade
- Interactive club modal dashboards with season filters, recent form, goal totals, squad-age bands, player table and previous recorded matches.
- Dashboard stats are derived from the supplied player and match data only; missing event-level stats are not fabricated.
- Includes animated modal/card interactions and responsive layout.

## Scout Pro upgrade
- Added Scout Pro candidate finder with text, position, age and sort filters.
- Added three-player radar comparison using available rating, age proxy, height and market-value fields. This is explicitly a data-field comparison, not a fabricated football-attribute radar.
- Added locally saved scouting shortlist and CSV export.
- Candidate shortlist and comparison selections are stored in browser local storage.


## Recruitment Intelligence upgrade
- Added Recruitment Intelligence target finder with position, age, rating, market-value ceiling, nationality and keyword filters.
- Candidate score is a clearly labeled heuristic using only dataset rating, age and value—not hidden or fabricated performance attributes.
- Saved targets and scouting notes persist locally; reports can be exported as text dossiers.
- Candidate dossiers provide source fields and caveats; club match history is not presented as individual appearances.

## Native tactical & recruitment tools (November 2026)
The Tactical Board, Player Comparison and Stats Calculator are now built directly into ETH Scout. They do not embed or depend on Renderfoot pages.
- Tactical Board reuses the local Ethiopian club player database, supports formation selection, drag-and-drop player placement, saved XIs, coaching notes and text export.
- Player Comparison selects two actual records from `players.json`, displays supplied profile fields side by side, supports scout-entered 0–100 assessments stored locally, and exports a comparison report.
- Stats Calculator accepts verified match totals and calculates per-match rates, shot/pass accuracy, win rate and points per match, with text export.
- Tactical lineups, comparison grades and coaching notes are stored in the browser's local storage. They are not synced between devices.
- The player dataset does not contain complete event-level performance statistics. Scout-entered grades and manually entered totals are clearly distinguished from source data.


## Native tactical and performance tools (latest upgrade)
- The header **Scouting tools** menu now lists the full app toolset, grouped by recruitment, performance/tactics, and league/workspace.
- **Tactical board** remains native to ETH Scout and uses the imported club/player squad data.
- **Player comparison** provides two-player selection from the imported player database, editable 0–100 scout percentile grades, side-by-side profiles, strengths/development focus, a radar chart, and a PNG export.
- **Football statistics calculator** accepts player/team match totals and calculates goals/assists/xG per match, shot accuracy, pass accuracy, win percentage, points per match, minutes per match, and goals-minus-xG. It includes a normalized performance radar and PNG export.
- Comparison grades and calculator inputs are stored in the current browser's local storage. They are not synchronized across devices or scouts.
- Percentile grades are user-entered assessments, not verified league percentiles. xG is entered by the scout or supplied by a licensed data source; the calculator does not infer xG.
- PNG exports are generated locally in the browser; no third-party embeds are used.


## UI repair and team-aware statistics update

- Fixed Formation snapshots so the four formation cards use a responsive two-column/mobile grid instead of collapsing into narrow columns.
- Added a team selector to the Football Statistics Calculator, populated from the clubs already present in `players.json`.
- Selecting a team fills matches played, goals, wins, draws, losses, and available shot totals from matching imported records in `matches.json`.
- Metrics not present in the imported records (including xG, passing totals and player-level metrics) remain editable and are not fabricated.
- Improved mobile action-button layout and added safe spacing above the fixed bottom navigation.


## 18-club and player data expansion

Added `clubs.json` with all 18 clubs in the 2026/27 Ethiopian Premier League, canonical IDs, aliases, home cities, logo paths and reported squad-size indicators. All 18 club crest files are present in `logos/`.

`players.json` preserves the 472 pre-existing player records and adds the 30 names listed on the 2026/27 Halaba Ketema roster page, with only the listed positions and shirt numbers. Existing player records are assigned `club_id` only where the source club name maps unambiguously to a current club; historical or ambiguous club records remain unassigned rather than being incorrectly attributed.

`club_data_manifest.json` records the sources and coverage limitations. Squad-size counts are directory-reported counts, not verified individual player records. Do not treat them as proof that every player in each squad is already present. Missing player attributes and performance statistics remain blank rather than fabricated.


## Multi-season player database and profile integration (2 December 2026)

The latest uploaded enriched project ZIP was used as the base. The existing application, navigation, club records, match history, standings, champion data, crests and assets were preserved. Structured player records now include verified roster snapshots, season competition statistics, source-linked individual career profiles and profile/season exports.

- `players.json` and the embedded player array in `index.html` are synchronized at **1,054 player records** across **875 distinct names**.
- **31** individual Soccer.et player profiles are currently verified and integrated, linked to **43** player/season records.
- **844 distinct names** remain without an individually verified profile snapshot in this static archive. They remain searchable in ETH Scout and are included in the automated exact-name roster/profile reconciliation process where the source exposes a valid player page.
- Season-tagged records include **319** for 2026/27 and **209** for 2025/26; **526** records still have no confirmed season.
- `player_season_history.json` contains **585** reconciled season-history rows.
- All **18** clubs, **3,865** match records, **17** historical standings seasons and all **18** club logos are retained.
- Player profiles display available personal fields, career totals, season breakdowns, match form, goalkeeper metrics and relevant source links. References appear once at the bottom of each profile.
- Missing values are not filled by guesswork. The full external profile crawl still needs its first run from GitHub Actions.

See `PLAYER_DATA_COVERAGE.md`, `PLAYER_DATA_SOURCES.md`, `player_profile_sync_report.json` and `player_profile_coverage.csv` for coverage and provenance details.


## Player profile data refresh

This build stores player profile information as structured JSON. The scouting profile shows available career totals and season rows, with all external references grouped at the bottom of the profile. Missing personal fields are left blank.

To pull additional public Soccer.et data after publishing this archive:

1. Commit the archive contents to the repository's `main` branch.
2. Open **Actions** in GitHub.
3. Run **Sync player data from Soccer.et** using **Run workflow**.
4. Review the workflow summary and its player/profile counts. A successful run commits refreshed player records, season histories, CSV exports, profile snapshots and the embedded app player data.

The workflow is configured to run weekly as well. The first full crawl can take a while because it checks each available club-season roster and then opens exact player profile and season pages. The live crawl must complete successfully before claiming every available player profile is fully reconciled.


## Soccer.et player data sync upgrade
- Player profiles render missing values as an em dash; no "unverified" text is shown in the player profile.
- Player profiles display career and season data as structured stats, with one consolidated References section at the bottom.
- `scripts/sync_soccer_et.py` now parses career-chart rows, selected-season records, competition player-stat rows and top-scorer tables.
- Competition sources are configured for 2026/27 through the available 2018/19 archive seasons, and club roster sync also attempts the older season filters published by Soccer.et.
- Publish to `main`, then run GitHub → Actions → Sync player data from Soccer.et. The workflow also runs weekly.
- The current ZIP preserves 1,054 records and 31 previously verified individual profile snapshots; the full live crawl must complete in Actions before broader profile coverage can be claimed.

## 2019 E.C. (2026/27) player source update

The current-season player records are now sourced from the supplied 18-club workbook/Google Sheet, not the previous mixed 2026/27 roster snapshot. `season_players_2019_ec.json` is the source-specific export and the `2026/27` rows in `players.json` and the embedded app dataset are synchronized from it. Recruitment and scouting default to this season and display only recorded player fields (shirt number, position, appearances, minutes, goals, penalty goals and cards); missing age, nationality, valuation and ratings remain blank.

The GitHub Actions workflow `Sync 2019 E.C. player data from Google Sheets` polls every 30 minutes. The sheet must be accessible to anyone with the link as Viewer. The source workbook currently contains no fixtures/results tab, so existing match and fixture data are retained but are not claimed as refreshed from the 2019 E.C. player sheet.


## 2019 E.C. fixtures and match analysis

The current 2019 E.C. package includes the 51-match fixture schedule and 89-row match-performance tracker supplied by the project owner. See `DATA_SOURCE_2019_EC.md`, `fixtures_2019_ec.json`, and `match_results_2019_ec.json` for source coverage and data handling. The Fixtures & Results page keeps the schedule and tracker separate because their matchweek coverage differs.
