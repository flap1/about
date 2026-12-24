# shoichiseto.com

Open `index.html` for a local preview. Build a release before publishing.

## Structure

- `index.html` / `research.html` / `work.html` / `notes.html` / `about.html` / `hobbies.html`
- `style.css`, `script.js` (language toggle, Tokyo clock, email copy)
- `assets/` — images and SVGs
- `tools/make_portable.py` — bundles the site into a single HTML file (`README.md` / `tools/` / `tests/` are excluded from deploys)

## Deploy

`shoichiseto.com` is canonical. `flap1.com` 301-redirects to it. The site runs on S3 and CloudFront, managed from `infra/`. URLs are extensionless, such as `/about`.

Use Python 3.10+ to stage only public assets, canonical links, robots.txt and sitemap.xml. Pick a fresh output directory for every build. Review the staged files and the AWS profile before publishing.

```sh
GA4_MEASUREMENT_ID=G-NBGD589MT6 python tools/build_site.py --output dist/release
aws s3 sync dist/release "s3://<content_bucket_name>" --profile flap1
aws cloudfront create-invalidation --distribution-id "<cloudfront_distribution_id>" --paths "/*" --profile flap1
```

Get the bucket name and distribution ID with `terraform -chdir=infra output`.

The measurement ID belongs to the dedicated shoichiseto.com web stream. Keep the GitLab site separate. For a tracking-free release, omit the environment variable. For Cloudflare previews, follow [the deployment guide](docs/deploy.md). DNS migration has a [separate procedure](infra/cloudflare-dns/README.md).

## Editing

Copy lives in each HTML file's `data-en` / `data-ja` attributes. Colors are CSS variables at the top of `style.css`. If the inline bootstrap script changes, recompute its CSP hash (`infra/main.tf`).

## Optional measurement

The homepage contains the public Search Console verification tag for the URL-prefix property `https://shoichiseto.com/`. Keep it in place after verification. Set `GOOGLE_SITE_VERIFICATION` to override its content in the staged homepage. Submit `https://shoichiseto.com/sitemap.xml` after publishing.

By default only the language preference is stored locally. To enable GA4, set `enable_ga4 = true` in the Terraform inputs and review the CloudFront response policy change before applying it. Set `GA4_MEASUREMENT_ID` to the public stream ID (G-…) when building the release. With either setting absent, analytics cannot collect page views. Never put OAuth credentials in the site.

On the canonical HTTPS host, the configured release offers a bilingual opt-in. The Google tag is loaded once per page only after acceptance. Visitors can change this choice via Cookies in the footer. The portable preview and localhost never load the tag. Verify a single page view per navigation in GA4 Realtime after accepting. Check that declining on a fresh visit makes no requests to Google.
