import base64
import hashlib
from pathlib import Path
import re
import tempfile
import unittest

from build import stage


class CloudflareBuild(unittest.TestCase):
  def test_public_files_and_policy(self):
    with tempfile.TemporaryDirectory() as temp:
      for measurement in ("", "G-TEST12345"):
        output = Path(temp) / (measurement or "plain")
        stage(output, measurement)
        headers = (output / "_headers").read_text()
        self.assertEqual("googletagmanager.com" in headers, bool(measurement))
        self.assertEqual((output / "analytics.js").exists(), bool(measurement))
        self.assertNotIn("unsafe-inline", headers)
        self.assertTrue((output / "404.html").is_file())
        self.assertTrue((output / "sitemap.xml").is_file())
        self.assertTrue((output / "robots.txt").is_file())
        self.assertFalse((output / "infra").exists())
        self.assertFalse((output / "tools").exists())
        for page in output.glob("*.html"):
          html = page.read_text(encoding="utf-8")
          for script in re.findall(r"<script>(.*?)</script>", html, re.S):
            digest = hashlib.sha256(script.encode()).digest()
            self.assertIn("'sha256-" + base64.b64encode(digest).decode() + "'", headers)
          if page.name != "404.html":
            self.assertEqual("analytics.js" in html, bool(measurement))


if __name__ == "__main__":
  unittest.main()
