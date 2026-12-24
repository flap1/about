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
}

run "originless_workers" {
  command = plan
  assert {
    condition = alltrue([
      for host in ["flap1.com", "www.flap1.com", "shoichiseto.com", "www.shoichiseto.com"] :
      cloudflare_dns_record.site[host].type == "A" &&
      cloudflare_dns_record.site[host].content == "192.0.2.0" &&
      cloudflare_dns_record.site[host].proxied &&
      cloudflare_dns_record.site[host].ttl == 1 &&
      cloudflare_dns_record.site[host].zone_id == var.zone_ids[trimprefix(host, "www.")] &&
      cloudflare_dns_record.site[host].comment == "Workers route - no origin"
    ])
    error_message = "All four hosts must use a proxied placeholder with automatic TTL."
  }
  assert {
    condition = length(cloudflare_dns_record.site) == 8 && alltrue([
      for name, record in cloudflare_dns_record.site :
      !record.proxied && record.type == "CNAME" && record.ttl == 300 &&
      record.comment == "cf-proxied:false" && endswith(record.content, ".acm-validations.aws")
      if startswith(name, "_")
    ])
    error_message = "Keep four DNS-only certificate validation CNAMEs during overlap."
  }
  assert {
    condition = (
      cloudflare_dns_record.search_console.name == "shoichiseto.com" &&
      cloudflare_dns_record.search_console.zone_id == var.zone_ids["shoichiseto.com"] &&
      cloudflare_dns_record.search_console.type == "TXT" &&
      cloudflare_dns_record.search_console.ttl == 300 &&
      !cloudflare_dns_record.search_console.proxied &&
      cloudflare_dns_record.search_console.content == "\"google-site-verification=YdV98T0Tx67oRcAS2BY92umVHamaDaI5hb7EcGCJ_Mk\""
    )
    error_message = "Keep the Search Console verification token on the canonical apex."
  }
}

run "reject_missing_domains" {
  command = plan
  variables {
    zone_ids = {}
  }
  expect_failures = [var.zone_ids]
}
