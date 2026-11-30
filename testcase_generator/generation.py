"""Erzeugt Testfälle mit dem KI-Modell und liest die Antwort aus."""

from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from . import config
from .resources import digest, load_prompt

# Feste Fehlertexte. Daran erkennt der Bulk-Lauf technische Fehler.
CLIENT_MISSING = "OpenAI client not initialized (missing OPENAI_API_KEY or openai package)."
INVALID_JSON = "Model response was not valid JSON."
CALL_FAILED_PREFIX = "OpenAI call failed:"


@dataclass
class Generation:
    """Ergebnis einer Generierung: Testfälle, offene Fragen, Protokoll."""

    cases: list[dict[str, Any]]
    open_questions: list[str]
    record: dict[str, Any]


def _first_json_object(text: str) -> str | None:
    """Sucht den ersten vollständigen {...}-Block im Text."""
    start = text.find("{")
    if start < 0:
        return None

    # Zähler für offene Klammern und ob wir gerade in einem Text sind.
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        # Klammern in Texten werden nicht gezählt.
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue

        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        # Alle Klammern geschlossen: Block gefunden.
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return None


def parse_model_json(text: str) -> dict[str, Any]:
    """Liest die Antwort des Modells als JSON und repariert kleine Fehler."""
    text = (text or "").strip()
    # Markdown-Rahmen (```) entfernen.
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S | re.I).strip()

    # Erst den ganzen Text, dann nur den {...}-Block ausprobieren.
    candidates = [text]
    balanced = _first_json_object(text)
    if balanced and balanced != text:
        candidates.append(balanced)

    for candidate in candidates:
        # Überflüssige Kommas vor } oder ] entfernen.
        without_trailing_commas = re.sub(r",\s*([}\]])", r"\1", candidate)
        # Drei Leseversuche nacheinander.
        for parse, source in (
            (json.loads, candidate),
            (json.loads, without_trailing_commas),
            (ast.literal_eval, candidate),
        ):
            try:
                data = parse(source)
            except Exception:
                continue
            # Nur ein Dict zählt als Erfolg.
            if isinstance(data, dict):
                return data

    return {"test_cases": [], "open_questions": [INVALID_JSON]}


def _normalize_step(step: Any) -> dict[str, Any]:
    """Bringt einen Testschritt in eine feste Form."""
    if isinstance(step, dict):
        return {
            "step": (step.get("step", "") or "").strip(),
            "expected": (step.get("expected", "") or "").strip(),
            "ui_node_id": step.get("ui_node_id", None),
        }
    return {"step": str(step), "expected": "", "ui_node_id": None}


def _is_blank(step: dict[str, Any]) -> bool:
    """Prüft, ob ein Schritt leer ist."""
    return (step.get("step") or "").strip() in {"", "—"} and (step.get("expected") or "").strip() in {"", "—"}


def _normalize_test_case(raw: dict[str, Any]) -> dict[str, Any]:
    """Bringt einen Testfall in eine feste Form."""
    navigation_steps = [_normalize_step(step) for step in (raw.get("navigation_steps", []) or [])]
    # Achtung: steps vom Modell heißt hier steps_only.
    test_steps = [_normalize_step(step) for step in (raw.get("steps", []) or [])]
    return {
        "id": (raw.get("id", "") or "").strip(),
        "title": (raw.get("title", "") or "").strip(),
        "priority": (raw.get("priority", "") or "").strip(),
        "type": (raw.get("type", "") or "").strip(),
        "navigation_steps": navigation_steps,
        "steps_only": test_steps,
        "steps": [step for step in navigation_steps + test_steps if not _is_blank(step)],
    }


def clean_open_questions(open_questions: list[Any]) -> list[str]:
    """Macht aus jeder offenen Frage einen Text."""
    cleaned = []
    for question in open_questions:
        if isinstance(question, dict) and isinstance(question.get("question"), str):
            question = question["question"]
        if isinstance(question, str):
            cleaned.append(question)
        elif question is None:
            cleaned.append("Unspecified open question.")
        else:
            cleaned.append(json.dumps(question, ensure_ascii=False))
    return cleaned


def _call_record(prompt: str, with_ui_context: bool, response: Any = None, error: str | None = None) -> dict[str, Any]:
    # Sicher auslesen, auch wenn keine Antwort da ist.
    """Protokolliert einen Modellaufruf (Zeit, Modell, Antwort)."""
    usage = getattr(response, "usage", None)
    try:
        raw_response = response.choices[0].message.content
    except (AttributeError, IndexError, TypeError):
        raw_response = None
    return {
        "requested_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": config.GENERATOR_MODEL,
        "reasoning_effort": config.GENERATOR_REASONING_EFFORT,
        "temperature": config.GENERATOR_TEMPERATURE,
        "prompt_sha256": digest(prompt),
        "with_ui_context": with_ui_context,
        # Welches Modell geantwortet hat und wie viele Tokens verbraucht wurden.
        "response_model": getattr(response, "model", None),
        "system_fingerprint": getattr(response, "system_fingerprint", None),
        "usage": {name: getattr(usage, name, None) for name in ("prompt_tokens", "completion_tokens", "total_tokens")}
        if usage is not None
        else None,
        "raw_response": raw_response,
        "error": error,
    }


def generate_test_cases(
    client: Any,
    story: str,
    ac_blob: str,
    ui_context: dict[str, Any] | None = None,
) -> Generation:
    """Erzeugt Testfälle für eine Userstory, mit oder ohne UI-Kontext."""
    prompt = load_prompt(config.GENERATOR_PROMPT_PATH)
    # Mit UI-Kontext, wenn einer übergeben wurde.
    with_ui_context = ui_context is not None

    def failed(message: str, response: Any = None) -> Generation:
        """Baut ein leeres Ergebnis mit Fehlermeldung."""
        return Generation([], [message], _call_record(prompt, with_ui_context, response, error=message))

    # Ohne Zugang oder Story gar nicht erst fragen.
    if not client:
        return failed(CLIENT_MISSING)
    if not story.strip():
        return failed("User story is empty.")

    # Daten für das Modell: Story, Kriterien, ggf. UI-Kontext.
    payload: dict[str, Any] = {
        "story": story.strip(),
        "acceptance_criteria": [line.strip() for line in ac_blob.splitlines() if line.strip()],
    }
    if with_ui_context:
        payload["ui_context"] = ui_context

    response = None
    try:
        # Modell aufrufen und JSON als Antwort verlangen.
        response = client.chat.completions.create(
            model=config.GENERATOR_MODEL,
            reasoning_effort=config.GENERATOR_REASONING_EFFORT,
            temperature=config.GENERATOR_TEMPERATURE,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
        )
        data = parse_model_json(response.choices[0].message.content)
        cases = [_normalize_test_case(raw) for raw in (data.get("test_cases", []) or [])]
        open_questions = clean_open_questions(data.get("open_questions", []) or [])
    # Jeder Fehler wird als Fehler-Ergebnis zurückgegeben.
    except Exception as error:
        return failed(f"{CALL_FAILED_PREFIX} {error}", response)
    return Generation(cases, open_questions, _call_record(prompt, with_ui_context, response))


def generation_failure(open_questions: list[Any]) -> str:
    """Gibt einen technischen Fehler zurück, sonst einen leeren Text."""
    for note in (str(question).strip() for question in (open_questions or [])):
        lowered = note.lower()
        if lowered.startswith(CALL_FAILED_PREFIX.lower()):
            return note
        if INVALID_JSON.lower() in lowered:
            return INVALID_JSON
        if "openai client not initialized" in lowered:
            return note
    return ""
