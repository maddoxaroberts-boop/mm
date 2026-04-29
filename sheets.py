"""Google Sheets I/O for the lead tracker."""
import os
from datetime import datetime, timezone

import gspread

from auth import get_credentials

COLUMNS = [
    "place_id",
    "business_name",
    "category",
    "primary_type",
    "address",
    "city",
    "phone",
    "email",
    "rating",
    "reviews",
    "discovered_at",
    "status",       # found | ready | emailed | skipped
    "website_url",
    "emailed_at",
    "notes",
]


def _client() -> gspread.Client:
    return gspread.authorize(get_credentials())


def _open_tab():
    sheet_id = os.environ["SHEET_ID"]
    tab_name = os.environ.get("SHEET_TAB", "Leads")
    sh = _client().open_by_key(sheet_id)
    try:
        ws = sh.worksheet(tab_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=tab_name, rows=1000, cols=len(COLUMNS))
    header = ws.row_values(1)
    if header != COLUMNS:
        ws.update("A1", [COLUMNS])
    return ws


def existing_place_ids() -> set[str]:
    ws = _open_tab()
    col = ws.col_values(1)
    return set(col[1:])  # skip header


def append_leads(rows: list[dict]) -> int:
    if not rows:
        return 0
    ws = _open_tab()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = []
    for r in rows:
        payload.append([
            r.get("place_id", ""),
            r.get("business_name", ""),
            r.get("category", ""),
            r.get("primary_type", ""),
            r.get("address", ""),
            r.get("city", ""),
            r.get("phone", ""),
            r.get("email", ""),
            r.get("rating", ""),
            r.get("reviews", ""),
            now,
            "found",
            "",
            "",
            "",
        ])
    ws.append_rows(payload, value_input_option="USER_ENTERED")
    return len(payload)


def fetch_ready_rows() -> list[tuple[int, dict]]:
    """Return (row_number, row_dict) for rows where status=ready, email set, website_url set."""
    ws = _open_tab()
    values = ws.get_all_values()
    if len(values) < 2:
        return []
    header, *data_rows = values
    out = []
    for i, row in enumerate(data_rows, start=2):
        record = dict(zip(header, row))
        if record.get("status", "").strip().lower() != "ready":
            continue
        if not record.get("email", "").strip():
            continue
        if not record.get("website_url", "").strip():
            continue
        out.append((i, record))
    return out


def mark_emailed(row_number: int, note: str = "") -> None:
    ws = _open_tab()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    status_col = COLUMNS.index("status") + 1
    emailed_at_col = COLUMNS.index("emailed_at") + 1
    notes_col = COLUMNS.index("notes") + 1
    ws.update_cell(row_number, status_col, "emailed")
    ws.update_cell(row_number, emailed_at_col, now)
    if note:
        ws.update_cell(row_number, notes_col, note)


def mark_failed(row_number: int, reason: str) -> None:
    ws = _open_tab()
    notes_col = COLUMNS.index("notes") + 1
    ws.update_cell(row_number, notes_col, f"send_failed: {reason}")
