# ETH Scout — player database coverage and data integrity

**Build:** 2 December 2026  
**Project:** `meda-main`  
**Primary player file:** `players.json`  
**Website entry:** `index.html`

## What changed in this build

The latest uploaded archive contained two different player counts: 502 records in `players.json` and only 472 in the embedded player array inside `index.html`. The website therefore did not expose 30 records that were already present in its own JSON database. This mismatch is corrected.

| Reconciliation action | Count |
|---|---:|
| Existing `players.json` records preserved | 502 |
| Additional verified roster rows from 2026/27 | 196 |
| Additional verified roster rows from 2025/26 | 205 |
| Existing exact player/club rows enriched with season/source metadata | 44 |
| New player rows appended | 357 |
| Final player records in app and `players.json` | **859** |
| Legacy records still without a verified season | 458 |

The 401 season roster records are included in `player_season_history.json` and `players_by_season.csv`. Existing player names and previous populated attribute values were retained. When a roster source confirmed an exact player-name and club match, season and provenance metadata were added; source values do not overwrite populated legacy attributes.

## Season and club coverage

### 2026/27

- 196 source-listed roster entries across 7 clubs are in the main player database.
- The seven season-specific roster pages are for Negelle Arsi, Ethiopia Bunna, Bahir Dar Ketema, Sheger Ketema, Ethio Electric, Halaba Ketema, and Ethiopia Medin / Ethiopian Insurance.
- 24 appearance-only player names from Gamo Chencha, Hadiya Hossana and Wolwalo Adigrat University are kept separately. Appearance is not treated as squad registration.
- 63 player names from Kidus Giorgis / Saint George and Adama Ketema active-squad pages are kept separately because those pages do not establish a season.
- The remaining current clubs do not have verified 2026/27 player roster records in this evidence set.

### 2025/26

- 205 source-listed roster entries across 6 clubs are in the main player database: Mechal, Sheger Ketema, Hawassa Ketema, Sidama Bunna, Wolaitta Dicha and Fasil Kenema.

### 2010/11–2024/25

- The uploaded app contains 17 season standings snapshots and historical match data. These are preserved.
- The old 502-row player database did not carry a reliable season field. It is not safe to assign those 458 remaining legacy records to a season from club-name similarity or current club affiliation.
- The 2023/24 Ethiopian Premier League Year Book provides aggregate registration information (including 483 registered players across 16 participating clubs), but the evidence retrieved for this build did not supply player-by-player registration lists.
- FootyStats lists player-stat CSVs for selected seasons (e.g. 59 rows in 2024/25, 49 in 2023/24, and 40 in 2021/22). These are player-stat dataset counts, not full registered squad rosters, and they have not been imported as a roster.
- Transfermarkt's 2024/25 overview lists 18 clubs and 527 players in aggregate, but it does not serve as a player-by-player club roster in the retrieved evidence.

**Important:** This package improves the player's database and covers the available verified rosters for 2025/26 and 2026/27. It does not falsely claim that every individual player in every club for every season from 2010/11 through 2026/27 is verified. Older player-season rows remain unknown until season-specific evidence can be matched.

## How to use the app

Open **Scout players** and use the season selector:
- **All available seasons** — legacy plus both verified roster seasons.
- **2026/27** — current season roster entries.
- **2025/26** — previous season roster entries.
- **Legacy · season unverified** — preserved previous records without a season assignment.

Player profiles show the season and an external source link for source-backed roster entries. Missing photos, dates of birth, nationality, height and performance statistics are left blank when not supported.

## Evidence files

- `players.json` — complete app player data, including legacy and verified season rows.
- `player_season_history.json` / `players_by_season.csv` — all 401 season-tagged roster rows with provenance.
- `player_evidence_unseasoned.json` — active squad evidence without a proven season.
- `player_appearance_evidence_2026_27.json` — appearance-only evidence, not full squad registrations.
- `club_season_participation.json` — every club appearing in the app's 17 supplied standings snapshots.
- `player_merge_report.json` — machine-readable counts and merge policy.
- `player_position_reconciliation_notes.json` — cases where a source-listed position differed from a populated legacy value; the old value was preserved.
- `data_sources/` — original roster CSVs, source register, season coverage, champions index and reconciliation evidence.

## Data integrity rules

1. Never infer a player's season from a current club, team alias or match history alone.
2. Never present an appearance-only name as a registered squad member.
3. Never assign a season to an active squad list if the page does not identify the season.
4. Never fill missing shirt numbers, photos, nationality, dates of birth, height or performance statistics with guesses.
5. Never overwrite a populated old field in the legacy database during source reconciliation.
6. Retain separate rows where the same player appears for the same club in different seasons.


## Latest archive integration note

The build was merged into the newly uploaded `meda-main(1).zip`, not the older archive. Its latest `index.html` interface/redesign, splash asset, logos, clubs, matches, standings, champion records, worker starter and workflow files were retained. The season-aware player filter and source-aware profile view were added to that latest page. The JSON database and embedded browser database both contain the same 859 player records.

## Historical completeness limitation

The 458 legacy player rows are deliberately retained as season-unassigned because the source archive did not identify their seasons. Historical standings and match results do not prove individual player registration or club membership. The 2024/25 and 2023/24 handbook/statistics sources have been added to the source register as research leads, but a partial search snippet is not treated as a complete roster. Earlier-season player rosters remain incomplete until full club-by-club season sources are reconciled.
