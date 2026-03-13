"""
save_output.py — File I/O and logging utilities for the AI content workflow.

Public interface:
    save_text(path, content)       — write a text output file
    write_manifest(timestamp, data) — write a per-run manifest JSON file
    append_log(entry)              — append a summary entry to the run log
"""

import json
from pathlib import Path

BASE_DIR      = Path(__file__).resolve().parent.parent
LOG_FILE      = BASE_DIR / "logs" / "workflow_runs.json"
MANIFESTS_DIR = BASE_DIR / "outputs" / "manifests"


def save_text(path: Path, content: str):
    """Write content to a file, creating parent directories if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_manifest(timestamp: str, data: dict) -> Path:
    """Write a self-contained manifest JSON file for a single workflow run.

    The manifest captures all job parameters, the paths of every generated
    file, and the overall run status in one place. It is written to
    outputs/manifests/{timestamp}_manifest.json.

    Args:
        timestamp: The run timestamp string, e.g. '20260312_091530'.
        data:      The manifest payload to serialise.

    Returns:
        The Path of the written manifest file.
    """
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
    manifest_file = MANIFESTS_DIR / f"{timestamp}_manifest.json"
    manifest_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return manifest_file


def append_log(entry: dict):
    """Append a summary entry to the cumulative workflow run log."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not LOG_FILE.exists():
        LOG_FILE.write_text("[]", encoding="utf-8")
    try:
        data = json.loads(LOG_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        data = []
    data.append(entry)
    LOG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
