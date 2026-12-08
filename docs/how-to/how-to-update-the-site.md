# How to update the site

The site (<https://wd7512.github.io/longitudinal-opencode-evaluation/>) is the static page in `site/`.
`scripts/build_site_data.py` writes `site/data.json` (never committed) from `evidence/wave-*/` and
`inputs/releases.toml`; the page computes every rate, interval and test from it in the browser.

- **New wave:** nothing to do. A push to `main` builds and deploys (`.github/workflows/pages.yml`);
  `evidence/wave-N/` appears in the Data filter. Pull requests run the build, which stops if a version
  is missing from `inputs/releases.toml` or the waves differ in model or variant.
- **Preview:** `uv run --python 3.12 python scripts/build_site_data.py && cd site && python3 -m http.server`,
  then open <http://localhost:8000/>.
- **Changing the page:** check light mode, dark mode and a narrow window. The 1.x/2.x colours are a
  validated colour-blind-safe pair; a third major line takes `#00b894` (dark `#00a888`). Add a cause
  to `NO_REQUEST_CAUSE` in `app.js` only once it has been checked in the evidence.
- **Setup (once):** Settings → Pages → Source: GitHub Actions.
