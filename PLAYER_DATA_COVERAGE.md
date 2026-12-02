# ETH Scout player data coverage — 2 December 2026

## Existing integrated snapshot

- Player records: **1,054**
- Distinct player names: **875**
- Individually verified Soccer.et profile snapshots in this offline archive: **31**
- Player-record occurrences linked to those profile snapshots: **43**
- Season-history rows: **585**
- Current competition clubs retained: **18**
- Current 2026/27 competition snapshot observations already imported: **46**

The previous snapshot remains intact. This upgrade improves the profile parser, adds competition-stat parsing for historic seasons with known Soccer.et pages, and expands the automated sync window.

## In-app display rule

Missing or unavailable values display as an em dash (**—**). The profile does not show "unverified" or "not yet verified" status text. Verification and source metadata remain in the analyst data files and are not presented as player attributes.

## Profile data collected when Soccer.et publishes it

- Player name, image, position, current club, nationality, date of birth, age, height, preferred foot and shirt number
- Career totals: appearances, starts, minutes, goals, assists and available disciplinary totals
- Club-by-club and season-by-season career rows
- Selected-season statistics, including appearances, starts, minutes, goals, assists, penalty goals, cards and goalkeeper statistics where present
- Recent form, last win/loss and game logs where readable source data is available
- Player registrations from season-filtered club rosters
- Competition-stat rows and top-scorer rows with player-specific links

No unlabeled icon-only numeric column is assigned a statistic label. Where Soccer.et does not publish a value, ETH Scout leaves it blank and the profile renders **—**.

## Competition pages configured for sync

- 2026/27 CBE Ethiopian Premier League
- 2025/26 Ethiopian Premier League
- 2024/25 Ethiopian Premier League
- 2023/24 Ethiopian Premier League
- 2022/23 Betking Ethiopian Premier League
- 2021/22 Betking Ethiopian Premier League
- 2020/21 Ethiopian Premier League
- 2018/19 Ethiopian Premier League

These pages are queried only for player-linked rows. Season-specific player pages and club roster pages remain the primary way to obtain detailed player and roster information.

## Automated sync across existing and newly discovered players

The repository includes `scripts/sync_soccer_et.py` and `.github/workflows/sync-player-data.yml`.

After publishing this archive to the `main` branch:
1. Open **GitHub → Actions → Sync player data from Soccer.et**.
2. Choose **Run workflow**. The default season list includes the available league seasons and historical season selectors.
3. The job checks the 18 configured club pages, parses linked competition statistics, discovers new player links, validates exact profile headings, then fetches each season offered by a verified player profile.
4. It updates player records, season history, the profile index, references, CSV exports and embedded `index.html`.
5. It validates the JSON/app data and commits successful changes.
6. The workflow also runs weekly.

The sync job has **not been executed from this local archive build**. Therefore, this ZIP does not claim that all 875 names already have profile pages or complete career data. The 31 existing verified profiles and 46 existing current-season observations are retained; the expanded sync is ready to fetch further data once run in GitHub Actions.

## Data quality rules

- A profile is accepted only when its main heading exactly matches the expected player name.
- Ambiguous player names with multiple different profile URLs are not auto-linked.
- A roster registration is not treated as a match appearance.
- Career totals are kept separate from season totals.
- No absent value is converted to zero.
- No unavailable profile field is inferred.
- A missing profile or missing statistic renders as **—** in the app.
- Historical seasons are included only when Soccer.et exposes a relevant roster/profile/competition page.
