# Technical Reference — AI Content Workflow

> For a business-facing overview of this project, see [README.md](../README.md).

---

## How It Works

```
inputs/sample_input.json  (keyword, audience, tone, content_type, target_word_count)
        │
        ▼
config/content_types.json  →  resolves prompt paths + max_tokens for the content_type
        │
        ▼
┌──────────────────────┐
│  Stage 1: Research    │  blog_post/research_prompt.md + topic → Claude
│  SEO intent           │  → AEO opportunities (snippet targets, PAA)
│  AEO/GEO signals      │  → GEO signals (citation-worthy claim hooks)
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  Stage 2: Outline     │  blog_post/outline_prompt.md + research → Claude
│  H2/H3 structure      │  → sections tagged [SEO] [AEO] [GEO]
│  Snippet targets      │  → featured snippet targets + FAQ schema
│  GEO anchors          │  → citable claim placeholders
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  Stage 3: Draft       │  blog_post/draft_prompt.md + outline → Claude
│  Answer-first AEO     │  → 40–50 word section openers for snippets
│  Citable GEO claims   │  → specific, attributable statements
└────────┬─────────────┘
         │
         ▼
outputs/                  ← timestamped .txt files
logs/workflow_runs.json   ← run history with content_type, model, and file paths
```

Each stage feeds its output into the next as context. The outline is built on
the research, and the draft is built on the outline.

---

## Architecture

- **Config-driven** — content types, prompt paths, and token limits are declared in `config/content_types.json`; the orchestrator reads them at runtime with no hardcoded assumptions
- **Chained prompts** — three specialised system prompts where each stage's output becomes the next stage's input
- **Orchestrator + utility split** — `run_workflow.py` handles flow control; `save_output.py` handles all file I/O and logging
- **JSON input file** — all job parameters (keyword, audience, tone, content_type, target_word_count) live in one file; `--input` flag lets you point to any job file at runtime

---

## Project Structure

```
ai-content-workflow/
├── config/
│   └── content_types.json         # Content type registry: prompts, max_tokens, labels
├── docs/
│   └── technical.md               # This file
├── inputs/
│   └── sample_input.json          # Job parameters: keyword, audience, tone, content_type, word count
├── prompts/
│   ├── blog_post/                 # Prompts for long-form SEO/AEO/GEO articles
│   │   ├── research_prompt.md
│   │   ├── outline_prompt.md
│   │   └── draft_prompt.md
│   ├── category_page/             # Add prompts here to enable category_page type
│   └── product_description/       # Add prompts here to enable product_description type
├── scripts/
│   ├── run_workflow.py            # Main orchestrator (reads config, calls Claude)
│   └── save_output.py             # File I/O and logging utilities
├── outputs/
│   ├── research/                  # Research briefs (timestamped)
│   ├── outlines/                  # SEO/AEO/GEO outlines (timestamped)
│   ├── drafts/                    # First drafts (timestamped)
│   └── manifests/                 # Per-run manifest JSON files (timestamped)
├── logs/
│   └── workflow_runs.json         # Log of every workflow run
├── .env.example                   # Environment variable template
└── requirements.txt
```

---

## Security

### How credentials are protected

| Layer | What it does |
|---|---|
| `.env` in `.gitignore` | Prevents the secrets file from being staged at all |
| `.env.*` in `.gitignore` | Covers variants: `.env.local`, `.env.production`, `.env.development`, etc. |
| `.env.example` tracked | Documents required variables with a placeholder — safe to commit |
| `hooks/pre-commit` | Scans staged additions for credential patterns and blocks the commit if found |

The real key lives only in your local `.env` file, which is never tracked.

### Installing the pre-commit hook

Run once after cloning the repo:

```bash
# Option 1 — copy (manual update needed if the hook changes)
cp hooks/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit

# Option 2 — symlink (auto-updates when hooks/pre-commit changes in the repo)
ln -s ../../hooks/pre-commit .git/hooks/pre-commit
```

The hook scans every staged addition for Anthropic API key patterns
(`sk-ant-...`) and blocks the commit if a match is found. It also blocks
`.env` variant files from being committed even if `.gitignore` is bypassed.

To add patterns for other services (e.g. OpenAI, Stripe), extend the
`CREDENTIAL_PATTERNS` variable at the top of `hooks/pre-commit`.

### Testing the hook

```bash
# Verify the hook runs on commit
echo 'TEST_KEY=sk-ant-api03-fakekey1234567890' >> scripts/run_workflow.py
git add scripts/run_workflow.py
git commit -m "test"
# Expected: commit blocked with a message pointing to run_workflow.py

# Clean up
git restore scripts/run_workflow.py
```

---

## Setup

**1. Clone the repo and create a virtual environment**

