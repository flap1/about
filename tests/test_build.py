from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from build_site import build, ORIGIN, PAGES


class StaticRelease(unittest.TestCase):
  def setUp(self):
    temp = tempfile.TemporaryDirectory()
    self.addCleanup(temp.cleanup)
    self.output = Path(temp.name) / "release"

  def test_public_release_has_no_tracking_and_exactly_one_owner_tag(self):
    build(self.output)
    for name in ("infra", "tools", ".git", "analytics.js", "analytics.css"):
      self.assertFalse((self.output / name).exists())
    locations = ET.parse(self.output / "sitemap.xml").findall(".//{*}loc")
    self.assertEqual(len(locations), len(PAGES))
    self.assertIn(f"Sitemap: {ORIGIN}/sitemap.xml", (self.output / "robots.txt").read_text())
    for page in PAGES:
      html = (self.output / f"{page}.html").read_text(encoding="utf-8")
      url = ORIGIN + "/" + ("" if page == "index" else page)
      self.assertEqual([loc.text for loc in locations].count(url), 1)
      self.assertEqual(html.count(f'<link rel="canonical" href="{url}">'), 1)
      self.assertNotIn("analytics.js", html)
      self.assertEqual(html.split("</head>")[0].count('name="google-site-verification"'),
                       int(page == "index"))

  def test_configured_release_has_one_tag_per_page_and_one_owner(self):
    build(self.output, "G-TEST123456", "custom_verification")
    for name in ("analytics.js", "analytics.css"):
      self.assertTrue((self.output / name).is_file())
    for page in PAGES:
      html = (self.output / f"{page}.html").read_text(encoding="utf-8")
      self.assertEqual(html.count('data-measurement="G-TEST123456"'), 1)
      self.assertNotIn("googletagmanager.com", html)
      self.assertEqual(html.count('name="google-site-verification"'), int(page == "index"))
      self.assertEqual(html.count('content="custom_verification"'), int(page == "index"))

  def test_rejects_markup_and_stale_builds(self):
    for values in (('G-ABCDEF"><script>', ""), ("", '<meta name="foo">')):
      with self.assertRaises(ValueError):
        build(self.output, *values)
      self.assertFalse(self.output.exists())
    self.output.mkdir()
    with self.assertRaises(FileExistsError):
      build(self.output)
