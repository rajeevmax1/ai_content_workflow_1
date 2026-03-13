# AI Content Workflow

An AI-assisted content production system that takes a topic and delivers a
research brief, structured outline, and publication-ready first draft —
built for consistent, scalable publishing across multiple content formats.

Powered by Claude (Anthropic). Optimised for SEO, AEO, and GEO.

> **Developers and technical reviewers:** see [docs/technical.md](docs/technical.md)
> for setup instructions, architecture notes, CLI usage, and prompt customisation.

---

## The Problem

Producing high-quality content at scale is slow and expensive. A single
well-researched blog post takes 4–6 hours from brief to first draft. At
typical freelance rates, consistent publishing quickly becomes a five-figure
annual line item — before editing, optimisation, or promotion.

This workflow compresses that production timeline without reducing output
quality or search performance.

---

## What You Get

Each run of this workflow produces three structured deliverables:

| Deliverable | What it contains |
|---|---|
| **Research Brief** | Search intent, target audience, key subtopics, featured snippet opportunities, citation signal hooks, and keyword targets |
| **Content Outline** | Working title, meta description, H1/H2/H3 structure tagged by search objective, FAQ items, and CTA recommendation |
| **First Draft** | Full article written to the outline — answer-first structure for snippet capture, precise language for AI citation, and inline editor notes where sources need verification |

Every file is timestamped and saved automatically. Every run is logged with
the content type, topic, model, and output paths.

---

## Built for Modern Search

Content from this workflow is structured for three search environments:

**SEO — Search Engine Optimisation**
Keyword integration, heading hierarchy, meta description, and internal link
hooks built into the outline before a word of body copy is written.

**AEO — Answer Engine Optimisation**
Every section opens with a concise, self-contained answer engineered for
featured snippet extraction and People Also Ask placement. FAQ sections are
formatted for FAQ schema markup.

**GEO — Generative Engine Optimisation**
Content includes specific, verifiable claims structured to be cited by
AI-powered engines — Google AI Overviews, Bing Copilot, Perplexity. Vague
or unattributed statements are flagged inline for the editor to verify
before publishing.

---

## How the Workflow Runs

```
  Topic input
      │
      ▼
  Stage 1 — Research Brief
  Analyses the topic for search intent, audience profile, key subtopics,
  featured snippet opportunities, and citation signal hooks.
      │
      ▼
  Stage 2 — Content Outline
  Builds a fully structured outline from the research — headings tagged
  by search objective, snippet targets, FAQ schema items, GEO anchors.
      │
      ▼
  Stage 3 — First Draft
  Writes from the approved outline using answer-first structure and
  precise, citable language. Flags sourcing requirements for the editor.
      │
      ▼
  Outputs saved  ·  Run logged
```

Each stage passes its output into the next as context — the outline is
grounded in the research, and the draft stays true to the outline.

---

## Content Types

Each content type runs its own set of prompts, calibrated to the format's
purpose, length, and search objective. Adding a new type requires only a
configuration entry and a new prompt set — no changes to the core workflow.

| Content Type | Purpose | Status |
|---|---|---|
| Blog Post | Long-form informational and commercial articles | Available |
| Category Page | E-commerce and site category landing pages | In development |
| Product Description | Short-form conversion-focused product copy | In development |

---

## Sample Output

A complete example run is available in the repository.

**Topic:** *How AI content workflows improve SEO publishing for small businesses*

| Stage | File |
|---|---|
| Research Brief | [outputs/research/20260310_090000_research.txt](outputs/research/20260310_090000_research.txt) |
| Content Outline | [outputs/outlines/20260310_090000_outline.txt](outputs/outlines/20260310_090000_outline.txt) |
| First Draft | [outputs/drafts/20260310_090000_draft.txt](outputs/drafts/20260310_090000_draft.txt) |

The research file identifies featured snippet targets and GEO signal
opportunities. The outline tags each section by its primary search objective.
The draft implements answer-first structure throughout and marks every
statistic that requires an editorial source check before publication.

---

## Getting Started

This workflow requires Python 3.11+ and an Anthropic API key.

**For technical teams** — full setup instructions are in
[docs/technical.md](docs/technical.md).

**For non-technical teams** — this system is designed to be integrated into
an existing content production stack by a developer. The prompts, content
types, output formats, and search objectives are all configurable without
touching the codebase.

---

## Built With

- **[Claude](https://www.anthropic.com) (Anthropic)** — `claude-sonnet-4-6`, used across all three generation stages
- **Python 3.11+** — workflow orchestration, file management, and run logging
- **Anthropic Python SDK** — API integration

---

*For setup support, prompt customisation, or integration questions, refer to
[docs/technical.md](docs/technical.md).*
