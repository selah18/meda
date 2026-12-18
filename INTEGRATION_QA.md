# ETH Scout integration QA — 2 December 2026

## Preserved project data
- Player records: 1,054
- Distinct player names: 875
- Verified Soccer.et profile snapshots in the supplied snapshot: 31
- Records linked to verified profile snapshots: 43
- Season-history rows: 585
- Clubs: 18
- Matches: 3,865
- Historical standings seasons: 17
- Club logos: 18

## Upgrade
- Player profile fields render unavailable values as an em dash, not "unverified".
- Removed profile verification and data-status badges from the player detail card.
- Retained one consolidated References section at the bottom of the player profile.
- Added career-chart text parsing for player profile pages.
- Improved selected-season parsing for `?season=YYYY-YY` URLs.
- Improved season-record numeric extraction from Soccer.et's compact label/value text.
- Added competition table parsing for both full player-stat tables and top-scorer tables.
- Added historical competition page URLs for the seasons that are publicly discoverable.
- Expanded profile season fetching to all seasons exposed by the page selector (up to 30).
- Added penalty goals, shots and shots-on-target fields to the profile data model.
- Expanded default roster season attempts to include Soccer.et's listed historical seasons.

## Checks run
- `python tests/test_sync_soccer_et.py`: passed, including profile personal fields, exact-title matching, season stats, career chart, roster links, current competition rows and top-scorer rows.
- Python compile check for `scripts/sync_soccer_et.py`: passed.
- Node `--check` for the embedded application JavaScript: passed.
- `players.json` and embedded `const players` remain synchronized.
- All JSON files parse.
- All club logo assets referenced by `clubs.json` resolve locally.

## Sync execution status
The expanded GitHub Actions workflow is included but has not been run from this local build. The 31 existing profile snapshots and 46 existing 2026/27 competition observations are the verified local snapshot; the full 875-player crawl is not claimed complete. After publishing, run **Actions → Sync player data from Soccer.et → Run workflow**. The job will then refresh available player profiles, season records, competition stats, club rosters and newly discovered players and commit the results.


## Fixture / match tracker import

- 51 fixture schedule rows and 89 match tracker rows are imported into the 2019 E.C. section.
- 75 tracker rows include scores; 14 have no score entered and remain blank.
- Fixture schedule and performance tracker are separate in the UI because their matchweek coverage differs.
- Browser JavaScript syntax check: passed with Node.js `--check`.
