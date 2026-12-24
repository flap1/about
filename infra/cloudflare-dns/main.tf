# Separate root and state. No AWS provider and no registrar changes.
terraform {
  required_version = ">= 1.10"
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
  }
}

variable "zone_ids" {
  type = map(string)
  validation {
    condition = (
      toset(keys(var.zone_ids)) == toset(["shoichiseto.com", "flap1.com"]) &&
      length(distinct(values(var.zone_ids))) == 2 &&
      alltrue([for id in values(var.zone_ids) : can(regex("^[0-9a-f]{32}$", id))])
    )
    error_message = "Provide the two distinct Cloudflare zone IDs."
  }
}

variable "targets" {
  description = "Generated from the existing site state by export_dns.py."
  type        = map(map(string))
  validation {
    condition = (
      toset(keys(var.targets)) == toset(["shoichiseto.com", "flap1.com"]) &&
      alltrue([for zone, records in var.targets :
        length(records) == 4 &&
        try(records[zone] == records["www.${zone}"], false) &&
        alltrue([for name, target in records :
          contains([zone, "www.${zone}"], name) ?
          can(regex("^d[a-z0-9]+\\.cloudfront\\.net$", target)) :
          (startswith(name, "_") && endswith(name, ".${zone}") && endswith(target, ".acm-validations.aws"))
        ])
      ])
    )
    error_message = "Expected two CloudFront aliases and two ACM validation records per zone."
  }
}

data "cloudflare_zone" "site" {
  for_each = var.zone_ids
  zone_id  = each.value
  lifecycle {
    postcondition {
      condition     = self.name == each.key
      error_message = "Cloudflare zone ID does not match the intended domain."
    }
  }
}

resource "cloudflare_dns_record" "site" {
  for_each = merge([for zone, records in var.targets : {
    for name, target in records : name => { zone = zone, target = target }
  }]...)

  zone_id = data.cloudflare_zone.site[each.value.zone].id
  name    = each.key
  type    = "CNAME"
  content = each.value.target
  ttl     = 300
  proxied = false

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_dns_record" "search_console" {
  zone_id = data.cloudflare_zone.site["shoichiseto.com"].id
  name    = "shoichiseto.com"
  type    = "TXT"
  content = "\"google-site-verification=YdV98T0Tx67oRcAS2BY92umVHamaDaI5hb7EcGCJ_Mk\""
  ttl     = 300
  proxied = false

  lifecycle {
    prevent_destroy = true
  }
}

output "nameservers" {
  value = { for name, zone in data.cloudflare_zone.site : name => zone.name_servers }
}
