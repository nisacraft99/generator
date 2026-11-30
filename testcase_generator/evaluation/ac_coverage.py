"""Acceptance Criteria Coverage: Ein zweites KI-Modell (Judge) prüft jedes Kriterium."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from datetime import datetime, timezone
from typing import Any

from .. import config
from ..resources import load_prompt
from .text import acceptance_criteria_lines


def format_test_cases(cases: list[dict[str, Any]]) -> str:
    """Schreibt die Testfälle als Text für den Judge."""
    blocks = []
    for case in cases:
        lines = [f"[{case.get('id', '')}] {case.get('title', '')}"]
        for step in case.get("steps", []) or []:
            if isinstance(step, dict):
                lines.append(f"  Step: {step.get('step', '')}")
                lines.append(f"  Expected: {step.get('expected', '')}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def judge_version() -> str:
    """Kennung des Judges. Ändert sie sich, wird neu bewertet."""
    settings = "|".join([config.JUDGE_MODEL, str(config.JUDGE_REASONING_EFFORT), load_prompt(config.JUDGE_PROMPT_PATH)])
    # Ein kurzer Hash reicht.
    return f"{config.JUDGE_VERSION}-{hashlib.sha256(settings.encode('utf-8')).hexdigest()[:10]}"


def judge_criterion(client: Any, story: str, criterion: str, test_cases_text: str) -> tuple[bool, str, str | None]:
    """Fragt den Judge, ob ein Kriterium abgedeckt ist."""
    payload = {"user_story": story, "acceptance_criterion": criterion, "generated_test_cases": test_cases_text}
    response = client.chat.completions.create(
        model=config.JUDGE_MODEL,
        reasoning_effort=config.JUDGE_REASONING_EFFORT,
        # Antwortlänge begrenzen.
        max_completion_tokens=config.JUDGE_MAX_COMPLETION_TOKENS,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": load_prompt(config.JUDGE_PROMPT_PATH)},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ],
    )
    raw = (response.choices[0].message.content or "").strip()
    # Markdown-Rahmen entfernen.
    raw = re.sub(r"^```(json)?\s*|\s*```$", "", raw, flags=re.S).strip()
    # Kaputte Antwort zählt als Fehler.
    result = json.loads(raw)
    # Ohne Urteil ist die Antwort ungültig.
    if "covered" not in result:
        raise ValueError("Judge response has no 'covered' field.")
    reason = str(result.get("reason", "")).strip() or "No reason returned by judge."
    return bool(result.get("covered", False)), reason, getattr(response, "model", None)


def _is_reusable(cached: Any, criterion: str, version: str) -> bool:
    """Prüft, ob ein gespeichertes Urteil noch gilt."""
    return (
        isinstance(cached, dict)
        and cached.get("status") == "complete"
        and cached.get("judge_version") == version
        and cached.get("ac_text") == criterion
    )


def evaluate_ac_coverage(
    client: Any,
    story: str,
    cases: list[dict[str, Any]],
    ac_blob: str,
    judge_state: dict[str, Any] | None = None,
    persist: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Berechnet, wie viele Kriterien laut Judge abgedeckt sind (in %)."""
    # Ohne Zugang oder Kriterien keine Bewertung.
    if not client:
        return _unavailable("LLM judge not available (missing API client).")
    criteria = acceptance_criteria_lines(ac_blob)
    if not criteria:
        return _unavailable("No acceptance criteria text provided for LLM judge.")

    version = judge_version()
    # Gespeicherte Urteile aus dem Checkpoint nutzen.
    cache: dict[str, Any] = {}
    if judge_state is not None:
        judge_state["judge_version"] = version
        cache = judge_state.setdefault("details", {})

    test_cases_text = format_test_cases(cases)
    details = []
    covered_count = failed_count = 0

    for index, criterion in enumerate(criteria, start=1):
        # Kriterien heißen AC-1, AC-2 usw.
        ac_id = f"AC-{index}"
        cached = cache.get(ac_id)

        # Gültiges Urteil wiederverwenden, statt neu zu fragen.
        if _is_reusable(cached, criterion, version):
            covered, reason = bool(cached.get("covered", False)), str(cached.get("reason", ""))
        else:
            try:
                covered, reason, response_model = judge_criterion(client, story, criterion, test_cases_text)
                status = "complete"
            # Fehlgeschlagen zählt nicht als nicht abgedeckt.
            except Exception as error:
                covered, reason, response_model = None, f"Judge call failed: {error}", None
                status = "failed"
                failed_count += 1
            # Urteil speichern und sofort sichern.
            cache[ac_id] = {
                "status": status,
                "judge_version": version,
                "judge_model": config.JUDGE_MODEL,
                "response_model": response_model,
                "judged_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "ac_text": criterion,
                "covered": covered,
                "reason": reason,
            }
            if persist is not None:
                persist()

        if covered:
            covered_count += 1
        details.append(
            {
                "ac_id": ac_id,
                "ac_text": criterion,
                "covered": covered,
                "reason": reason,
                # 1 = abgedeckt, 0 = nicht abgedeckt, None = Fehler.
                "score": None if covered is None else (1.0 if covered else 0.0),
            }
        )

    note = None
    if failed_count:
        note = (
            f"AC Coverage incomplete: {failed_count} judge call(s) failed. "
            "Successful AC judgements were checkpointed and will not be repeated; "
            "resume the bulk evaluation to retry only the failed ACs."
        )
    return {
        # Bei Fehlern kein Prozentwert.
        "overall_pct": None if failed_count else round(covered_count / len(criteria) * 100, 2),
        "covered_count": None if failed_count else covered_count,
        "total_count": len(criteria),
        "details": details,
        "note": note,
    }


def _unavailable(note: str) -> dict[str, Any]:
    """Leeres Ergebnis mit Hinweis."""
    return {"overall_pct": None, "covered_count": None, "total_count": None, "details": [], "note": note}
