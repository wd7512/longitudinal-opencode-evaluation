# How to update the site

The site (<https://wd7512.github.io/longitudinal-opencode-evaluation/>) is the static page in `site/`.
`scripts/build_site_data.py` writes `site/data.json` (never committed) from `evidence/wave-*/` and
`inputs/releases.toml`; the page computes every rate, test and interval from it in the browser
(pass-rate intervals on the chart, cost and time intervals in its hover text: 95% percentile bootstrap over whole tasks, 2,000 resamples, fixed seed).

- **Pooled matched view:** the dashboard combines all waves into one count. Charts and tables use only blocks in which every release reached the model.
  The page links to the full results, which retain and describe the startup failures.
- **New wave:** nothing to do. A push to `main` builds and deploys (`.github/workflows/pages.yml`);
  eligible blocks from `evidence/wave-N/` are included automatically. Pull requests run the build, which stops if a version
  is missing from `inputs/releases.toml` or the waves differ in model or variant.
- **Preview:** `uv run --python 3.12 python scripts/build_site_data.py && cd site && python3 -m http.server`,
  then open <http://localhost:8000/>.
- **Changing the page:** check light mode, dark mode, a narrow window and the keyboard. Keep these
  accessibility properties: the two major lines differ by shape (circle, diamond) as well as colour;
  chart marks have an edge colour (`--e1`, `--e2`) of at least 3:1 against the card; all text is at
  least 4.5:1; the chart's text alternative lists every value; every table has column and row headers. The head to head is a table with one column per chosen release.
  At narrow widths the Pareto plot uses the full card width with a version/value key beneath it.
  When marks are close, their size can shrink, but their coordinates must stay fixed.
- **Setup (once):** Settings → Pages → Source: GitHub Actions.
