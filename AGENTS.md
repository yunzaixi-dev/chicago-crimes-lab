# AGENTS.md

## Stack and shape
- This repo is a two-part app: Python package in `src/chicago_crimes_lab/` for import/export/API/search, and a Next.js app in `frontend/` for the course delivery UI.
- Real pipeline order is `archive.zip -> PostgreSQL -> reports/*.json,csv -> plots/*.png -> FastAPI -> Next.js`.
- `reports/`, `plots/`, and `analysis/analysis_summary.md` are generated artifacts consumed by the API and frontend; they are gitignored and may legitimately be missing until the pipeline runs.

## Source-of-truth commands
- Prefer `task` targets over guessing commands. Main ones are in `Taskfile.yml`.
- Install deps with `task install`. This uses `uv sync` for Python and `npm --prefix frontend install` for the frontend.
- Start local infra with `task db:up`. This brings up PostgreSQL, pgAdmin, and Meilisearch.
- Run the API with `task api:dev` and the Next app with `task web:dev`.
- `task test` is not a real test suite; it only runs `task typecheck`.
- `task typecheck` means `uv run python -m compileall src scripts` plus `npm --prefix frontend run typecheck`.
- `task build` runs `task typecheck` first, then `npm --prefix frontend run build`.

## Data and analysis gotchas
- Importing data with `task data:import` / `scripts/import_data.py` truncates the target table before reloading. Do not run it casually on a populated database.
- The importer expects a zip archive containing a CSV; default path is `./archive.zip` from `CHICAGO_CRIMES_DATA_ARCHIVE`.
- Refresh analysis outputs with `task analysis:refresh`. This regenerates exported results and plots from `sql/`.
- Rebuild search only with `task search:index` or `task analysis:refresh:with-index`; `/api/v1/search` depends on Meilisearch being up and indexed.

## Runtime wiring
- Default local ports are API `8100`, web `3001`, Meilisearch `7700`, pgAdmin `5050`.
- API settings are centralized in `src/chicago_crimes_lab/config.py` and read from `CHICAGO_CRIMES_*` env vars in `.env`.
- Frontend API base URL comes from `NEXT_PUBLIC_CHICAGO_CRIMES_API_BASE_URL`; fallback is `http://127.0.0.1:8100`.
- The frontend search page calls `/api/v1/search`; if Meilisearch is not indexed, the page still loads but search results will be empty.

## Frontend-specific quirks
- The Next app uses `distDir: '.next-build'` and `output: 'standalone'` in `frontend/next.config.mjs`; do not assume standard `.next` output paths.
- Production start is `npm --prefix frontend run start`, which serves `frontend/.next-build/standalone/server.js`; build first.
- Home and explore pages fetch analysis lists and then fetch every analysis detail server-side, so missing API/artifacts show up as partial content rather than build errors.

## Files worth checking before edits
- `Taskfile.yml`: canonical dev/build/refresh commands.
- `src/chicago_crimes_lab/config.py`: env names, default paths, ports.
- `src/chicago_crimes_lab/api/app.py`: API surface and plot asset route.
- `src/chicago_crimes_lab/service/`: artifact readers and search indexing.
- `frontend/lib/api.ts`: frontend fetch behavior and API URL normalization.
