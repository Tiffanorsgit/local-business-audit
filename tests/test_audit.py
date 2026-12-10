from audit import report
from audit.seo import check_html

GOOD = """<html><head><title>Best Filter Coffee in Mylapore, Chennai</title>
<meta name="description" content="Fresh filter coffee and tiffin in Mylapore since 1998. Open 6am to 10pm, order on WhatsApp.">
<meta name="viewport" content="width=device-width"><meta property="og:title" content="Kaapi">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "LocalBusiness"}</script></head>
<body><h1>Kaapi Corner</h1><img src="a.jpg" alt="coffee"><a href="https://wa.me/919000000000">WhatsApp</a></body></html>"""


def test_good_page_passes():
    res = {c["check"]: c["ok"] for c in check_html(GOOD, "https://kaapi.example")}
    assert all(res.values()), res


def test_bad_page_fails_with_fixes():
    res = check_html("<html><body><h1>a</h1><h1>b</h1><img src=x></body></html>", "http://x")
    failed = [c for c in res if not c["ok"]]
    assert len(failed) >= 7 and all(c["fix"] for c in failed)


def test_scores_and_fixes():
    data = {"places": {"name": "Kaapi", "rating": 3.9, "reviews": 12, "has_hours": False, "website": ""},
            "pagespeed": {"performance": 31, "seo": 82, "accessibility": 70, "lcp": "6.1 s", "cls": "0.2", "page_weight": "4 MB"},
            "seo": check_html(GOOD, "https://k.example")}
    assert report.reviews_score(data["places"]) < 60
    fixes = report.top_fixes(data)
    assert fixes[0].startswith("Site loads slowly") and len(fixes) == 4


def test_pdf_is_written(tmp_path):
    data = {"name": "Test Shop", "places": {"name": "Test Shop", "rating": 4.6, "reviews": 230, "has_hours": True,
                                            "website": "https://t.example", "address": "Chennai"},
            "pagespeed": {"performance": 88, "seo": 92, "accessibility": 90, "lcp": "1.9 s", "cls": "0.01", "page_weight": "900 KiB"},
            "seo": check_html(GOOD, "https://t.example"), "url": "https://t.example"}
    out = report.build(data, str(tmp_path / "r.pdf"))
    assert open(out, "rb").read(4) == b"%PDF"
