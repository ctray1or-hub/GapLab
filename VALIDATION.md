# Validation status

Checked locally:
- Five Python builder tests: schedule/data joining, zero vs missing scores, negative/missing yards, unavailable games, source schema checks, duplicate plays, invalid logo URLs, failed downloads and safe output handling.
- JavaScript game-browser tests: season/week changes, readable matchups, official-logo paths, automatic per-game fetching, cache reuse, pending games, failed-request recovery and prevention of stale response overwrites.
- Existing app regression checks: football drills, routes, protection, logs, GPS CSV imports, personal check-ins, short-week histories, backups, and demonstration isolation.
- Public-data app contains no embedded confidential team feed.

Not yet verified:
- Real nflverse downloads and logo bytes from this execution environment (requests receive HTTP 403).
- A full visual browser test (Chromium cannot launch here).
- The workflow running in the user's repository, deployment and live-site loading. Repository publishing access is unavailable in this workspace.

Synthetic test records are confined to tests and are never deployed as NFL data. No real NFL game files are bundled. The first successful GitHub Actions build fetches the real source data and makes the game picker usable on Pages. Existing live site has not been modified by this package.
