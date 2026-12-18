# 2019 E.C. season data sources

The Meda app now includes three separately sourced datasets for the 2019 E.C. (2026/27) season:

1. **Player recruitment / scouting** — `season_players_2019_ec.json`, imported from the 18-club player workbook / Google Sheet.
2. **Fixture schedule** — `fixtures_2019_ec.json`, imported from `ethiopian_premier_league_2019ec-fixture.xlsx`.
3. **Match performance tracker** — `match_results_2019_ec.json`, imported from `_2019ec_ethiopian_premier_league_match_performance_tracker.xlsx`.

## Coverage and handling

- Fixture schedule: 51 scheduled matches across matchweeks 2, 3, 4, and 8–12.
- Match performance tracker: 89 records across matchweeks 1–10; 75 have scores and 14 have no score entered.
- The match tracker contains 135 goals across the 75 records with scores.
- Matchweek, source-language team labels, matchday text, venue/time text, score and scorer notes are retained. Team names are normalized to the club names used by the app for search and club analysis.
- The fixture schedule and performance tracker are shown as separate source datasets. They cover different matchweek ranges and have not been automatically paired or reconciled. No missing results, dates, venues, or scorers are inferred.
- The app embeds the datasets in `index.html` for offline/static use and also keeps the normalized source JSON files in the project.

## Automatic updates

The existing GitHub Actions workflow polls the published Google Sheet for player data every 30 minutes. The two fixture/match workbooks supplied separately are bundled snapshots; they are not yet part of that Google Sheet sync. To make those two datasets update automatically too, add their fixture and match-tracker tables as published tabs in the same Google Sheet and extend the sync workflow to read those tabs. Until then, updating either workbook requires importing the new workbook data into the project.
