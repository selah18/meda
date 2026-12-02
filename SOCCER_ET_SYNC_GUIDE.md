# Soccer.et data refresh

1. Publish the contents of this ZIP to the `main` branch of the MEDA repository.
2. Open the repository's Actions tab.
3. Choose **Sync player data from Soccer.et**.
4. Select **Run workflow** and leave the default season list unless you need a narrower refresh.
5. Wait for the job to finish. It validates exact profile names, season records and embedded data before committing.
6. Review `player_profile_sync_report.json` and `PLAYER_DATA_COVERAGE.md` for the counts and any failed pages.

The workflow is also scheduled weekly. It discovers player profile links from club rosters and competition statistics pages and attempts exact-name profile verification for existing player records. New names found in season-filtered rosters or competition tables are added without replacing unrelated legacy records.

Missing profile fields and unavailable stats are stored as empty values and rendered as an em dash (—). No blank value is treated as zero.
