"""Lädt die Userstories und findet eine Story per ID."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def load_user_stories(source: Any) -> list[dict[str, Any]]:
      """Lädt die Userstories aus einer JSON-Datei und prüft sie"""
    try:
        if isinstance(source, (str, Path)):         # Dateipfad oder schon geöffnete Datei
            with open(source, encoding="utf-8") as handle:
                data = json.load(handle)
        else:
            data = json.load(source)
    except Exception as error:     # Lesefehler mit Meldung weitergeben
        raise ValueError(f"Could not read bulk user stories JSON: {error}") from error

    if not isinstance(data, list):
        raise ValueError("Bulk user stories JSON must contain a list of user stories.")

    stories = []
    for index, entry in enumerate(data, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Entry {index} is not a JSON object.")

        story_id = str(entry.get("id", "")).strip()
        story = str(entry.get("story", "")).strip()
        criteria = entry.get("acceptance_criteria", [])

            # Pflichtfelder prüfen
        if not story_id:
            raise ValueError(f"Entry {index} is missing 'id'.")
        if not story:
            raise ValueError(f"Entry {index} is missing 'story'.")
        if not isinstance(criteria, list) or not criteria:
            raise ValueError(f"Entry {index} must contain a non-empty list 'acceptance_criteria'.")

        lines = [str(criterion).strip() for criterion in criteria if str(criterion).strip()]
        if not lines:
            raise ValueError(f"Entry {index} has no usable acceptance criteria.")

        stories.append(
            {
                "id": story_id,
                "title": str(entry.get("title", "")).strip(),
                "story": story,
                "ac_blob": "\n".join(lines),                 # Alle Kriterien als ein Text, eins pro Zeile.
                "acceptance_criteria_count": len(lines),    # Anzahl der Akzeptanztanzkriterien merken
            }
        )
    return stories


def normalize_story_id(value: Any) -> str:
    """Macht aus 1, 01 oder us-1 einheitlich US-1."""
    raw = str(value or "").strip().upper()
    if not raw:
        return ""
    match = re.search(r"(\d+)", raw)
    return f"US-{int(match.group(1))}" if match else raw


def find_user_story(stories: list[dict[str, Any]], lookup: Any) -> dict[str, Any] | None:
    """Sucht eine Story per ID. Nicht gefunden: None."""
    wanted = normalize_story_id(lookup)
    for story in stories:
        if normalize_story_id(story.get("id", "")) == wanted:
            return story
    return None
