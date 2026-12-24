import unittest

from export_dns import DOMAINS, extract


class ExportTest(unittest.TestCase):
  def setUp(self):
    self.options = []
    resources = [{
      "address": "aws_acm_certificate.site",
      "values": {"domain_validation_options": self.options},
    }]
    self.state = {"values": {"root_module": {"resources": resources}}}
    for key, zone in DOMAINS.items():
      hosts = [zone, "www." + zone]
      resources.append({
        "address": "aws_cloudfront_distribution." + key,
        "values": {"aliases": hosts, "domain_name": "d" + key + ".cloudfront.net"},
      })
      for host in hosts:
        self.options.append({
          "domain_name": host,
          "resource_record_name": "_test." + host + ".",
          "resource_record_type": "CNAME",
          "resource_record_value": "_x.acm-validations.aws.",
        })
    self.options.append(dict(self.options[0], domain_name="*.shoichiseto.com"))

  def test_wildcard_deduplication(self):
    targets = extract(self.state)["targets"]
    self.assertEqual(sum(map(len, targets.values())), 8)
    self.assertEqual(targets["flap1.com"]["www.flap1.com"], "dredirect.cloudfront.net")
    self.assertEqual(targets["shoichiseto.com"]["shoichiseto.com"], "dsite.cloudfront.net")

  def test_conflicting_wildcard(self):
    self.options[-1]["resource_record_value"] = "_other.acm-validations.aws."
    with self.assertRaises(ValueError):
      extract(self.state)

  def test_missing_www(self):
    self.options.pop(1)
    with self.assertRaises(ValueError):
      extract(self.state)

  def test_swapped_distribution(self):
    self.state["values"]["root_module"]["resources"][1]["values"]["aliases"] = ["flap1.com"]
    with self.assertRaises(ValueError):
      extract(self.state)
