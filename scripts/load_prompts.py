"""
load_prompts.py — Prompt loading utilities for the AI content workflow.

Prompts are stored as plain Markdown files under prompts/{content_type}/.
Each content type declares its prompt paths in config/content_types.json.
"""

import sys
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(relative_path: str) -> str:
    """Read a prompt file from the prompts/ directory by relative path.

    Args:
        relative_path: Path relative to prompts/, e.g. 'blog_post/draft_prompt.md'

    Returns:
        The prompt text, stripped of leading/trailing whitespace.

    Exits with a clear message if the file doesn't exist — this happens
    when a content type is registered in config but its prompts haven't
    been written yet.
    """
    prompt_file = PROMPTS_DIR / relative_path
    if not prompt_file.exists():
        content_type = relative_path.split("/")[0]
        sys.exit(
            f"Error: Prompt file not found: {prompt_file}\n"
            f"Create this file to enable the '{content_type}' content type."
        )
    return prompt_file.read_text(encoding="utf-8").strip()


def load_prompt_set(prompts: dict) -> dict:
    """Load all prompts for a content type in one call.

    Args:
        prompts: Dict mapping stage names to relative paths,
                 as defined in config/content_types.json.
                 e.g. {"research": "blog_post/research_prompt.md", ...}

    Returns:
        Dict mapping the same stage names to their loaded prompt text.
    """
    return {stage: load_prompt(path) for stage, path in prompts.items()}