```bash
git clone https://github.com/your-username/ai-content-workflow.git
cd ai-content-workflow
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Add your Anthropic API key**

```bash
cp .env.example .env
# Open .env and replace the placeholder with your actual key
```

---

## Running the Workflow

**1. Edit the input file**

All job parameters live in `inputs/sample_input.json`:

```json
{
  "keyword"           : "How to use email marketing for e-commerce businesses",
  "audience"          : "E-commerce store owners looking to grow repeat purchases",
  "tone"              : "practical, conversion-focused, friendly",
  "content_type"      : "blog_post",
  "target_word_count" : 1200
}
```

| Field | Required | Description |
|---|---|---|
| `keyword` | Yes | The primary topic or search keyword |
| `audience` | Yes | Who the content is written for |
| `tone` | Yes | Writing style (e.g. "professional", "conversational, friendly") |
| `content_type` | Yes | Must match a key in `config/content_types.json` |
| `target_word_count` | Yes | Target length passed to each stage as context |

**2. Run the workflow**

```bash
# Use the default input file
python scripts/run_workflow.py

# Point to a different job file
python scripts/run_workflow.py --input inputs/my_job.json
```

**3. Expected terminal output**

```
Content type : Blog Post
Keyword      : How to use email marketing for e-commerce businesses
Audience     : E-commerce store owners looking to grow repeat purchases
Tone         : practical, conversion-focused, friendly
Word count   : 1200

Step 1/3 — Generating research brief...
  Saved: outputs/research/20260312_091530_research.txt
Step 2/3 — Generating outline...
  Saved: outputs/outlines/20260312_091530_outline.txt
Step 3/3 — Generating first draft...
  Saved: outputs/drafts/20260312_091530_draft.txt

Workflow complete.
```

Each run is appended to `logs/workflow_runs.json` with all job parameters,
the model used, and the output file paths.

---

## Adding a New Content Type

1. **Register it in `config/content_types.json`:**

```json
"landing_page": {
  "label": "Landing Page",
  "description": "Conversion-focused landing page for a specific offer",
  "prompts": {
    "research": "landing_page/research_prompt.md",
    "outline": "landing_page/outline_prompt.md",
    "draft":   "landing_page/draft_prompt.md"
  },
  "max_tokens": 1200
}
```

2. **Create the prompt files** at the paths declared above inside `prompts/`.

3. **Set `content_type` in your input file:**

```json
{ "content_type": "landing_page", ... }
```

4. **Run it:**

```bash
python scripts/run_workflow.py --input inputs/landing_page_job.json
```

If the prompt files are missing, the workflow exits with a clear message
pointing to exactly which file needs to be created.

---

## Content Types

| Type | Label | Status | max_tokens |
|------|-------|--------|-----------|
| `blog_post` | Blog Post | Ready | 2048 |
| `category_page` | Category Page | Prompts needed | 1024 |
| `product_description` | Product Description | Prompts needed | 800 |

---

## Customising the Prompts

Each content type's prompts live in `prompts/{type}/` and control what Claude
produces at each stage. Edit them to adjust tone, output format, or the
balance between SEO, AEO, and GEO objectives.

| Prompt | Controls |
|--------|----------|
| `research_prompt.md` | Search intent, audience, subtopics, AEO opportunities, GEO signals, keywords |
| `outline_prompt.md`  | Title, meta, H2/H3 structure with [SEO/AEO/GEO] tags, snippet targets, FAQ, GEO anchors |
| `draft_prompt.md`    | Answer-first structure, snippet bait, citable claim language, FAQ format, tone |

---

## Manifest Schema

Each run produces a self-contained manifest file at
`outputs/manifests/{timestamp}_manifest.json`:

```json
{
  "manifest_version" : "1.0",
  "timestamp"        : "20260312_091530",
  "input_file"       : "inputs/sample_input.json",
  "content_type"     : "blog_post",
  "model"            : "claude-sonnet-4-6",
  "job": {
    "keyword"           : "Your keyword here",
    "audience"          : "Your target audience",
    "tone"              : "professional, practical",
    "target_word_count" : 1500
  },
  "stages": {
    "research": { "stage": 1, "output_file": "outputs/research/20260312_091530_research.txt", "status": "success" },
    "outline":  { "stage": 2, "output_file": "outputs/outlines/20260312_091530_outline.txt",  "status": "success" },
    "draft":    { "stage": 3, "output_file": "outputs/drafts/20260312_091530_draft.txt",       "status": "success" }
  },
  "status": "success"
}
```

## Log Schema

`logs/workflow_runs.json` is a lightweight cumulative index — one entry per
run. Each entry points to the manifest for full details:

```json
{
  "timestamp"         : "20260312_091530",
  "input_file"        : "inputs/sample_input.json",
  "content_type"      : "blog_post",
  "keyword"           : "Your keyword here",
  "audience"          : "Your target audience",
  "tone"              : "professional, practical",
  "target_word_count" : 1500,
  "model"             : "claude-sonnet-4-6",
  "manifest"          : "outputs/manifests/20260312_091530_manifest.json",
  "files": {
    "research": "outputs/research/20260312_091530_research.txt",
    "outline" : "outputs/outlines/20260312_091530_outline.txt",
    "draft"   : "outputs/drafts/20260312_091530_draft.txt"
  },
  "status": "success"
}
```

---

## Tech Stack

- **Python 3.11+**
- **[Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)** — Claude API access
- **[python-dotenv](https://github.com/theskumar/python-dotenv)** — environment variable management
- **Model:** `claude-sonnet-4-6`
