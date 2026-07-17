# CLAUDE.md — case-study-resolution-equity

One node of the blaise-oss ecosystem, developed from the
`blaise-dev-workspace` meta-repo (checked out at
`repos/published-case-studies/case-study-resolution-equity/`).
Rules here win over workspace-level rules.

## What this repo is

The standalone home of the NYC 311 noise-complaint resolution-time
equity case study — extracted from `blaise-website`
`packages/python-showcase/` with full history (2026-07). A jellycell/uv
project: plain-text notebooks under `notebooks/`, hand-authored paper at
`manuscripts/MANUSCRIPT.md`, committed results under `artifacts/`.

- Stack: Python 3.12, uv (never pip), jellycell, factor-factory,
  nyc311, nyc-geo-toolkit (real community-board centroids).
- Run: `uv sync`, then `uv run jellycell run notebooks/<nb>.py` in
  order (first run refetches the Socrata sample into `data/cache/`;
  needs network).
- Render/lint/view: `uv run jellycell render|lint|view`.

## Publishing contract

`manuscripts/MANUSCRIPT.md` is the source of truth for the published
post at https://blaiseoss.com/posts/resolution-equity. The site MDX is
GENERATED — never edit it there. To publish a revision:

1. Land the change here (manuscript, notebooks, regenerated artifacts).
2. From the workspace root: `./scripts/sync-case-study.sh resolution`
   (two cross-referenced commits: this repo first, then blaise-website).

The live post NEVER updates on its own — until step 2 runs, blaiseoss.com
serves the previous revision. `./scripts/sync-case-study.sh --check` (from
the workspace root) reports drift for all three posts.

`manuscripts/AUDIT.md` is PUBLISHED to the post's appendix — keep it
public-suitable. Write citations as plain APA text — the sync script is
the only linker (anchors `#ref-lastname<year>`, no hyphen) and validates
every anchor. Don't hard-wrap hyphenated words across lines.
`FINDINGS.md`, tearsheets, and `artifacts/` are regenerated — never
hand-edit them.
