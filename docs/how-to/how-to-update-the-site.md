# How to update the site

The site (<https://wd7512.github.io/longitudinal-opencode-evaluation/>) is one static page in `site/`
that charts every committed wave. It holds no results of its own: `site/data.json` is built from
`evidence/wave-*/` and `inputs/releases.toml` on every build and is never committed.

## When a wave is committed

Nothing to do. A push to `main` runs `.github/workflows/pages.yml`, which builds `site/data.json`
with `scripts/build_site_data.py` and deploys `site/`. A new `evidence/wave-N/` folder appears as a
new "Wave N" filter. Pull requests run the build too, so a broken bundle fails the check before merge.

The build stops if:

- a trial's version is not in `inputs/releases.toml` (add the release there first), or
- two waves differ in model or variant (`inputs/studies/<wave>/study.toml`); pooling them would
  mix models.

## Preview locally

```sh
uv run --python 3.12 python scripts/build_site_data.py
cd site && python3 -m http.server 8000
```

Then open <http://localhost:8000/>. The page fetches `data.json`, so opening `index.html` as a file
does not work.

## Changing the page

- The chart, tables and filters are in `site/app.js`; colours and layout in `site/style.css`. No
  build step and no external scripts.
- Check the page in light and dark mode and at a narrow width before merging.
- The 1.x and 2.x colours are a validated colour-blind-safe pair. If a third major line is added,
  give it the next colour in the same palette (`#00b894` light, `#00a888` dark) rather than a new hue.
- A no-request cause shown under the chart is keyed by version in `NO_REQUEST_CAUSE` in `app.js`;
  add one only when the cause has been checked in the evidence.

## Setup (done once)

GitHub Pages is set to deploy from GitHub Actions (repository Settings → Pages → Source:
GitHub Actions).
