# Soccer.et profile link fix

## What changed
- Player profile URLs are now taken from actual `/player/` links published on Soccer.et club roster and competition pages.
- Removed guessed `/player/<display-name>/` URL generation. Display names, initials, apostrophes and spelling differences do not reliably produce Soccer.et slugs; guessed links caused avoidable 404s.
- Previously verified Soccer.et profile URLs are retained. Old unverified/generated URLs are ignored.
- Candidate ordering is deterministic (name + exact URL), so manual batches can use offsets 0, 75, 150, etc. against an unchanged source snapshot.
- Failed requests now record actionable reasons such as HTTP 404/403/429/5xx, timeout, unexpected content type, empty response, and request exceptions, plus available response metadata.
- Season-profile fetching defaults to 30 seasons per player to cover all seasons exposed by the profile's own season selector.
- Added tests for exact source-link discovery and HTTP failure diagnostics. Existing parser and data validation tests remain.

## Run instructions
1. Replace the repository files with this archive's contents (the archive has `index.html` and `.github/` at its root).
2. In GitHub Actions, run **Sync player data from Soccer.et** with profile offset `0`, profile limit `75`, and profile season limit `30`.
3. Continue with offsets `75`, `150`, `225`, etc. until the report shows no remaining candidate pages.
4. Review `player_profile_sync_report.json`. A 404 now means the exact link published by Soccer.et itself returned 404; it is no longer caused by a guessed display-name slug.

## Data integrity
No existing player records, club records, statistics, historical season data, or UI files were rewritten in this patch. The workflow continues to validate 18 clubs and checks that `players.json` matches the embedded player array in `index.html`. Missing values remain missing rather than being inferred.
