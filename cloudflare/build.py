"""Prepare static assets for the isolated Workers site."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
from build_site import build


def stage(output, measurement="", verification=""):
  build(output, measurement, verification)
  policy = [
    "default-src 'self'",
    "script-src 'self' 'sha256-/x7W7R75k8Roq0WaVRQX9blP4OufE5xbAdzklGxsgpw='" +
    (" https://www.googletagmanager.com" if measurement else ""),
    "style-src 'self'",
    "img-src 'self'" +
    (" https://*.google-analytics.com https://*.googletagmanager.com" if measurement else ""),
    "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'", "object-src 'none'"
  ]
  if measurement:
    policy.append("connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com")
  (output / "_headers").write_text(
    "/*\n"
    "  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload\n"
    "  X-Content-Type-Options: nosniff\n"
    "  X-Frame-Options: DENY\n"
    "  Referrer-Policy: strict-origin-when-cross-origin\n"
    f"  Content-Security-Policy: {'; '.join(policy)}\n"
    "https://:preview.:account.workers.dev/*\n"
    "  X-Robots-Tag: noindex\n",
    encoding="utf-8", newline="\n")
  (output / "404.html").write_text(
    '<!doctype html><html lang="en"><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>Page not found | Shoichi Seto</title>'
    '<h1>Page not found</h1><a href="/">Shoichi Seto</a></html>\n',
    encoding="utf-8", newline="\n")


if __name__ == "__main__":
  stage(ROOT / "dist" / "cloudflare", os.getenv("GA4_MEASUREMENT_ID", ""),
        os.getenv("GOOGLE_SITE_VERIFICATION", ""))
