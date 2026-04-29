# Lead Tracker

Automated pipeline that finds Texas businesses without a website, logs them to a Google Sheet, then emails the ones you've manually built a site for.

## Workflow

1. `discover.py` scans Google Places for Texas businesses across the cities/categories you list, keeps the ones with no `websiteUri`, and appends them to your Sheet with `status=found`.
2. You build a quick site for a lead, paste the URL into the `website_url` column, change `status` to `ready`, and (if you've got an email) drop it in the `email` column.
3. `send.py` picks up every `ready` row that has both an email and a website URL, sends a personalized cold email from your Gmail, and flips the row to `emailed`.
4. `workflow.py` runs both steps back-to-back. Schedule it via cron or GitHub Actions.

## Setup

### 1. Google Cloud project

In a single project at https://console.cloud.google.com:

- **Enable APIs**: Places API (New), Google Sheets API, Gmail API.
- **Create an API key** → put in `.env` as `GOOGLE_PLACES_API_KEY`. Restrict it to the Places API.
- **Create OAuth 2.0 Client ID** (type: Desktop app). Download the JSON and save it next to this README as `credentials.json`.
- **OAuth consent screen**: add yourself as a Test User; scopes `gmail.send` and `spreadsheets`.

### 2. Local install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# fill in GOOGLE_PLACES_API_KEY, SHEET_ID, SENDER_EMAIL, SENDER_MAILING_ADDRESS, SENDER_PHONE
```

### 3. Make the Sheet

Create a new Google Sheet. Copy its ID (the long string between `/d/` and `/edit` in the URL) into `SHEET_ID`. The first run will auto-create a `Leads` tab with headers.

### 4. First-time auth

```bash
python auth.py
```

This opens your browser, you grant permission, and a `token.json` is saved. Subsequent runs are headless.

### 5. Run

```bash
python discover.py     # find new no-website leads
python send.py         # email everything marked 'ready'
python workflow.py     # both
```

## Sheet columns

| column | who fills it | meaning |
| --- | --- | --- |
| `place_id` | discover | dedup key |
| `business_name`, `address`, `city`, `phone` | discover | from Places |
| `email` | **you** | Places almost never returns one — find it manually if you want to email |
| `category`, `primary_type`, `rating`, `reviews` | discover | metadata |
| `discovered_at` | discover | UTC timestamp |
| `status` | discover sets `found`; **you** set `ready`; sender sets `emailed` | state machine |
| `website_url` | **you** | URL of the site you built for them |
| `emailed_at` | sender | UTC timestamp |
| `notes` | sender | gmail message id or failure reason |

## Configuring scope

Edit `cities.txt` and `categories.txt` — one per line. The discover script generates `"{category} in {city}, TX"` queries and pages through up to 60 results each.

## Scheduling

### cron (local)

```cron
# discover daily at 9am, send hourly
0 9 * * * cd /path/to/mm && /path/to/.venv/bin/python discover.py >> log 2>&1
0 * * * * cd /path/to/mm && /path/to/.venv/bin/python send.py >> log 2>&1
```

### GitHub Actions

Store `credentials.json` and `token.json` as repo secrets, plus the `.env` values, and write them to disk in a workflow before running `python workflow.py`. (Not committed here — set up when you're ready to move off your laptop.)

## CAN-SPAM compliance

Cold-emailing US businesses is legal **if** the message:

- accurately identifies you (your real name + email),
- includes a valid physical mailing address,
- offers a clear opt-out and honors it.

`SENDER_MAILING_ADDRESS` in `.env` is non-optional — the email footer prints it. Don't skip it.

## What's next

The roadmap mentioned an automated website builder. When you're ready, we'll add a `build_site.py` that:

1. Picks `status=found` rows,
2. Generates a one-page site from the business name/category/phone/address,
3. Deploys it (Vercel / Netlify / Cloudflare Pages),
4. Writes the URL back into `website_url` and flips `status` to `ready`.

Then `workflow.py` becomes truly hands-off.
