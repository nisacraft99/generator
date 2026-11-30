"""Zentrale Einstellungen: Pfade, Modelle und feste Werte."""


from pathlib import Path

# Projektordner. Alle Pfade gehen von hier aus
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Ordner und Dateien, die die App braucht
DATA_DIR = PROJECT_ROOT / "data"
PROMPT_DIR = PROJECT_ROOT / "prompts"
ASSET_DIR = PROJECT_ROOT / "assets"
CHECKPOINT_DIR = PROJECT_ROOT / ".bulk_checkpoints"

UI_CONTEXT_PATH = DATA_DIR / "ui_context.json"
NAVIGATION_TARGETS_PATH = DATA_DIR / "navigation_targets.json"
USER_STORIES_PATH = DATA_DIR / "bulk_userstories.json"

GENERATOR_PROMPT_PATH = PROMPT_DIR / "generator_system.txt"
JUDGE_PROMPT_PATH = PROMPT_DIR / "judge_system.txt"
STYLESHEET_PATH = ASSET_DIR / "style.css"

# Generierung: Modell, Zufall (Temperatur) und bis zu 2 neue Versuche bei kaputtem JSON
GENERATOR_MODEL = "gpt-5.6-luna"
GENERATOR_REASONING_EFFORT = "none"
GENERATOR_TEMPERATURE = 1
MAX_INVALID_JSON_RETRIES = 2

# Einstellungen für den Judge. Ändert sich etwas davon, wird neu bewertet
JUDGE_MODEL = "gpt-6-luna"
JUDGE_REASONING_EFFORT = "none"
JUDGE_MAX_COMPLETION_TOKENS = 500  # enthält Denk-Tokens des Modells
JUDGE_VERSION = "v4"

# Die zwei Varianten: erst ohne, dann mit UI-Kontext.
VARIANT_WITH_UI = "with_ui_context"
VARIANT_WITHOUT_UI = "without_ui_context"
VARIANTS = ((VARIANT_WITHOUT_UI, False), (VARIANT_WITH_UI, True))

# Version des Checkpoint-Formats
CHECKPOINT_VERSION = 1

# ---------------------------------------------------------------------------
# Begriffe des getesteten Systems (UMS)
# ---------------------------------------------------------------------------

# Die drei Benuzerollen im System
ROLES = ("director", "manager", "agent")

# Schlüsselwörter, an denen Testfälle ohne Modulzugriff erkannt werden.
# Diese werden bei der Navigation Path Correctness übersprungen
NO_ACCESS_ROLES = ("manager", "agent")
NO_ACCESS_AREA_WORDS = (
    "module",
    "dashboard",
    "strategic meeting",
    "team meeting",
    "sm module",
    "tm module",
)


def variant_name(use_ui_context: bool) -> str:
    """Gibt den Variantennamen zurück: „with_ui_context“ für True, „without_ui_context“ für False."""
    return VARIANT_WITH_UI if use_ui_context else VARIANT_WITHOUT_UI
