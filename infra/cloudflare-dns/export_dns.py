"""Extract public DNS values only. Never write the parent state to disk."""

import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parent
DOMAINS = {"site": "shoichiseto.com", "redirect": "flap1.com"}


def extract(state):
  resources = {
    resource["address"]: resource["values"]
    for resource in state["values"]["root_module"]["resources"]
  }
  result = {}
  for key, zone in DOMAINS.items():
    dist = resources["aws_cloudfront_distribution." + key]
    hosts = {zone, "www." + zone}
    target = dist["domain_name"].rstrip(".").lower()
    if set(dist["aliases"]) != hosts or not re.fullmatch(r"d[a-z0-9]+\.cloudfront\.net", target):
      raise ValueError("Unexpected CloudFront aliases or target for " + zone)
    result[zone] = {host: target for host in hosts}

  if len({records[zone] for zone, records in result.items()}) != 2:
    raise ValueError("Expected separate content and redirect distributions")

  cert = resources["aws_acm_certificate.site"]
  for option in cert["domain_validation_options"]:
    host = option["domain_name"].removeprefix("*.").lower()
    zone = host.removeprefix("www.")
    name = option["resource_record_name"].rstrip(".").lower()
    target = option["resource_record_value"].rstrip(".").lower()
    if (zone not in result or option["resource_record_type"] != "CNAME"
        or not re.fullmatch(r"_[a-z0-9-]+\." + re.escape(host), name)
        or not re.fullmatch(r"_[a-z0-9-]+\.acm-validations\.aws", target)):
      raise ValueError("Unexpected validation record for " + host)
    # ACM shares a validation record between the apex and wildcard SAN.
    if result[zone].setdefault(name, target) != target:
      raise ValueError("Conflicting CNAME values for " + name)

  for zone, records in result.items():
    if len(records) != 4 or {name.split(".", 1)[1] for name in records if name.startswith("_")} != {zone, "www." + zone}:
      raise ValueError("Missing or additional ACM records for " + zone)
  return {"targets": result}


if __name__ == "__main__":
  state_json = subprocess.check_output(
    ["terraform", "show", "-json"], cwd=ROOT.parent
  )
  public = extract(json.loads(state_json))
  (ROOT / "targets.auto.tfvars.json").write_text(
    json.dumps(public, indent=2, sort_keys=True) + "\n", encoding="utf-8"
  )
