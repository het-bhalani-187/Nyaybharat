# Daily court data update

**What runs:** `.github/workflows/daily-update.yml` runs every day at **00:00 IST** (18:30 UTC). It runs `tools/update_pendency.py`, which downloads the latest NJDG readings from the open dataset
https://github.com/knowmoreindia/njdg-data (CC BY 4.0, read from njdg.ecourts.gov.in every day: 765 court districts, 25 High Courts, the Supreme Court),
rewrites `data/pendency.json` and the copy embedded in `index.html`, validates it, and commits the change. A static host (GitHub Pages) then serves the new files.

**Checks before anything is written** (otherwise the job fails, nothing changes, and GitHub emails the repo owner):
- at least 99% of districts were read on the chosen day, all 25 High Courts, and a Supreme Court reading exist
- High Court rows add up to the dashboard total; district sum is within 1.5% of NJDG's own all-India total
- the newest reading is no more than 6 days old
- civil + criminal = total on every row; every map shape is covered; every figure has a source

## One-time setup
1. Create a GitHub repository and upload everything in this folder (`index.html` at the top level, plus `data/`, `tools/`, `.github/`).
2. Settings, Pages: deploy from the `main` branch, root folder. Settings, Actions, General: allow workflows to read and write.
3. Actions tab: run "Daily court data update" once by hand to confirm it passes. After that it runs every night.

## Good to know
- GitHub can start a scheduled run a few minutes after 00:00, and may pause schedules on repos with no activity for a long time. The page shows how old its figures are and warns when they are more than 4 days old.
- The updater depends on the Know More India dataset staying online and keeping its file layout. If it changes, the job fails loudly rather than publishing wrong numbers.
- Credit required by the licence: "Know More India, from National Judicial Data Grid data". It is already on the page.
- Government Parliament tables are kept in `official_snapshots` and shown in the sources table for comparison.
- To add or correct a figure by hand, edit `data/pendency.json` and run `python3 tools/validate_pendency.py`.
