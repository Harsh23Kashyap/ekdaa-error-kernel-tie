# website

Static site built with Vite. `npm ci && npm run build` writes dist/ (the build first projects data.json from the validated results). `npm run check` compares dist/data.json back to claims.json and results/. `npm run preview` serves on 127.0.0.1. Set SITE_BASE to the host's base path before building. `tools/check_export.py <export.json> [data.json]` checks a seed-comparison export. Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
