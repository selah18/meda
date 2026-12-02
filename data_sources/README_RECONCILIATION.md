# ETH Scout — multi-season player reconciliation package

**Audit date:** 2026-12-01

## What this package contains

- `rosters_2026_27_verified.csv`: source-listed players from seven season-specific club roster pages.
- `rosters_2025_26_verified.csv`: source-listed players from six season-specific club roster pages.
- `appearances_only_2026_27.csv`: three clubs' players visible in season-specific appearances lists. These are not full squads.
- `squad_pages_unseasoned.csv`: active/squad lists from two club pages where the displayed page does not establish a season.
- `clubs_2026_27.csv`: the 18 clubs in the live 2026/27 competition table, canonical IDs and spelling variants.
- `season_coverage_summary.csv`: coverage status for each available season from 2010/11 through 2026/27.
- `league_champions_2010_11_to_2026_27.csv`: historical champion index.
- `source_register.csv`: source URL, scope, and what each source was used to verify.
- `reconciliation_database.json`: machine-readable version of the above.

## Reconciliation summary

- 2026/27: 196 players across 7 clubs have a current-season roster page.
- 2025/26: 205 players across 6 clubs have a season-specific roster page.
- 2026/27 appearance evidence only: 24 players across three clubs.
- Season-untagged squad pages: 63 players across two clubs.
- Current 2026/27 clubs: 18.

## Important limitation — this is not yet a complete all-season database

The public ETH Scout repository README says its legacy `players.json` came from the supplied BeSoccer workbook and that season duplicates and club aliases were retained. The currently published `players.json` has no `season` field on the records. Therefore the legacy 472 rows cannot safely be attributed to an exact season from the JSON alone. Do not carry those players into every season or infer a season based on a current club name.

The source search completed in this pass found season-specific roster pages for 7/18 current clubs in 2026/27 and 6 clubs in 2025/26. The other historical seasons remain un-reconciled at individual-player level. This package makes the gaps visible rather than filling them with guessed transfers or fabricated appearances.

## Data quality rules

- Missing numbers, photos, birth dates, nationality, height and statistics are blank/null.
- Duplicate numbers shown by the source are kept as source-listed.
- Current-season appearances are not treated as squad registrations.
- A squad page without an explicit season stays in `squad_pages_unseasoned.csv`.
- Names are transcribed as shown by Soccer Ethiopia. Spelling/Latin transliteration variants are not silently merged into player identities.
- The 2025/26 roster rows are not labelled as 2026/27 players.

## Integration notes

This package is a data supplement and audit. It does not contain an edited `index.html` or replace the legacy app's existing `players.json`. The current GitHub project remains available at:

- Repository: https://github.com/selah18/meda
- Legacy player list: https://raw.githubusercontent.com/selah18/meda/main/players.json

For safe app integration, import the season-specific roster tables into a new season-aware table keyed by `(season, club_id, player_name)` while retaining the source URL and verification status. Keep legacy rows as `season=null` until the original BeSoccer workbook or a season-keyed export is available. This avoids corrupting the old player search and avoids treating multiple-year players as current.

## Current club list

The 18 club names in `clubs_2026_27.csv` follow the live Soccer Ethiopia 2026/27 competition standings. A few names have known public variants; variants are preserved as alias candidates rather than forcibly merged where identity is not certain.


## Integration into the latest ETH Scout project (2026-12-02)

This evidence pack is now integrated into `players.json` and the main `index.html` player database. The uploaded project had 502 records in `players.json`, while its embedded player array had only 472; the 30 previously added Halaba entries were therefore not visible in the web app. The updated project synchronizes both data stores.

- Preserved all 502 records that were already in the uploaded `players.json`.
- Added 357 new season-tagged player records that were missing from that database.
- Enriched 44 exact existing player/club rows with verified season and source metadata without replacing any previously populated values.
- Final app database: 859 records, with 196 tagged 2026/27 and 205 tagged 2025/26.
- 458 original records remain season-unassigned.
- Appearance-only and season-unconfirmed squad entries remain in separate evidence files and are not represented as registered rosters.

The app now lets the user filter by 2026/27, 2025/26, all records, or legacy/unassigned records, and shows the source roster URL in the player profile where available.

This remains a **partial historical player reconciliation**, not a claim that every club's squad for all 17 standings seasons has been recovered. Older club/player identities are not assigned to a season without season-specific evidence.
