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
