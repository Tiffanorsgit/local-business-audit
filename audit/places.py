from __future__ import annotations

import os

import requests

URL = "https://places.googleapis.com/v1/places:searchText"
FIELDS = ("places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.websiteUri,"
          "places.googleMapsUri,places.nationalPhoneNumber,places.regularOpeningHours,places.reviews")


def lookup(query: str) -> dict | None:
    r = requests.post(URL, json={"textQuery": query, "maxResultCount": 1}, timeout=30,
                      headers={"X-Goog-Api-Key": os.environ["GOOGLE_API_KEY"], "X-Goog-FieldMask": FIELDS})
    r.raise_for_status()
    places = r.json().get("places", [])
    if not places:
        return None
    p = places[0]
    reviews = p.get("reviews", [])
    unanswered_low = [rv for rv in reviews if rv.get("rating", 5) <= 3]
    return {
        "name": p.get("displayName", {}).get("text", query),
        "address": p.get("formattedAddress", ""),
        "rating": p.get("rating"),
        "reviews": p.get("userRatingCount", 0),
        "website": p.get("websiteUri", ""),
        "maps_url": p.get("googleMapsUri", ""),
        "phone": p.get("nationalPhoneNumber", ""),
        "has_hours": bool(p.get("regularOpeningHours")),
        "recent_low_reviews": len(unanswered_low),
    }
