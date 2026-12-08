# How to update the site

The site (<https://wd7512.github.io/longitudinal-opencode-evaluation/>) is the static page in `site/`.
`scripts/build_site_data.py` writes `site/data.json` (never committed) from `evidence/wave-*/` and
`inputs/releases.toml`; the page computes every rate, test and interval from it in the browser
(intervals: 95% percentile bootstrap over whole tasks, 2,000 resamples, fixed seed).

- **New wave:** nothing to do. A push to `main` builds and deploys (`.github/workflows/pages.yml`);
  `evidence/wave-N/` appears in the Data filter. Pull requests run the build, which stops if a version
  is missing from `inputs/releases.toml` or the waves differ in model or variant.
- **Preview:** `uv run --python 3.12 python scripts/build_site_data.py && cd site && python3 -m http.server`,
  then open <http://localhost:8000/>.
- **Changing the page:** check light mode, dark mode and a narrow window. The pastel red (1.x) and orange (2.x) colours (`--s1`, `--s2` in
  `style.css`) passed a colour-blind-separation check on the page's light and dark cards; re-check any new
  colour the same way. Add a cause to `NO_REQUEST_CAUSE` in `app.js` only once it has been checked in the evidence.
- **Setup (once):** Settings → Pages → Source: GitHub Actions.
