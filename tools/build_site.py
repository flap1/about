"""Create a deployable static site without modifying the editable pages."""
import os
from pathlib import Path
import re
import shutil


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://shoichiseto.com"
PAGES = ("index", "research", "work", "notes", "about", "hobbies")


def build(output, measurement="", verification=""):
  if measurement and not re.fullmatch(r"G-[A-Z0-9]{6,20}", measurement):
    raise ValueError("GA4_MEASUREMENT_ID must be a G- measurement ID")
  if verification and not re.fullmatch(r"[a-zA-Z0-9_-]{10,200}", verification):
    raise ValueError("GOOGLE_SITE_VERIFICATION must be the meta tag content only")
  output.mkdir(parents=True, exist_ok=False)
  shutil.copytree(ROOT / "assets", output / "assets")
  for filename in ("script.js", "style.css"):
    shutil.copyfile(ROOT / filename, output / filename)
  if measurement:
    for filename in ("analytics.js", "analytics.css"):
      shutil.copyfile(ROOT / "tools" / filename, output / filename)
  urls = []
  for page in PAGES:
    url = ORIGIN + "/" + ("" if page == "index" else page)
    urls.append(f"  <url><loc>{url}</loc></url>")
    html = (ROOT / f"{page}.html").read_text(encoding="utf-8")
    head = [f'<link rel="canonical" href="{url}">']
    if verification and page == "index":
      html = re.sub(r'<meta name="google-site-verification" content="[^"]+">\n?', "", html)
      head.append(f'<meta name="google-site-verification" content="{verification}">')
    if measurement:
      head.append('<link rel="stylesheet" href="/analytics.css">')
      head.append(f'<script defer src="/analytics.js" data-measurement="{measurement}"></script>')
    if html.count("</head>") != 1:
      raise ValueError(f"Expected one head in {page}")
    html = html.replace("</head>", "\n".join(head) + "\n</head>")
    (output / f"{page}.html").write_text(html, encoding="utf-8", newline="\n")
  sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
             *urls, "</urlset>", ""]
  (output / "sitemap.xml").write_text("\n".join(sitemap), encoding="utf-8", newline="\n")
  (output / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
  import argparse
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("--output", type=Path, default=ROOT / "dist")
  build(parser.parse_args().output, os.getenv("GA4_MEASUREMENT_ID", ""),
        os.getenv("GOOGLE_SITE_VERIFICATION", ""))
