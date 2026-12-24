# shoichiseto.com

Open `index.html` for a local preview. Build a release before publishing.

## Structure

- `index.html` / `research.html` / `work.html` / `notes.html` / `about.html` / `hobbies.html`
- `style.css`, `script.js` (language toggle, Tokyo clock, email copy)
- `assets/` — images and SVGs
- `tools/make_portable.py` — bundles the site into a single HTML file (`README.md` / `tools/` / `tests/` are excluded from deploys)

## Deploy

Cloudflare Workers Static Assets serves `shoichiseto.com`. A separate Worker permanently redirects the other three hostnames to the canonical site, preserving paths and queries. See the [release guide](docs/deploy.md) for production and preview builds and [DNS configuration](infra/cloudflare-dns/README.md) for the four proxied names.

The parent AWS Terraform root is retained for retirement of the legacy deployment. Do not apply it to publish the site.

## Editing

Copy lives in each HTML file's `data-en` / `data-ja` attributes. Colors are CSS variables at the top of `style.css`. If the inline bootstrap script changes, recompute its CSP hash (`cloudflare/build.py`).

## Optional measurement

The homepage contains the public Search Console verification tag for the URL-prefix property `https://shoichiseto.com/`. Keep it in place after verification. Set `GOOGLE_SITE_VERIFICATION` to override its content in the staged homepage. Submit `https://shoichiseto.com/sitemap.xml` after publishing.

By default only the language preference is stored locally. To enable GA4, set `GA4_MEASUREMENT_ID` to the public stream ID (G-…) when building the release. Without this setting, analytics cannot collect page views. Never put OAuth credentials in the site.

On the canonical HTTPS host, the configured release offers a bilingual opt-in. The Google tag is loaded once per page only after acceptance. Visitors can change this choice via Cookies in the footer. The portable preview and localhost never load the tag. Verify a single page view per navigation in GA4 Realtime after accepting. Check that declining on a fresh visit makes no requests to Google.
