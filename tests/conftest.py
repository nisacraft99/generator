"""Gemeinsame Hilfen für alle Tests."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

# Projektordner bekannt machen, damit die Imports klappen.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from testcase_generator import config  # noqa: E402
from testcase_generator.resources import Resources, load_json  # noqa: E402
from testcase_generator.ui_model import UiContext  # noqa: E402


class FakeClient:
    """Falscher OpenAI-Zugang für Tests. Kostet nichts."""

    def __init__(self, generator_answers):
        """Merkt sich die vorbereiteten Antworten."""
        self.generator_answers = list(generator_answers)
        self.generator_calls = 0
        self.judge_calls = 0
        self.requests = []
        # Gleicher Aufbau wie beim echten Zugang.
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **request):
        """Gibt statt eines echten Aufrufs eine vorbereitete Antwort zurück."""
        self.requests.append(request)
        # Generator oder Judge?
        if request["model"] == config.GENERATOR_MODEL:
            self.generator_calls += 1
            # Nächste vorbereitete Antwort nehmen.
            content = self.generator_answers.pop(0)
        else:
            self.judge_calls += 1
            content = json.dumps({"covered": True, "reason": "covered by TC-1"})
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


@pytest.fixture
def ui():
    """Echter UI-Kontext für Tests."""
    return UiContext(load_json(config.UI_CONTEXT_PATH, {}))


@pytest.fixture
def navigation_targets():
    """Echte Navigationsziele für Tests."""
    return load_json(config.NAVIGATION_TARGETS_PATH, {})


@pytest.fixture
def make_resources(ui, navigation_targets):
    """Erstellt Ressourcen mit einem Test-Zugang."""
    def build(client):
        """Baut die Ressourcen."""
        return Resources(client=client, ui_context=ui, navigation_targets=navigation_targets)

    return build


def step(text, node_id=None, expected=""):
    """Kurzform für einen Testschritt."""
    return {"step": text, "expected": expected, "ui_node_id": node_id}


def make_case(steps, case_id="TC-1", title="Edit a Team Meeting", case_type="Functional"):
    """Baut einen Testfall für Tests."""
    return {
        "id": case_id,
        "title": title,
        "priority": "High",
        "type": case_type,
        "navigation_steps": steps,
        "steps_only": [],
        "steps": steps,
    }
