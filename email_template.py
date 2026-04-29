"""Personalized cold-outreach email builder."""
import os
import random


def _category_phrase(record: dict) -> str:
    cat = (record.get("category") or record.get("primary_type") or "local business").strip()
    cat = cat.replace("_", " ").lower()
    if cat in {"local business", "establishment"}:
        return "a local business"
    article = "an" if cat[:1] in "aeiou" else "a"
    return f"{article} {cat}"


OPENINGS = [
    "Hey{name_addition},\n\nI'm Maddox Roberts. I was looking for {category} in {city} earlier and {business_name} caught my eye, so I went to check out your site — couldn't find one anywhere.",
    "Hi{name_addition},\n\nMaddox here. I came across {business_name} while searching for {category} around {city}, tried to pull up your website to learn more, and there wasn't one to find.",
    "Hey{name_addition},\n\nMy name's Maddox Roberts. I was actually trying to look up {business_name} the other day — wanted to see your site before reaching out — but it looks like there isn't one online yet.",
]

BODIES = [
    "So I just went ahead and built one for you. It's already live, and it's fully yours — your domain, your content, full control. No subscription, no catch.",
    "I built one for you over the weekend. It's live now and 100% in your control — yours to keep, edit, hand off, or take down.",
    "I put a site together for you anyway. It's already up and running, and it's entirely yours — keep it as-is, change it, or walk away. Your call.",
]

CLOSINGS = [
    "Take a look: {website_url}\n\nIf you want to keep it, great. If not, no hard feelings — just wanted to send it your way.",
    "Here it is: {website_url}\n\nNo pressure either way. If you want me to tweak something, just reply.",
    "Site's here: {website_url}\n\nIf it's useful, it's yours. If not, no worries at all.",
]


def _signature() -> str:
    name = os.environ.get("SENDER_NAME", "Maddox Roberts")
    phone = os.environ.get("SENDER_PHONE", "").strip()
    address = os.environ.get("SENDER_MAILING_ADDRESS", "").strip()
    sender_email = os.environ.get("SENDER_EMAIL", "").strip()
    lines = [f"— {name.split()[0]}"]
    if phone:
        lines.append(phone)
    lines.append("")
    lines.append("---")
    if address:
        lines.append(address)
    if sender_email:
        lines.append(
            f"Reply \"unsubscribe\" to {sender_email} and I won't reach out again."
        )
    else:
        lines.append("Reply \"unsubscribe\" and I won't reach out again.")
    return "\n".join(lines)


def build_subject(record: dict) -> str:
    return f"built {record.get('business_name', 'you')} a quick site"


def build_body(record: dict) -> str:
    name_addition = ""  # Places API doesn't give an owner name; keep it generic.
    fields = {
        "name_addition": name_addition,
        "category": _category_phrase(record),
        "city": (record.get("city") or "your area").strip(),
        "business_name": record.get("business_name", "").strip() or "your business",
        "website_url": record.get("website_url", "").strip(),
    }
    rng = random.Random(record.get("place_id", ""))  # stable per lead
    opening = rng.choice(OPENINGS).format(**fields)
    body = rng.choice(BODIES)
    closing = rng.choice(CLOSINGS).format(**fields)
    return f"{opening}\n\n{body}\n\n{closing}\n\n{_signature()}\n"
