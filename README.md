# GapLab: automatic NFL game browser

Visitors choose a season, week or playoff round, and matchup. Clicking a game loads its plays and calculations automatically. No game IDs, downloads, uploads, API keys or accounts are required for visitors.

## Install once on ctray1or-hub/GapLab

Site: https://ctray1or-hub.github.io/GapLab/
Repository: https://github.com/ctray1or-hub/GapLab

1. Extract this package. Add its contents to the root of your repository, preserving the paths below. Replace the existing index.html. Do not upload the ZIP itself as the site.
2. Ensure `.github/workflows/gaplab-pages.yml` is included. Some file pickers hide `.github`. In GitHub's web interface you can use **Add file → Create new file**, enter `.github/workflows/gaplab-pages.yml`, and paste the contents of the included workflow. Add the scripts and tests folders, and nfl-seasons.json, as well.
3. Open **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**. If another custom workflow already publishes the site, disable that old publishing workflow to prevent competing deployments. This package replaces only the GapLab publishing workflow, not unrelated workflows.
4. Open **Actions → Publish GapLab with NFL data → Run workflow** on your default branch. The supplied trigger supports `main` and `master`; change it if your default branch has another name. If GitHub asks to enable Actions, enable it for this repository.
5. Wait for both **build** and **deploy** to succeed. The first run downloads three seasons and team images. Then open your Pages URL and refresh. In **More tools → Sample Feed**, select a season, week, and matchup.

This is a one-time site-owner setup. It does not require athletes or coaches to handle data files. Merely replacing index.html is insufficient: the data build and publishing workflow must run once.

## What runs automatically

- On a push to main/master, on a manual run, and daily at 11:30 UTC, GitHub downloads public nflverse schedules, play-by-play, and team metadata.
- It downloads the existing official team logo PNGs hosted by ESPN at the URLs listed in nflverse's team metadata. No replacement or generated team emblems are used.
- It retains only the play-by-play fields used by GapLab, splits the season into small game CSVs, and builds a schedule catalog with actual data availability.
- It publishes index.html plus the data and logos to the same Pages site. Browser requests therefore do not depend on cross-origin access to GitHub release downloads.
- Only these generated public files are published. Other repository files, private uploads, tests and backups are not copied to the website.
- If downloading or validation fails, the job stops before deployment. The previously published site remains in place. GitHub schedules can be delayed; the displayed update time is the actual build time, not a live-data claim.

No backend server is needed during visits: GitHub Actions prepares the data, and GitHub Pages serves it. The existing HTML/CSS/JavaScript app is retained. The new data preparation script is Python standard library code.

## Package paths

- index.html — updated app
- nfl-seasons.json — published seasons, initially 2024, 2025, 2026
- scripts/build_nfl_data.py — fetches and checks public data
- .github/workflows/gaplab-pages.yml — tests, builds, updates and publishes
- tests/test_nfl_build.py — builder tests with synthetic fixtures
- tests/check_game_browser.cjs — game-picker tests with synthetic fixtures
- VALIDATION.md — what has and has not been checked

To add another available season, edit nfl-seasons.json and commit. Do not add a future season before nflverse publishes its play-by-play release. A missing release fails the build rather than silently showing fake games.

## Validation after installation

1. Open `https://ctray1or-hub.github.io/GapLab/data/catalog.json`. A successful deployment returns a catalog with seasons, team metadata and games.
2. In the app, choose 2024 → Week 1 → Baltimore Ravens at Kansas City Chiefs. Confirm logos display and a play table loads. Inspect raw fields and calculate the mean of several filtered rushing plays yourself.
3. Switch games rapidly, then change the week. The title and play rows should always belong to the selected game; previous rows should disappear while a new game loads.
4. Check a pending game: it should be unavailable, not a table of zero stats.
5. Refresh the page and repeat. Personal athlete logs and well-being responses should remain separate from NFL observations.

If the library is unavailable, inspect the build job before changing the app. A site with only the HTML cannot supply game data. If the HTML preview restricts requests, use the published Pages URL. If a build fails, fix the upstream error and rerun the workflow; no data files need to be uploaded by visitors.

## Data and interpretation

Sources:
- Schedules: https://github.com/nflverse/nfldata/blob/master/data/games.csv
- Play-by-play: https://github.com/nflverse/nflverse-data/releases/tag/pbp
- Team names and logo URLs: https://github.com/nflverse/nflverse-pbp/blob/master/teams_colors_logos.csv
- Field definitions: https://nflfastr.com/articles/field_descriptions.html

The app shows an educational called-rush average, not an official box-score rushing total. Sacks and scrambles are dropbacks; kneels, spikes, no-play and special-team records do not enter that average. Missing yardage is excluded from the denominator; losses are retained. Player positions are not inferred. Schemes, fronts, exact routes and yards after contact are not inferred from this feed. NFL observations do not establish college performance expectations or injury risk.

NFL team marks remain the property of the respective teams. GapLab is an independent educational prototype with no NFL or team endorsement. Source attribution and build time are retained in the public catalog. No confidential college team dataset is included.
