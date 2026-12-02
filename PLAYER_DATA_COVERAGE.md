# ETH Scout player data update — 2 December 2026

## Database synchronization
- Original `players.json` records retained: **502**
- Final records in `players.json`: **948**
- Embedded `const players` records in `index.html`: **948** (exactly synchronized)
- Season-tagged roster / appearance records: **425**
- Additional current active-squad names with no season stated: **63**
- Additional appearance-only records: **24**
- Saint George / Kidus Giorgis records visible in app database: **33**

## Evidence categories
- legacy_unverified: 460
- season_roster: 401
- active_squad_season_unverified: 63
- appearance_only: 24

## Important data handling
- All 502 original player rows are retained.
- The 2025/26 and 2026/27 roster records carry their source URLs and verification status.
- Saint George records from the Kidus Giorgis squad page are included, but left season-unassigned because the source page does not state a season.
- Appearance-only records are explicitly marked `appearance_only`; they are not presented as a complete registered squad.
- Missing photos, dates of birth, nationalities, heights and statistics remain blank unless a source provides them.
- Historical legacy players are not assigned to seasons by inference.

## Standings club logos
The logo resolver now normalizes club names and known aliases, including Saint George / St. George / Kidus Giorgis, Hawasa / Hawassa Ketema, Mechal SC, Bahardar, Negelle / Negele Arsi, Hadiya Hosaena, Welwalo Adigrat and Gamo Chencha FC. The original 18 PNG club logo assets are retained.

## Deployment
This archive is structured with `index.html` at the ZIP root. For the existing GitHub Pages URL `https://selah18.github.io/meda/index.html`, upload/commit the **contents** of this ZIP to the repository's publishing root (the folder containing the current `index.html`), replacing the old files. Do not upload the ZIP as a nested `meda-main/` directory, or GitHub Pages will continue serving the old root `index.html`.

## Limitation
This package does not claim complete player registrations for every historical season. Full all-season squad history requires reliable season-specific club rosters for each past season. No missing player names or statistics have been invented.
