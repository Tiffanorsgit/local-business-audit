# Local Business Growth Audit Tool

Checks a local business's **website speed**, **basic SEO** and **Google reviews**, and creates a **one-page PDF report** with the top fixes. I use it as a free, value-first opener when reaching out to local businesses: the report is useful whether or not they reply.

[See a sample report (PDF)](samples/sample-report.pdf)

```
"Business name, area, city" ─► Google Places API (New): rating, review count, hours, website, phone
                             ─► PageSpeed Insights (mobile): performance, SEO, accessibility, LCP/CLS
                             ─► on-page checks: HTTPS, title, meta description, H1, viewport, alt text,
                                LocalBusiness schema, Open Graph, tap-to-call/WhatsApp, robots.txt, sitemap
                             ─► one-page PDF: 4 score cards, checklist, top 4 fixes in plain language
```

## Setup

1. In Google Cloud, enable **PageSpeed Insights API** and **Places API (New)**, create an API key.
2. Install:

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env    # GOOGLE_API_KEY, your name and contact for the footer
```

## Use

```bash
python -m audit "Sri Krishna Sweets, T Nagar, Chennai"
python -m audit "Kaapi Corner, Mylapore" --url https://example.com --out output/kaapi.pdf
```

The PDF lands in `output/`. `samples/sample-report.pdf` shows the layout with illustrative numbers.

## Outreach use

1. Build a list of local businesses (Google Maps category + area).
2. Run the audit for each one.
3. Send the PDF with a short note: *"I ran a free check on your website and Google listing; here are 4 quick fixes. Happy to help if useful."*

## Tests

```bash
pytest
```
