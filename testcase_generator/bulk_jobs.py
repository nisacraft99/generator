"""Startet lange Läufe im Hintergrund, damit sie auch bei geschlossenem Browser weiterlaufen."""

from __future__ import annotations

import threading
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import checkpoints, config, experiment
from .resources import Resources


@dataclass
class BulkJob:
    """Ein Hintergrund-Job mit Fortschritt und Ergebnis."""

    checkpoint_path: Path
    kind: str  # Bulk-Lauf oder Neubewertung
    description: str
    total_runs: int
    # Jeder Job bekommt eine eigene ID und Startzeit.
    job_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    finished_at: datetime | None = None
    fraction: float = 0.0
    status: str = "Starting ..."
    result: experiment.BulkResult | None = None
    error: str | None = None
    # Thread nicht mit ausgeben.
    thread: threading.Thread | None = field(default=None, repr=False)

    @property
    def running(self) -> bool:
        """True, solange der Job läuft."""
        return self.thread is not None and self.thread.is_alive()

    def update(self, fraction: float) -> None:
        """Speichert den Fortschritt (0 bis 1)."""
        self.fraction = min(max(float(fraction), 0.0), 1.0)

    def message(self, text: str) -> None:
        """Speichert den Statustext."""
        self.status = text


BULK_RUN = "bulk run"
REEVALUATION = "re-evaluation"

# Liste aller Jobs, für alle Browser-Fenster gleich.
_jobs: dict[str, BulkJob] = {}
_jobs_guard = threading.Lock()


def _launch(job: BulkJob, task: Callable[[BulkJob], experiment.BulkResult]) -> BulkJob:
    """Startet einen Job im Hintergrund."""
    def work() -> None:
        """Führt den Job aus und merkt sich Ergebnis oder Fehler."""
        try:
            job.result = task(job)
        except Exception as error:
            job.error = str(error)
        finally:
            job.finished_at = datetime.now(timezone.utc)

    # Der Hintergrund-Thread hält das Programmende nicht auf.
    job.thread = threading.Thread(target=work, name=f"{job.kind}-{job.checkpoint_path.stem}", daemon=True)
    _jobs[str(job.checkpoint_path)] = job
    job.thread.start()
    return job


def start(resources: Resources, stories: list[dict[str, Any]], repetitions: int) -> BulkJob:
    """Startet den Bulk-Lauf im Hintergrund (nicht doppelt)."""
    path = experiment.checkpoint_path(resources, stories, repetitions)
    with _jobs_guard:
        job = _jobs.get(str(path))
        if job is not None and job.running:
            return job
        total = len(stories) * int(repetitions) * len(config.VARIANTS)
        job = BulkJob(
            checkpoint_path=path,
            kind=BULK_RUN,
            description=f"{len(stories)} user stories × {repetitions} repetitions × {len(config.VARIANTS)} variants",
            total_runs=total,
        )
        # Der Job zeigt den Fortschritt an.
        return _launch(job, lambda job: experiment.run_bulk_evaluation(resources, stories, repetitions, progress=job))


def start_reevaluation(
    resources: Resources,
    uploaded: dict[str, Any],
    current_stories: list[dict[str, Any]],
    use_current_stories: bool,
) -> BulkJob:
    """Startet die Neubewertung eines Uploads im Hintergrund."""
    path = checkpoints.path_for_upload(uploaded)
    with _jobs_guard:
        job = _jobs.get(str(path))
        if job is not None and job.running:
            return job
        # Abgebrochene Neubewertung fortsetzen.
        checkpoint = checkpoints.load(path)
        if checkpoint is None:
            checkpoint = uploaded
            checkpoints.save(path, checkpoint)
        runs = len(checkpoint.get("runs", {}) or {})
        job = BulkJob(
            checkpoint_path=path,
            kind=REEVALUATION,
            description=f"re-evaluation of {runs} saved runs (no generation)",
            total_runs=runs,
        )
        return _launch(
            job,
            lambda job: experiment.reevaluate_checkpoint(
                resources,
                checkpoint,
                path,
                current_stories=current_stories,
                use_current_stories=use_current_stories,
                progress=job,
            ),
        )


def running() -> BulkJob | None:
    """Gibt den laufenden Job zurück, sonst None."""
    with _jobs_guard:
        active = [job for job in _jobs.values() if job.running]
    return max(active, key=lambda job: job.started_at) if active else None


def latest() -> BulkJob | None:
    """Gibt den zuletzt gestarteten Job zurück."""
    with _jobs_guard:
        jobs = list(_jobs.values())
    return max(jobs, key=lambda job: job.started_at) if jobs else None
