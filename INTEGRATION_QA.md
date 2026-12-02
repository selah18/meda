# ETH Scout integration QA — 2 December 2026

## Snapshot validation

- `players.json`: **1,054** records
- Distinct player names: **875**
- Verified Soccer.et profile snapshots: **31** distinct names, linked to **43** player records
- `player_season_history.json`: **585** rows
- `clubs.json`: **18** clubs
- `matches.json`: **3,865** match records
- `standings.json`: **17** season snapshots
- Local club logo assets: **18** (plus other local artwork)
- Profile data exports: `player_profiles.json`, `player_profile_coverage.csv`, `player_profile_web_snapshots.json`

## Checks run

- All JSON files parse.
- `players.json` and the embedded `const players` array in `index.html` match exactly.
- All 18 club logo paths referenced by `clubs.json` resolve to local files.
- Soccer.et parser synthetic tests pass for: exact profile-title verification, career-summary extraction, selected-season extraction, roster links, competition player stats, club-name parsing when a logo placeholder appears, nationality, preferred foot and height.
- JavaScript syntax check is included in the build validation; this archive's inline scripts are also rechecked before packaging.

## Automation

The GitHub Actions workflow checks dated roster pages for all 18 clubs, discovers linked player profiles and newly listed players, requests seasons exposed by each profile, validates the data arrays and commits structured data exports and the updated `index.html`. The workflow is set to manual dispatch and weekly scheduled refresh. It has **not** yet run in GitHub for this archive; a complete external scrape is therefore not claimed in this QA report.

## Known limitations

- 844 of 875 distinct player names are not yet linked to an individually verified profile snapshot in this static build.
- 526 player records remain without a confirmed season assignment.
- No live browser session was available for visual interaction testing in this build environment.
- Missing data remains blank. Do not interpret the presence of a player row as proof that all attributes and match statistics are available.
