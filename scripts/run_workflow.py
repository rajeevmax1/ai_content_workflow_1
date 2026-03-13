"""
run_workflow.py — Orchestrates the 3-stage AI content workflow:
  1. Research brief  (research_prompt.md + job context → Claude)
  2. SEO outline     (outline_prompt.md  + research   → Claude)
  3. First draft     (draft_prompt.md    + outline    → Claude)

Job parameters (keyword, audience, tone, content_type, target_word_count)
are read from a JSON input file. Content type, prompt paths, and token
limits are resolved from config/content_types.json.

Usage:
    python scripts/run_workflow.py
    python scripts/run_workflow.py --input inputs/my_job.json
    python scripts/run_workflow.py --keyword "Best CRM tools for freelancers"

Requires ANTHROPIC_API_KEY in environment or .env file.
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime

import anthropic
from dotenv import load_dotenv

# Allow importing utilities from the same scripts/ directory
sys.path.insert(0, str(Path(__file__).resolve().parent))
from save_output import save_text, write_manifest, append_log
from load_prompts import load_prompt_set

load_dotenv()

BASE_DIR      = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = BASE_DIR / "inputs" / "sample_input.json"
CONFIG_FILE   = BASE_DIR / "config" / "content_types.json"

REQUIRED_FIELDS = {"keyword", "audience", "tone", "content_type", "target_word_count"}


def load_config() -> dict:
    """Load and return the content types configuration."""
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def load_job(path: Path) -> dict:
    """Load and validate the JSON input file.

    Exits with a clear message if the file is missing required fields
    or cannot be parsed.
    """
    try:
        job = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"Error: Could not parse {path}:\n  {e}")

    missing = REQUIRED_FIELDS - job.keys()
    if missing:
        sys.exit(
            f"Error: Missing required fields in {path}:\n"
            f"  {', '.join(sorted(missing))}"
        )
    return job


def build_context(job: dict) -> str:
    """Format job parameters as a structured context block.

    This block is prepended to every stage's user message so each prompt
    automatically receives the keyword, audience, tone, and word count
    without needing those values hardcoded in the prompt files.
    """
    return (
        f"Keyword          : {job['keyword']}\n"
        f"Target Audience  : {job['audience']}\n"
        f"Tone             : {job['tone']}\n"
        f"Target Word Count: {job['target_word_count']} words"
    )


def call_claude(
    client: anthropic.Anthropic,
    system_prompt: str,
    user_message: str,
    max_tokens: int,
) -> str:
    """Send a request to Claude and return the text response."""
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text


def main():
    parser = argparse.ArgumentParser(description="Run the AI content workflow.")
    parser.add_argument(
        "--input",
        default=str(DEFAULT_INPUT),
        help=f"Path to the JSON input file (default: {DEFAULT_INPUT.relative_to(BASE_DIR)})",
    )
    parser.add_argument(
        "--keyword",
        default=None,
        help="Override the keyword/topic from the input file (quick one-off runs)",
    )
    args = parser.parse_args()

    config = load_config()
    job    = load_job(Path(args.input))

    if args.keyword:
        job["keyword"] = args.keyword

    content_type_key = job["content_type"]
    if content_type_key not in config["types"]:
        sys.exit(
            f"Error: content_type '{content_type_key}' is not defined in "
            f"config/content_types.json.\n"
            f"Available types: {', '.join(config['types'].keys())}"
        )

    content_type    = config["types"][content_type_key]
    max_tokens      = content_type["max_tokens"]
    loaded_prompts  = load_prompt_set(content_type["prompts"])

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit("Error: ANTHROPIC_API_KEY not set. Add it to your .env file.")

    client    = anthropic.Anthropic(api_key=api_key)
    context   = build_context(job)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    print(f"Content type : {content_type['label']}")
    print(f"Keyword      : {job['keyword']}")
    print(f"Audience     : {job['audience']}")
    print(f"Tone         : {job['tone']}")
    print(f"Word count   : {job['target_word_count']}\n")

    # Stage 1 — Research brief
    print("Step 1/3 — Generating research brief...")
    research = call_claude(client, loaded_prompts["research"], context, max_tokens)
    research_file = BASE_DIR / "outputs" / "research" / f"{timestamp}_research.txt"
    save_text(research_file, research)
    print(f"  Saved: {research_file.relative_to(BASE_DIR)}")

    # Stage 2 — Outline (built on research)
    print("Step 2/3 — Generating outline...")
    outline_input = f"{context}\n\nResearch Brief:\n{research}"
    outline = call_claude(client, loaded_prompts["outline"], outline_input, max_tokens)
    outline_file = BASE_DIR / "outputs" / "outlines" / f"{timestamp}_outline.txt"
    save_text(outline_file, outline)
    print(f"  Saved: {outline_file.relative_to(BASE_DIR)}")

    # Stage 3 — First draft (built on outline)
    print("Step 3/3 — Generating first draft...")
    draft_input = f"{context}\n\nApproved Outline:\n{outline}"
    draft = call_claude(client, loaded_prompts["draft"], draft_input, max_tokens)
    draft_file = BASE_DIR / "outputs" / "drafts" / f"{timestamp}_draft.txt"
    save_text(draft_file, draft)
    print(f"  Saved: {draft_file.relative_to(BASE_DIR)}")

    # Write per-run manifest
    input_path = Path(args.input)
    manifest_data = {
        "manifest_version" : "1.0",
        "timestamp"        : timestamp,
        "input_file"       : str(input_path.relative_to(BASE_DIR))
                             if input_path.is_relative_to(BASE_DIR) else args.input,
        "content_type"     : content_type_key,
        "model"            : "claude-sonnet-4-6",
        "job": {
            "keyword"           : job["keyword"],
            "audience"          : job["audience"],
            "tone"              : job["tone"],
            "target_word_count" : job["target_word_count"],
        },
        "stages": {
            "research": {
                "stage"       : 1,
                "output_file" : str(research_file.relative_to(BASE_DIR)),
                "status"      : "success",
            },
            "outline": {
                "stage"       : 2,
                "output_file" : str(outline_file.relative_to(BASE_DIR)),
                "status"      : "success",
            },
            "draft": {
                "stage"       : 3,
                "output_file" : str(draft_file.relative_to(BASE_DIR)),
                "status"      : "success",
            },
        },
        "status": "success",
    }
    manifest_file = write_manifest(timestamp, manifest_data)
    print(f"  Manifest: {manifest_file.relative_to(BASE_DIR)}")

    # Append summary entry to the cumulative run log
    append_log({
        "timestamp"         : timestamp,
        "input_file"        : str(input_path.relative_to(BASE_DIR))
                              if input_path.is_relative_to(BASE_DIR) else args.input,
        "content_type"      : content_type_key,
        "keyword"           : job["keyword"],
        "audience"          : job["audience"],
        "tone"              : job["tone"],
        "target_word_count" : job["target_word_count"],
        "model"             : "claude-sonnet-4-6",
        "manifest"          : str(manifest_file.relative_to(BASE_DIR)),
        "files": {
            "research": str(research_file.relative_to(BASE_DIR)),
            "outline" : str(outline_file.relative_to(BASE_DIR)),
            "draft"   : str(draft_file.relative_to(BASE_DIR)),
        },
        "status": "success",
    })

    print("\nWorkflow complete.")


if __name__ == "__main__":
    main()
