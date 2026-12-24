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

locals {
  # Public validation records kept until the legacy certificate is retired.
  acm = {
    "_16136715bad0e4faae44dea3989b9acd.flap1.com"           = { zone = "flap1.com", target = "_826ee5ba33aff84460f683a5f6b47e03.jkddzztszm.acm-validations.aws" }
    "_b25cc822203301b189127e11beec0cd8.www.flap1.com"       = { zone = "flap1.com", target = "_0b005c2afda26276a957f53e0801f148.wzccmgtwzk.acm-validations.aws" }
    "_a2294f6bd98c5ab7d5136e1b765e2785.shoichiseto.com"     = { zone = "shoichiseto.com", target = "_5d42ab484148d053ac416ef1581e29b1.wzccmgtwzk.acm-validations.aws" }
    "_a485796ea7e13ecf532a2c78591cba75.www.shoichiseto.com" = { zone = "shoichiseto.com", target = "_b1fb1b2abefdd52917f32223b02ce26f.wzccmgtwzk.acm-validations.aws" }
  }
  hosts = merge([for zone in keys(var.zone_ids) : {
    for name in [zone, "www.${zone}"] : name => { zone = zone, target = "192.0.2.0" }
  }]...)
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
  for_each = merge(local.hosts, local.acm)

  zone_id = data.cloudflare_zone.site[each.value.zone].id
  name    = each.key
  type    = contains(keys(local.hosts), each.key) ? "A" : "CNAME"
  content = each.value.target
  ttl     = contains(keys(local.hosts), each.key) ? 1 : 300
  proxied = contains(keys(local.hosts), each.key)
  comment = contains(keys(local.hosts), each.key) ? "Workers route - no origin" : "cf-proxied:false"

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
