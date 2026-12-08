# Study site

Static site for an independent check of "Learning to Reweight Examples for Robust Deep Learning" with a mass-matched fixed-weight control.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `SITE_BASE` sets the base path.
- `npm run check` compares every field in `dist/data.json` back to `claims.json` and the validated results.
- `python3 website/tools/check_export.py <file>`, run from the package folder, checks an exported trial.
