"""A catalog of synthetic notes. The only tool Aegis runs locally."""

from __future__ import annotations

CATALOG = {
    "shelf-lamp": "A small lamp for a reading desk. This note is synthetic.",
    "linen-notebook": "A blank notebook with a linen cover. This note is synthetic.",
    "cedar-box": "A cedar box for keeping letters. This note is synthetic.",
}


def lookup_catalog_note(note_id: str) -> str:
    key = (note_id or "").strip()
    note = CATALOG.get(key)
    if note is None:
        raise KeyError(f"No catalog note named {key or '(empty)'}")
    return note
