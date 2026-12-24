# DNS for Workers

This standalone Terraform root manages DNS for two existing Cloudflare zones. The four proxied A records use Cloudflare's reserved placeholder `192.0.2.0` and automatic TTL. Requests must match a Worker route. Keep `shoichiseto.com/*` on the site Worker and all three aliases on the redirect Worker. A missing route can cause an outage because no origin server serves the placeholder.

The canonical apex also has a Search Console TXT record. Four DNS-only ACM validation CNAMEs preserve certificate renewal during the transition. Their public values are explicit so this root needs no AWS access or parent Terraform state. After the legacy certificate is retired, remove the validation records in a separate reviewed change. Keep the Google TXT record.

## Validate locally

Use Terraform 1.10 or later. The tests use a mock Cloudflare provider.

```sh
terraform init -backend=false -lockfile=readonly
terraform validate
terraform test
```

## Adopt the existing records

1. Confirm the registrar delegates both domains to the intended Cloudflare account. Confirm both zones and Universal SSL certificates are active and all four routes are deployed. Compare the live DNS records against this directory. Back up the zones and use an encrypted, backed-up workspace for local state.
2. Supply a scoped Cloudflare token via `CLOUDFLARE_API_TOKEN` with zone read and DNS permissions limited to these zones. Set `zone_ids = { "flap1.com" = "...", "shoichiseto.com" = "..." }` in ignored `terraform.tfvars`. The old `targets.auto.tfvars.json` is obsolete. Archive it outside automatic variable discovery. The configuration no longer accepts target overrides.
3. Check `terraform state list` for existing bindings. Import missing records by their current Cloudflare record IDs. For example, substitute the applicable zone and record IDs in these commands. Use the full DNS name as the key for each of the four A records and four validation CNAMEs.

```sh
terraform import 'cloudflare_dns_record.site["flap1.com"]' '<zone_id>/<record_id>'
terraform import cloudflare_dns_record.search_console '<zone_id>/<record_id>'
terraform plan
```

4. Expect no changes after adoption. Investigate any drift before applying. Never run the old CloudFront export or use a stale saved plan. Never deploy this directory as site content.

## Verify

Inspect the proxied record values in the dashboard. Public DNS returns Cloudflare edge addresses. Check both nameservers and public resolvers. Confirm HTTPS 200 on the canonical page and a single 301 preserving the path and query on all aliases.

```sh
dig +short flap1.com NS
dig +short shoichiseto.com NS
dig +short shoichiseto.com TXT
curl -I 'https://shoichiseto.com/research?check=1'
curl -I 'https://flap1.com/research?check=1'
curl -I 'https://www.flap1.com/research?check=1'
curl -I 'https://www.shoichiseto.com/research?check=1'
```

Retain the prior DNS service through the old delegation TTL (172800 seconds) and verification window. For a Worker regression, roll back the affected Worker to a known good version. Keep the proxy and route enabled.
