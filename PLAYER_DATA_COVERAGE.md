# ETH Scout player data coverage — 2 December 2026

## Database snapshot

- Player records: **1,054**
- Distinct player names: **875**
- Individual player profiles with a source-verified Soccer.et profile snapshot: **31**
- Player-record occurrences linked to those verified profiles: **43**
- Season-history rows: **585**
- Season-tagged player records: **528** (319 for 2026/27 and 209 for 2025/26)
- Current competition clubs retained: **18**

## Record types

| Record grouping | Rows |
|---|---:|
| Legacy imported records, season not verified | 460 |
| Season roster records | 455 |
| Current squad records without explicit season | 62 |
| Appearance-only evidence records | 23 |
| Competition player-stat records | 50 |
| Profile-only records | 4 |

Record types describe the data provenance and are not additive with season totals when a record has more than one dimension.

## Individual profiles currently enriched

The current source-verified profile snapshot includes:

- Abel Yalew
- Abinet Demissie
- Abubakar Adamu
- Abubeker Nura
- Abubeker Sanni
- Addis Gidey
- Anteneh Tefera
- Ashenafi Elias
- Bekalu Adugna
- Biniam Ayten
- Biniam Getachew
- Carlos Damtew
- Dawit Tefera
- Degife Alemu
- Ermiyas Shumbeza
- Eyob Matewos
- Getaneh Kebede
- Gezahegn Desalegn
- Henok Arficho
- Henok Ermias
- Henok Yibeltal
- Kaleb Beyene
- Mujib Kassim
- Natnael Daniel
- Seid Habtamu
- Shimeket Gugsa
- Simon Peter
- Tafese Solomon
- Tebarek Hefamo
- Welid Usman
- Wondmeneh Dereje

## App integration

- Player details are held as structured JSON in `players.json` and embedded in the app's `index.html`.
- Individual profile panels render personal attributes, career totals, season-by-season statistics, player image, current club, last-five form, goalkeeper statistics and other available fields when a source supports them.
- Season history is stored separately in `player_season_history.json` and exported in `players_by_season.csv`.
- `player_profiles.json`, `player_profile_coverage.csv` and `player_profile_web_snapshots.json` expose profile coverage and source snapshots for analyst use.
- Each profile has one consolidated **References** section at the bottom. Source citations are not repeated in the explanatory copy throughout the profile.
- Unknown or unavailable fields remain blank; unseasoned squad pages and appearance-only evidence are explicitly distinguished.

## Automated collection for all available and newly discovered players

The repository includes `scripts/sync_soccer_et.py` and `.github/workflows/sync-player-data.yml`. After the archive is published to the `main` branch, run **Actions → Sync player data from Soccer.et → Run workflow**. The workflow is configured to:

1. Check dated roster pages for all 18 clubs across the selected seasons (default 2026/27 through 2018/19).
2. Discover exact player profile links from rosters and competition statistics pages, including players not already in the database.
3. Verify that each profile heading exactly matches the roster/player name before accepting its profile data.
4. Fetch the seasons offered by each confirmed profile and keep career totals separate from season totals.
5. Update player records, season history, profile coverage, CSV exports, profile snapshots and the embedded app data.
6. Commit only validated changes back to the repository.

The automated workflow has been added but **has not yet been executed against Soccer.et** in this local build. Current live-scrape coverage therefore remains 31 of 875 distinct names. The workflow must complete before the remaining players can be described as fully enriched. Network restrictions in the local build environment prevented a full external crawl here.

## Data quality limits

- The 31 profiles above are the only individual player pages included as verified profile snapshots in this archive.
- **844 distinct player names do not yet have an individually verified profile snapshot.** They remain available as player records and can be matched during the automated roster/profile crawl.
- 526 records have no confirmed season assignment.
- Historical seasons are only added where a source page exposes the relevant player/season information; standings or team participation must not be treated as proof of a full squad roster.
- The supplied player source pages do not expose every attribute for every player. Missing birth dates, heights, footedness, values, match logs and advanced performance fields remain blank until verified.
