# Optional DNS migration

This independent Terraform root stages eight DNS-only Cloudflare CNAMEs and the Search Console TXT record. It has no AWS provider and does not change delegation, DNSSEC, billing, or the parent Terraform state. Cloudflare Free covers DNS. Domain registration and other AWS usage are separate. Use Terraform 1.10+ and Python 3.10+.

## Search Console record

The parent search-console.tf adopts an existing Route 53 TXT record. Review the parent plan for one import and no mutation of this record. If other apex TXT values exist, include them in the parent record set before applying. The Cloudflare copy is a separate TXT alongside the flattened apex CNAME. If zone onboarding copied it, import the existing record into cloudflare_dns_record.search_console using its zone ID and record ID. Never add a duplicate. Keep both copies during migration.

## Prepare without switching traffic

1. Save the current registrar NS and DS settings, Route 53 record sets and zone IDs for both domains. Compare the live records with the parent state. Account for every additional TXT, MX, CAA or other record, including any additional Search Console verification. Add these separately before cutover. Never copy the old apex NS or SOA. If DNSSEC is enabled, coordinate DS removal and wait out its TTL before changing nameservers, or use a verified multi-signer migration.
2. In the intended Cloudflare account, add both domains as Free zones. Keep registrar nameservers unchanged. Check auto-imported records. Remove conflicting imported IPs only on the new, undelegated zones, and import existing matching records into this Terraform state when appropriate. Keep CNAME flattening at the apex only to preserve the public ACM validation CNAMEs. Keep all records DNS-only.
3. Run these commands from this directory on a trusted machine with an initialized parent backend and the correct AWS profile. The export reads the entire sensitive state in memory and writes only public DNS targets. Never publish the Terraform directory or run a site sync from the repo root. Use an encrypted, backed-up workspace for this separate local state.

```sh
export AWS_PROFILE=flap1
python export_dns.py
python -m unittest test_export
terraform init
terraform validate
terraform test
```

4. Inspect `targets.auto.tfvars.json`. Each apex and www must point to its own CloudFront distribution. Check both ACM CNAMEs per domain against the active certificate. The wildcard and apex share a record. Provide a scoped Cloudflare token using `CLOUDFLARE_API_TOKEN` with zone read and DNS edit for these zones. Put the two zone IDs in ignored `terraform.tfvars` using `zone_ids = { "flap1.com" = "...", "shoichiseto.com" = "..." }`.
5. Review `terraform plan -out=tfplan`. Expect eight CNAME additions and one shoichiseto.com apex TXT addition on empty zones, with no other changes. Only apply an approved plan using `terraform apply tfplan`. Save `terraform output nameservers`. A pending zone may not answer before activation. Verify its configured records in the dashboard and query the assigned nameservers directly when available.

## Switch one domain at a time

Start with flap1.com. Change its NS at the registrar, keep Route 53 fully intact, and wait for Cloudflare to activate. Check delegation, A and AAAA resolution, each validation CNAME, and the shoichiseto.com verification TXT from multiple resolvers. Verify HTTPS on both apex and www with normal certificate validation. Check the redirect preserves the path and query. Only after successful checks repeat for shoichiseto.com. Check the homepage and extensionless pages, for example /research. Repeat after the prior delegation TTL has elapsed. Re-enable DNSSEC with Cloudflare's DS if applicable after successful migration.

```sh
dig +trace flap1.com NS
dig +trace shoichiseto.com NS
dig +short shoichiseto.com TXT
curl -I 'https://flap1.com/research?check=1'
curl -I 'https://www.flap1.com/research?check=1'
curl -I https://shoichiseto.com/research
curl -I https://www.shoichiseto.com/research
```

## Rollback and later cleanup

If checks fail, restore saved registrar nameservers for the affected domain. Ensure any DS matches the restored signer or is absent before the switch. Keep both services operating while caches expire. Never use Terraform destroy for rollback.

Route 53 still bills until the old hosted zones are removed. That is a separate migration after both delegations are stable for at least the old NS TTL (observed 172800 seconds) and all DNS and HTTPS checks pass. Before retiring those zones, remove the parent search-console.tf import and resource alongside the old zone, and update the parent certificate validation dependency, nameserver outputs, zone mappings and moved blocks. Preserve ACM validation on Cloudflare and update it on any future certificate replacement. Review the parent plan to ensure only the old DNS records and zones are removed, with no replacement of ACM, S3, or CloudFront. The S3 bucket named flap1.com holds the canonical site's content.
