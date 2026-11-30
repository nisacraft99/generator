"""Lädt alles, was Generierung und Bewertung brauchen"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from . import config
from .ui_model import UiContext

# App startet auch ohne openai-Paket.
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


@dataclass(frozen=True)
class Resources:
    """Sammelt API-Zugang, UI-Kontext und Navigationsziele an einer Stelle."""

    client: Any
    ui_context: UiContext
    navigation_targets: dict[str, Any]


def load_json(path: Path, default: Any) -> Any:
    """Liest eine JSON-Datei. Bei einem Fehler kommt der Standardwert zurück"""
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def load_prompt(path: Path) -> str:
    """Liest einen Prompt aus einer Textdatei"""
    return path.read_text(encoding="utf-8").strip()


def digest(content: Any) -> str:
    """Berechnet einen Prüfwert (Hash), um Eingaben wiederzuerkennen"""
    # Feste Reihenfolge, damit gleicher Inhalt den gleichen Hash ergibt
    if not isinstance(content, str):
        content = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def create_client() -> Any:
    """Erstellt den OpenAI-Zugang. Ohne API-Schlüssel: None"""
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    return OpenAI(api_key=api_key)


def load_resources() -> Resources:
    """Lädt alle Ressourcen beim Start der App"""
    targets = load_json(config.NAVIGATION_TARGETS_PATH, {})
    return Resources(
        client=create_client(),
        ui_context=UiContext(load_json(config.UI_CONTEXT_PATH, {})),
        navigation_targets=targets if isinstance(targets, dict) else {},
    )
