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

## Executive & Coaching Studio Integration

A standalone Executive Studio is integrated at `executive-studio/index.html` and accessible from the ETH Scout navigation as **Executive Studio**. It includes club executive overview, contract register, financial planning, recruitment pipeline, performance snapshot trends, tactical boards, simulation and boardroom report tools.

This module is locally stored in the browser and works without an API connection. It is embedded in the app view and can also be opened in a separate window.
