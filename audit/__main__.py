"""python -m audit "Business name, City" [--url https://site] [--out report.pdf]"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from . import pagespeed, places, report, seo  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", help='e.g. "Sri Krishna Sweets, T Nagar, Chennai"')
    ap.add_argument("--url", help="website, if not on Google Maps")
    ap.add_argument("--out")
    a = ap.parse_args()

    data: dict = {"name": a.query}
    try:
        data["places"] = places.lookup(a.query)
    except Exception as exc:
        print(f"Places lookup skipped: {exc}")
    url = a.url or (data.get("places") or {}).get("website")
    if url:
        data["url"] = url
        try:
            data["pagespeed"] = pagespeed.run(url)
        except Exception as exc:
            print(f"PageSpeed skipped: {exc}")
        try:
            data["seo"] = seo.check_site(url)
        except Exception as exc:
            print(f"SEO check skipped: {exc}")
    Path("output").mkdir(exist_ok=True)
    out = a.out or f"output/audit-{re.sub(r'[^a-z0-9]+', '-', a.query.lower()).strip('-')[:40]}.pdf"
    print("Saved", report.build(data, out))


if __name__ == "__main__":
    main()
