# Site checks and Cloudflare preview

Pull requests to `main` run the Site workflow with read-only repository access.
It tests consent and redirects, builds the default site and a Cloudflare
variant with a dummy measurement ID, then checks both Worker configurations
with Wrangler dry runs. No Cloudflare credentials are provided to this job.

## One-time setup for maintainers

1. Create a dedicated, empty `shoichiseto-preview` Worker in an isolated
   Cloudflare account with a workers.dev subdomain. Enable Version URLs.
   Keep the Worker free of production routes, custom domains, bindings,
   variables and secrets. Version URLs are public unless protected by Access.
2. In GitHub Environments, create `cloudflare-preview`. Restrict deployments
   to the `main` branch and require a trusted reviewer where available.
3. Set the environment variable `CLOUDFLARE_ACCOUNT_ID` to the preview
   account ID. Add `CLOUDFLARE_API_TOKEN` as an environment secret with
   Workers Scripts Write access for that account only. No DNS permissions
   are needed. Keep both values out of repository files.

## Run a preview

Open Actions → Site → Run workflow, choose `main` and enable the preview
checkbox. Leaving it unchecked runs verification only. Once checks pass and
the environment is approved, a clean job rebuilds without Analytics and
uploads a version using `wrangler versions upload`. The CLI receives the
token only during upload. Find the Version URL in the job log. The `review`
alias moves to the latest uploaded preview.

Check the homepage, extensionless paths, missing pages and the noindex
response header. The redirect Worker is tested locally only. This workflow
does not promote versions, change DNS or publish to AWS. If the preview
Worker is missing, finish the one-time setup before retrying.

See [Cloudflare Version URLs](https://developers.cloudflare.com/workers/versions-and-deployments/version-urls/)
for access controls and retention.

## Production

The root Wrangler configuration serves `shoichiseto.com/*`. The redirect
Worker handles `flap1.com/*`, `www.flap1.com/*` and `www.shoichiseto.com/*`.
Each hostname requires a proxied DNS record and an active edge certificate.
The preview job creates a separate route-free configuration and uploads only
the preview version.

From a clean checkout with no existing `dist/cloudflare`, stage the
production site and check both bundles before publishing.

```sh
GA4_MEASUREMENT_ID=G-NBGD589MT6 python3 cloudflare/build.py
npx --yes wrangler@4.177.0 deploy --dry-run --config wrangler.jsonc
npx --yes wrangler@4.177.0 deploy --dry-run --config cloudflare/redirect.jsonc
```

Confirm the personal Cloudflare account and release approval before running
the two deploy commands without `--dry-run`. Verify HTTPS for each host,
query-preserving redirects, the sitemap, and consent behavior on the canonical site.
