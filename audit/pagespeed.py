from __future__ import annotations

import os

import requests

URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def run(site: str, strategy: str = "mobile") -> dict:
    params = [("url", site), ("strategy", strategy), ("category", "performance"), ("category", "seo"),
              ("category", "accessibility")]
    if os.getenv("GOOGLE_API_KEY"):
        params.append(("key", os.environ["GOOGLE_API_KEY"]))
    r = requests.get(URL, params=params, timeout=120)
    r.raise_for_status()
    lh = r.json()["lighthouseResult"]
    audits = lh["audits"]

    def metric(key):
        return audits.get(key, {}).get("displayValue", "n/a")

    return {
        "performance": round(lh["categories"]["performance"]["score"] * 100),
        "seo": round(lh["categories"]["seo"]["score"] * 100),
        "accessibility": round(lh["categories"]["accessibility"]["score"] * 100),
        "lcp": metric("largest-contentful-paint"),
        "cls": metric("cumulative-layout-shift"),
        "tbt": metric("total-blocking-time"),
        "page_weight": metric("total-byte-weight"),
    }
