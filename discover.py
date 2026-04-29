"""Find Texas businesses without a website and append them to the Sheet."""
import os
import random
from pathlib import Path

from dotenv import load_dotenv

from places import is_no_website, is_operational, normalize, search_text
from sheets import append_leads, existing_place_ids

ROOT = Path(__file__).parent


def _load_lines(path: Path) -> list[str]:
    return [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]


def discover() -> int:
    state = os.environ.get("STATE", "TX")
    max_new = int(os.environ.get("MAX_NEW_LEADS_PER_RUN", "200"))

    cities = _load_lines(ROOT / "cities.txt")
    categories = _load_lines(ROOT / "categories.txt")
    pairs = [(c, cat) for c in cities for cat in categories]
    random.shuffle(pairs)

    seen = existing_place_ids()
    new_rows: list[dict] = []
    new_ids: set[str] = set()

    for city, category in pairs:
        if len(new_rows) >= max_new:
            break
        query = f"{category} in {city}, {state}"
        try:
            for place in search_text(query):
                if not is_operational(place):
                    continue
                if not is_no_website(place):
                    continue
                pid = place.get("id", "")
                if not pid or pid in seen or pid in new_ids:
                    continue
                row = normalize(place, query_category=category, query_city=city)
                if not row["business_name"]:
                    continue
                if state.upper() not in row["address"].upper():
                    continue
                new_rows.append(row)
                new_ids.add(pid)
                if len(new_rows) >= max_new:
                    break
        except Exception as e:
            print(f"[warn] {query}: {e}")

    added = append_leads(new_rows)
    print(f"Discovered {added} new no-website leads.")
    return added


if __name__ == "__main__":
    load_dotenv()
    discover()
