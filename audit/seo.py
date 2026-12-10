"""Basic on-page SEO checks a small business can act on."""
from __future__ import annotations

from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

UA = {"User-Agent": "Mozilla/5.0 (compatible; growth-audit/1.0)"}


def check_html(html: str, url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": "description"})
    desc = meta.get("content", "").strip() if meta else ""
    h1s = soup.find_all("h1")
    imgs = soup.find_all("img")
    no_alt = [i for i in imgs if not i.get("alt")]
    checks = [
        ("HTTPS", url.startswith("https://"), "Move the site to HTTPS; browsers flag HTTP sites as not secure."),
        ("Page title", 10 <= len(title) <= 65, f"Write a 10–65 character title with your service and city (now {len(title)} chars)."),
        ("Meta description", 50 <= len(desc) <= 160, "Add a 50–160 character description; it is the text shown on Google."),
        ("One H1 heading", len(h1s) == 1, f"Use exactly one main heading (found {len(h1s)})."),
        ("Mobile viewport", bool(soup.find("meta", attrs={"name": "viewport"})), "Add a viewport tag so the site works on phones."),
        ("Image alt text", not imgs or len(no_alt) / len(imgs) <= 0.2, f"{len(no_alt)} of {len(imgs)} images have no alt text."),
        ("Local business schema", "LocalBusiness" in html or '"@type": "Store"' in html or "Restaurant" in html and "schema.org" in html,
         "Add LocalBusiness structured data (name, address, phone, hours)."),
        ("Social preview (Open Graph)", bool(soup.find("meta", attrs={"property": "og:title"})), "Add og:title / og:image so links look good on WhatsApp."),
        ("Click-to-call / WhatsApp", bool(soup.select('a[href^="tel:"], a[href*="wa.me"], a[href*="api.whatsapp.com"]')),
         "Add a tap-to-call or WhatsApp button; most local customers are on mobile."),
    ]
    return [{"check": n, "ok": bool(ok), "fix": fix} for n, ok, fix in checks]


def check_site(url: str) -> list[dict]:
    if not url.startswith("http"):
        url = "https://" + url
    r = requests.get(url, headers=UA, timeout=30, allow_redirects=True)
    results = check_html(r.text, r.url)
    for path, name in (("/robots.txt", "robots.txt"), ("/sitemap.xml", "XML sitemap")):
        try:
            ok = requests.get(urljoin(r.url, path), headers=UA, timeout=15).status_code == 200
        except requests.RequestException:
            ok = False
        results.append({"check": name, "ok": ok, "fix": f"Add {name} so Google can crawl every page."})
    return results
