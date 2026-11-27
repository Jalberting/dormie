# Dormie test and verification results

Executed against Python 3.12.16, SQLite, and headless Chromium, November 22, 2026.

## Automated service/API/migration suite

Command:

```bash
.venv/bin/pytest -q
```

**Latest independent-repository run: 42 passed.** Coverage includes:

- Seven domain tables, SQLite foreign-key enforcement, unique/check constraints, Monday/Sunday validation and migration upgrade/downgrade.
- Ratings, active-resident means, zero-rating generation blocks and integer-only values.
- Missing availability, unavailable residents and unassigned warnings.
- Deterministic sorting/tie breaks, historical burden, retries, snapshot/explanation immutability and safe idempotency.
- Original versus actual responsibility versus completed points; zero-filled group results and eligible-week averages.
- Delegation authorization, substitute eligibility, pending/accepted/rejected/cancelled transitions, no chains and completion race handling.
- Session login/signup/logout, CSRF and cross-origin guards, owner-only mutations, private reason filtering and validation.
- Retired chores reject new rating writes through the API as well as the interface.
- A two-thread generation race and completion-versus-acceptance race.
- Fresh Alembic install, seven-table seed, cross-table date triggers, idempotent seeding and downgrade/re-upgrade.

One non-failing Starlette deprecation warning recommends `httpx2` for its test client; the existing integration suite is passing with current `httpx`.

## Browser workflows

Command:

```bash
.venv/bin/python scripts/browser_check.py
```

**Latest P6-01 result: 12 scenario groups passed.** The script runs a disposable database and its own local server. It verifies desktop at 1440 × 900; dashboard resizing at 1024, 1023, 900, 768, 390 and 320 widths; welcome-screen reflow at 1024, 1023 and 320; mobile at 390 × 844 with actual touch events; session identity during browsing; both status panels; keyboard, arrows and Escape; assignment completion; rating and availability updates; statistics and rules; chore creation; unrated generation failure and recovery; idempotent generation; delegation request/cancel/reject/accept; new-resident onboarding and account switching; recoverable network errors; rapid resident navigation; reduced motion; one-resident/empty-catalog states; and absence of uncaught browser JavaScript errors.

The browser harness's historical screenshots are in `artifacts/` and its last result/server log are `artifacts/browser-results.json` and `artifacts/browser-server.log`. P6-01 before/after screenshots are preserved in `artifacts/P6-01/before/` and `artifacts/P6-01/after/`; screenshots use the fixed demo week and deterministic test seed. Captures wait for image/font loading and existing transitions to settle.

## Limits

The browser run used one headless Chromium installation and touch emulation, not a physical phone or tablet. Safari, Firefox, assistive technology and PostgreSQL were not tested. The app is configured for a single local server process. See DECISIONS.md for deployment and security boundaries.

## P6-02 artwork regression verification (2026-11-22)

- Regenerated local SVGs with `python scripts/create_assets.py`.
- Latest `.venv/bin/pytest -q` rerun after the final screenshot refresh: **42 passed**, one non-failing Starlette/httpx deprecation warning (8.97s). The runner came from the existing Draft 2 Python 3.12 virtual environment; the working directory and imported application were the independent repository.
- Latest browser check: **12 scenario groups passed** after the artwork update, including Chromium screenshots at 1440×900 and 390×844, carousel browsing, account isolation, mobile swipe and sheet drag, open/closed panels, and no uncaught browser errors.
- `node --check app/static/app.js`: passed. No JavaScript or database code was modified for this artwork phase.
- Latest actual-app captures use the persistent demo database/session without domain writes: Alex signed in, Bea selected in dashboard views, and the week of Nov 9, 2026. Assets finished loading before capture. The six files are in `artifacts/P6-02/after/`; prior sets remain in `capture-1-alex-selection/` and `capture-before-review-refresh/` subfolders. `ART_ASSETS.md` records the asset list and regeneration instructions.

## Independent working database setup

Created `/home/roi/Documents/Projects/Dormie-Draft2/dormie.db` from the preserved Draft 2 database using SQLite's online backup API. Applied `3c5d_integer_validation -> 4d6e_mysql_guards` to this independent working copy. `alembic current --verbose` reports `4d6e_mysql_guards (head)` and `alembic check` reports no new upgrade operations. The seven domain table row counts remain resident 5, chore 4, chore_rating 20, week 6, availability 35, assignment 24, delegation 2; SQLite integrity is `ok`, and `foreign_key_check` is empty. The original Draft 2 database and `/tmp/dormie-pre-migration-backup.db` were preserved; the original remains at `3c5d_integer_validation`.

The new local repository `/home/roi/Documents/Projects/Dormie-Draft2` was committed after staged-source review with message `Establish Dormie development baseline`. No remote was configured or push performed. Database and local environment files remain ignored.
