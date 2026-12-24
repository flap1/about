# Adopt the existing public verification record without overwriting other TXT values.
import {
  to = aws_route53_record.search_console
  id = "Z08318672F67BUZFC8V45_shoichiseto.com_TXT"
}

resource "aws_route53_record" "search_console" {
  zone_id = aws_route53_zone.primary.zone_id
  name    = var.primary_domain
  type    = "TXT"
  ttl     = 300
  records = ["google-site-verification=YdV98T0Tx67oRcAS2BY92umVHamaDaI5hb7EcGCJ_Mk"]
}
