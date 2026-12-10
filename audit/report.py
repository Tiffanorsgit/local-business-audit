"""One-page PDF report."""
from __future__ import annotations

import datetime as dt
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

GREEN, AMBER, RED = colors.HexColor("#1e9e5a"), colors.HexColor("#e0a100"), colors.HexColor("#d64545")
INK, MUTED = colors.HexColor("#1d2330"), colors.HexColor("#6b7280")


def grade(score: float | None) -> colors.Color:
    if score is None:
        return MUTED
    return GREEN if score >= 80 else AMBER if score >= 50 else RED


def reviews_score(places: dict | None) -> int | None:
    if not places or places.get("rating") is None:
        return None
    rating, count = places["rating"], places.get("reviews", 0)
    return round(min(100, (rating / 5) * 70 + min(count, 200) / 200 * 30))


def seo_score(checks: list[dict]) -> int:
    return round(100 * sum(c["ok"] for c in checks) / len(checks)) if checks else 0


def top_fixes(data: dict, n: int = 4) -> list[str]:
    fixes = []
    ps = data.get("pagespeed")
    if ps and ps["performance"] < 50:
        fixes.append(f"Site loads slowly on mobile (largest content in {ps['lcp']}). Compress images and remove unused apps/plugins.")
    p = data.get("places")
    if p:
        if (p.get("reviews") or 0) < 50:
            fixes.append(f"Only {p.get('reviews', 0)} Google reviews. Ask happy customers with a QR code at the counter and a WhatsApp link after purchase.")
        if p.get("rating") and p["rating"] < 4.2:
            fixes.append(f"Rating is {p['rating']}. Reply to every low review politely and fix the issue they mention.")
        if not p.get("has_hours"):
            fixes.append("Add opening hours to your Google Business Profile.")
        if not p.get("website"):
            fixes.append("Link your website on the Google Business Profile.")
    fixes += [c["fix"] for c in data.get("seo", []) if not c["ok"]]
    return fixes[:n]


def _card(c, x, y, w, h, label, value, color):
    c.setFillColor(colors.HexColor("#f4f6f9"))
    c.roundRect(x, y, w, h, 4 * mm, stroke=0, fill=1)
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(x + w / 2, y + h - 14 * mm, "–" if value is None else str(value))
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 9)
    c.drawCentredString(x + w / 2, y + 5 * mm, label)


def build(data: dict, path: str) -> str:
    W, H = A4
    c = canvas.Canvas(path, pagesize=A4)
    m = 18 * mm
    name = (data.get("places") or {}).get("name") or data.get("name", "Your business")
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(m, H - m - 6 * mm, f"Growth audit: {name}"[:60])
    c.setFont("Helvetica", 9.5)
    c.setFillColor(MUTED)
    sub = " · ".join(x for x in [data.get("url", ""), (data.get("places") or {}).get("address", ""), dt.date.today().strftime("%d %b %Y")] if x)
    c.drawString(m, H - m - 13 * mm, sub[:120])

    ps = data.get("pagespeed") or {}
    cards = [("Mobile speed", ps.get("performance")), ("Google SEO", ps.get("seo")),
             ("On-page basics", seo_score(data.get("seo", [])) if data.get("seo") else None),
             ("Reviews", reviews_score(data.get("places")))]
    cw, ch, gap, top = (W - 2 * m - 3 * 5 * mm) / 4, 30 * mm, 5 * mm, H - m - 50 * mm
    for i, (label, val) in enumerate(cards):
        _card(c, m + i * (cw + gap), top, cw, ch, label, val, grade(val))

    y = top - 12 * mm
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(m, y, "Details")
    c.setFont("Helvetica", 9.5)
    y -= 7 * mm
    p = data.get("places") or {}
    details = []
    if ps:
        details.append(f"Largest content shows in {ps.get('lcp')}; layout shift {ps.get('cls')}; page weight {ps.get('page_weight')}.")
    if p:
        details.append(f"Google rating {p.get('rating', '–')} from {p.get('reviews', 0)} reviews; "
                       f"{'hours listed' if p.get('has_hours') else 'no hours listed'}; "
                       f"{'website linked' if p.get('website') else 'no website linked'}.")
    for line in details:
        c.drawString(m, y, line[:115])
        y -= 6 * mm

    y -= 2 * mm
    for chk in data.get("seo", []):
        c.setFillColor(GREEN if chk["ok"] else RED)
        c.circle(m + 1.5 * mm, y + 1.2 * mm, 1.5 * mm, stroke=0, fill=1)
        c.setFillColor(INK)
        c.drawString(m + 6 * mm, y, chk["check"])
        y -= 5.2 * mm

    y -= 5 * mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(m, y, "Top fixes this month")
    c.setFont("Helvetica", 10)
    y -= 7 * mm
    for i, fix in enumerate(top_fixes(data), 1):
        words, line = fix.split(), ""
        first = True
        for w_ in words:
            if c.stringWidth(line + " " + w_, "Helvetica", 10) > W - 2 * m - 8 * mm:
                c.drawString(m + 5.6 * mm, y, line.strip()) if not first else c.drawString(m, y, f"{i}.   {line.strip()}")
                y, line, first = y - 5.2 * mm, "", False
            line += " " + w_
        c.drawString(m + 5.6 * mm, y, line.strip()) if not first else c.drawString(m, y, f"{i}.   {line.strip()}")
        y -= 7 * mm

    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8.5)
    who = os.getenv("AUDITOR_NAME", "")
    contact = os.getenv("AUDITOR_CONTACT", "")
    c.drawString(m, m, f"Free audit prepared by {who} · {contact}".strip(" ·") if who else "Free growth audit")
    c.drawRightString(W - m, m, "Data: Google PageSpeed Insights, Google Places")
    c.save()
    return path
