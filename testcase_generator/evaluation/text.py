"""Hilfsfunktionen für Textvergleiche."""

from __future__ import annotations

import re
from typing import Any


def normalize_text(text: str) -> str:
    """Macht Text vergleichbar: klein geschrieben, ohne Satzzeichen."""
    text = (text or "").lower()
    # Anführungszeichen vereinheitlichen.
    text = text.replace("„", '"').replace("“", '"').replace("’", "'")
    # Alles außer Buchstaben, Zahlen, / und - durch Leerzeichen ersetzen.
    text = re.sub(r"[^a-z0-9äöüß/\-\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def case_text(test_case: dict[str, Any]) -> str:
    """Fügt den ganzen Testfall zu einem Text zusammen."""
    parts = [str(test_case.get("title", "")), str(test_case.get("type", ""))]
    for key in ("navigation_steps", "steps_only", "steps"):
        for step in test_case.get(key, []) or []:
            if isinstance(step, dict):
                parts.append(str(step.get("step", "")))
                parts.append(str(step.get("expected", "")))
            else:
                parts.append(str(step))
    return normalize_text(" ".join(parts))


def acceptance_criteria_lines(ac_blob: str) -> list[str]:
    """Teilt die Kriterien in eine Liste, eins pro Zeile."""
    return [line.strip() for line in ac_blob.splitlines() if line.strip()]
