# ETH Scout player data sources

## Primary source: Soccer.et

Player data is collected from:
- Individual player pages, including their career chart, season selector, season record, form and game-log sections.
- Season-filtered club roster pages for all 18 configured clubs.
- CBE Ethiopian Premier League and historical Ethiopian Premier League competition pages, including player-stat and top-scorer tables.

### Competition pages
- 2026/27: https://soccer.et/competition/cbe-ethiopian-premier-league-2026-27/
- 2025/26: https://soccer.et/competition/ethiopian-premier-league-2025-26/
- 2024/25: https://soccer.et/competition/epl24-25/
- 2023/24: https://soccer.et/competition/ethiopian-premier-league-2023-24/
- 2022/23: https://soccer.et/competition/2022-23-betking-ethiopian-premier-league/
- 2021/22: https://soccer.et/competition/betking-ethiopian-premier-league/
- 2020/21: https://soccer.et/competition/13/
- 2018/19: https://soccer.et/competition/ethiopian-premier-league-2018-19/

The competition archive is available at https://soccer.et/league/ethiopian-premier-league/.

## Supplementary sources

Global Sports Archive and Transfermarkt are retained only where a player-specific source record was already reconciled. A dated Transfermarkt market-value observation is historical, not a live valuation.

## Source presentation in ETH Scout

The app renders player information as structured fields and statistics. Each profile has one consolidated **References** section at the bottom. It does not repeat source commentary alongside every stat.

The analyst exports (`player_profiles.json`, `player_profile_coverage.csv`, `player_profile_web_snapshots.json`, `player_season_history.json` and `players_by_season.csv`) preserve source URLs and verification metadata.

## Verification

- A profile page is accepted only if its main heading exactly matches the expected player name.
- Club/season rows retain their specific source URL.
- Competition-stat rows are accepted only when they have a player link and a club association.
- Header-driven statistics are assigned only from explicit labels; for icon-only tables the parser uses only the documented position-adjacent appearances/starts/minutes layout.
- Missing values remain blank in JSON and render as **—** in the app.
- The full automated crawl must run in GitHub Actions before all available Soccer.et records can be claimed as synchronized.

## Current-season authority: 2019 E.C. workbook (2026/27)

For the 2019 E.C. season, the supplied 18-club Google Sheet is the authoritative player source. The corresponding export is stored in `season_players_2019_ec.json`; these records replace any prior 2026/27 player rows in the app. Older season records remain available as historical records. Do not merge external ratings, ages, valuations or player stats into this season unless the source sheet is updated to include them.

The scheduled workflow `Sync 2019 E.C. player data from Google Sheets` polls the sheet's CSV exports every 30 minutes. It requires the spreadsheet to be viewable by anyone with the link. The workflow preserves the last successful app data if Google denies access or parsing/coverage checks fail.

The player workbook has 18 club tabs and no fixture/results tab. The match archive and fixture data are therefore not refreshed by this player-only import.
