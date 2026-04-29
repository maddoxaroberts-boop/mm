"""Google Places API v1 client. Text search + filter to no-website businesses."""
import os
import time
from typing import Iterator

import requests

PLACES_ENDPOINT = "https://places.googleapis.com/v1/places:searchText"

FIELD_MASK = ",".join([
    "places.id",
    "places.displayName",
    "places.formattedAddress",
    "places.nationalPhoneNumber",
    "places.internationalPhoneNumber",
    "places.websiteUri",
    "places.primaryType",
    "places.types",
    "places.userRatingCount",
    "places.rating",
    "places.businessStatus",
    "nextPageToken",
])


def _api_key() -> str:
    key = os.environ.get("GOOGLE_PLACES_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_PLACES_API_KEY is not set")
    return key


def search_text(query: str, page_size: int = 20, max_pages: int = 3) -> Iterator[dict]:
    """Yield place dicts for a text query, paging up to max_pages."""
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": _api_key(),
        "X-Goog-FieldMask": FIELD_MASK,
    }
    body = {"textQuery": query, "regionCode": "US", "pageSize": page_size}
    for page in range(max_pages):
        for attempt in range(3):
            resp = requests.post(PLACES_ENDPOINT, headers=headers, json=body, timeout=30)
            if resp.status_code == 429:
                time.sleep(2 ** attempt)
                continue
            resp.raise_for_status()
            break
        else:
            return
        data = resp.json()
        for place in data.get("places", []):
            yield place
        token = data.get("nextPageToken")
        if not token:
            return
        # nextPageToken needs a brief delay before it becomes valid.
        time.sleep(2)
        body = {"pageToken": token}


def is_no_website(place: dict) -> bool:
    return not place.get("websiteUri")


def is_operational(place: dict) -> bool:
    status = place.get("businessStatus", "OPERATIONAL")
    return status == "OPERATIONAL"


def normalize(place: dict, query_category: str, query_city: str) -> dict:
    """Flatten a Places result into our sheet row shape."""
    return {
        "place_id": place.get("id", ""),
        "business_name": (place.get("displayName") or {}).get("text", ""),
        "category": query_category,
        "primary_type": place.get("primaryType", ""),
        "address": place.get("formattedAddress", ""),
        "city": query_city,
        "phone": place.get("nationalPhoneNumber") or place.get("internationalPhoneNumber") or "",
        "email": "",
        "rating": place.get("rating", ""),
        "reviews": place.get("userRatingCount", ""),
    }
