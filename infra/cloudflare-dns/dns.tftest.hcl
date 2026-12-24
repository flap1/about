mock_provider "cloudflare" {}

override_data {
  target = data.cloudflare_zone.site["flap1.com"]
  values = { name = "flap1.com", id = "11111111111111111111111111111111" }
}
override_data {
  target = data.cloudflare_zone.site["shoichiseto.com"]
  values = { name = "shoichiseto.com", id = "22222222222222222222222222222222" }
}

variables {
  zone_ids = {
    "flap1.com"       = "11111111111111111111111111111111"
    "shoichiseto.com" = "22222222222222222222222222222222"
  }
  targets = {
    for zone, target in { "flap1.com" = "d1.cloudfront.net", "shoichiseto.com" = "d2.cloudfront.net" } :
    zone => {
      (zone)              = target
      "www.${zone}"       = target
      "_test.${zone}"     = "_one.acm-validations.aws"
      "_test.www.${zone}" = "_two.acm-validations.aws"
    }
  }
}

run "dns_only" {
  command = plan
  assert {
    condition = (
      cloudflare_dns_record.search_console.name == "shoichiseto.com" &&
      cloudflare_dns_record.search_console.zone_id == var.zone_ids["shoichiseto.com"] &&
      cloudflare_dns_record.search_console.type == "TXT" &&
      cloudflare_dns_record.search_console.ttl == 300 &&
      !cloudflare_dns_record.search_console.proxied &&
      strcontains(file("${path.module}/../search-console.tf"), cloudflare_dns_record.search_console.content)
    )
    error_message = "Search Console must keep its Route 53 verification value on the canonical apex."
  }
  assert {
    condition = length(cloudflare_dns_record.site) == 8 && alltrue([
      for record in cloudflare_dns_record.site : !record.proxied && record.type == "CNAME"
    ])
    error_message = "Unexpected record count, record type or proxy state"
  }
}

run "reject_missing_domains" {
  command = plan
  variables {
    targets = {}
  }
  expect_failures = [var.targets]
}
