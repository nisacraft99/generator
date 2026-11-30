"""Lädt die Beschreibung der Oberfläche (ui_context.json)"""

from __future__ import annotations

from typing import Any


class UiContext:
    """Bildschirme, Buttons usw. der App und wie man zwischen ihnen wechselt"""

    def __init__(self, raw: Any):
        """Liest die Daten ein und baut Listen zum schnellen Nachschlagen."""
        self.raw: dict[str, Any] = raw if isinstance(raw, dict) else {}
        nodes = self.raw.get("nodes", []) or []
        relationships = self.raw.get("relationships", []) or []

        # Nur gültige Einträge übernehmen und Nachschlage-Listen bauen
        self.nodes = [node for node in nodes if isinstance(node, dict) and node.get("id")]
        self.node_ids = {str(node.get("id")) for node in self.nodes}
        self.node_names = {str(node.get("id")): str(node.get("name", "")) for node in self.nodes}
        self.relationships = [rel for rel in relationships if isinstance(rel, dict) and rel.get("to")]

    def name_of(self, node_id: str) -> str:
        """Gibt den lesbaren Namen zu einer ID zurück"""
        return self.node_names.get(node_id, node_id)
