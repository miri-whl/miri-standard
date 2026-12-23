# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repository Is

The Miri Standard: multi-language packaging standards that make software artifacts (Python wheels, CLIs, eventually Go
modules and Rust crates) legible to AI agents — structured metadata, identity/vulnerability signaling, lifecycle and
deprecation contracts. It is a **documentation and specification repo**: there is no application code, build, or test
suite. The deliverables are markdown specifications, JSON Schemas, and a sample SDK. Python 3 one-liners are used for
verification scripting.

## CI and Local Verification

A pre-commit hook mirroring CI ships in `.githooks/` — enable with `git config core.hooksPath .githooks` (do this
first in a fresh clone). CI (`.github/workflows/ci.yml`) runs five jobs; all must pass.

**CI does not call `make check`** — it runs the gates as individual steps. A validator wired into `make check`
and not added to `ci.yml` therefore gates nothing on a pull request, which has happened four times in this
repository. `make ci-coverage` compares the two lists and fails when one is ungated, so adding a gate to
`make check` now forces the matching CI step in the same change. Three targets are run in CI by a pinned action
rather than by `make` (`lint`, `spell`, `links`) and are listed in `tools/check_ci_coverage.py`.

The individual commands:

```bash
# Markdown lint — same ruleset as CI (config: .markdownlint.json)
npx -y markdownlint-cli@0.41.0 "**/*.md"

# Spell check (config: .cspell.json — add new legitimate jargon/proper nouns to its words list)
npx -y cspell@8 "**/*.md" --no-progress

# Link check runs in CI (gaurav-nelson action, config .markdown-link-check.json).
# Locally, at minimum verify relative links resolve:
python3 -c "
import re, pathlib
for md in pathlib.Path('.').rglob('*.md'):
    for _, t in re.findall(r'\[([^\]]*)\]\(([^)]+)\)', md.read_text()):
        if not t.startswith(('http','mailto:','#')) and not (md.parent/t.split('#')[0]).resolve().exists():
            print(md, t)"
```

Lint rules that shape writing here: prose is hard-wrapped at **120 chars** (MD013; tables and code blocks are exempt),
code fences need a language, no emphasis-only lines as headings, no links to files that don't exist yet — planned
documents are listed as **plain text** with a *(Planned)* marker, never as links (the CI link checker fails on them).
`gnu.org`, `opensource.org` and `json-schema.org` URLs are in the link-checker ignore list: each answers
200 from an ordinary connection and 403 to GitHub's runners. Add a host there only after confirming that
with `curl` — a genuinely dead link looks the same in CI.

Validate schema/example changes together:

```bash
python3 -m venv /tmp/v && /tmp/v/bin/pip -q install jsonschema
/tmp/v/bin/python -c "
import json, jsonschema
schema = json.load(open('schemas/lifecycle-v1.json'))
jsonschema.Draft7Validator.check_schema(schema)
jsonschema.validate(json.load(open('examples/sample-sdk/src/weather_sdk/agent-metadata/lifecycle.json')), schema)"
```

Verify checklist weights after editing a linter checklist (each must sum to exactly 100):

```bash
python3 -c "
import re
for f, p in [('standards/python/linter-checklist.md','MIRI-PY'), ('standards/cli/linter-checklist.md','MIRI-CLI'),
             ('standards/mcp/linter-checklist.md','MIRI-MCP')]:
    w = re.findall(r'^\| ' + p + r'-\d+ \|.*\| (\d+) \|$', open(f).read(), re.M)
    print(f, sum(map(int, w)))"
```

## Architecture: How the Documents Fit Together

Each artifact type gets a parallel suite under `standards/<type>/`. Python (`standards/python/`), CLI
(`standards/cli/`) and MCP (`standards/mcp/`, new at 0.10.0) are developed; Go and Rust are scope-sketch READMEs
deliberately mapping "what the ecosystem already provides" vs "what Miri adds". Two documents belong to no suite
because more than one family's artifacts speak them: `standards/error-envelope.md` (the shared failure response)
and `standards/families.md` (which family judges what, and how several are read together).

A suite has four layers that must stay coherent when any one changes:

1. **Core specs** — Python: `miri-python-wheel-extensions.md` + `miri-agent-metadata-specification.md` (the `agent-metadata/`
   directory in wheels); CLI: `cli-lifecycle-specification.md` (`--describe`, `check-update`, `changelog --since`,
   per-flag `lifecycle` blocks); MCP: `mcp-conformance.md` (tool annotations, `outputSchema`, workspace
   confinement, the plan-and-token gate). Plus `lifecycle-security-metadata.md` (Python) defining `lifecycle.json`.
   The MCP suite is **behavioral**: every rule is decided by starting the server and watching it, so it has no
   metadata document of its own. Its one schema dependency is `command_line` in `describe-v2.json`, which §3.2
   uses to decide whether a server has a command-line twin at all; everything else it judges from the running
   server.
2. **JSON Schemas** (`schemas/*.json`, Draft-07) — one per metadata file. `lifecycle-v1.json` is shared across
   languages. A spec's example JSON, its schema, and the sample SDK copy
   (`examples/sample-sdk/src/weather_sdk/agent-metadata/`) must validate together.
3. **Linter checklists** (`linter-checklist.md` per suite) — numbered checks `MIRI-PY-NNN` / `MIRI-CLI-NNN` /
   `MIRI-MCP-NNN` with
   weights summing to exactly 100. **IDs are never renumbered**; retired checks are marked withdrawn and weight is
   redistributed. Every conformance rule added to a spec should get a check here. Each check's authoritative
   definition is a YAML file in `standards/<target>/checks/` (schema: `schemas/check-v3.json`) carrying the
   canonical severity and violation unit for health scoring — the markdown table is the derived rendering;
   keep IDs/levels/weights coherent between the two when editing either.
4. **Artifact lifecycles** (`artifact-lifecycle.md` per suite) — stage tables + a figure per lifecycle. The PDFs
   in `assets/` are generated renderings; the markdown is the source of truth — run `make lifecycle-pdf` (it
   reuses the site's own renderer and stylesheets, and needs Chrome) when a lifecycle document changes.

Every figure in the repository is a committed SVG under `assets/figures/`, drawn by `tools/build_figures.py` and
referenced from markdown as an ordinary image so GitHub and the site show the same file. Figures are typographic
rather than boxes-and-arrows and use the site's own tokens; there is no diagram language in the pipeline. Several
state a check count read from the YAML at draw time, so `make figures` redraws them and `make figures-current`
(part of `make check`) fails when a committed figure disagrees with the corpus.

Background research lives in `standards/cli/landscape-and-prior-art.md` and `update-and-vulnerability-signaling.md`;
specs cite these by section, so section numbers there are load-bearing.

## Recurring Design Principles (apply to new spec work)

- **Declare sources, not verdicts.** Artifacts never claim "no vulnerabilities" or embed computed state; they declare
  identity (purl) and pointers to live sources (OSV-format `advisory_sources`, `update_check`). Verdicts are computed
  by consumers at call time.
- **Reuse the existing stack.** Identity is purl; advisories are OSV records; SBOMs follow PEP 770 (wheels) or
  CycloneDX/SPDX (CLIs). Miri defines no parallel formats.
- **Same shape for open source and private.** Private artifacts differ only in *values* (private purl namespace,
  internal OSV endpoint), never in structure. Every spec has parallel "Open Source" and "Private and Internal"
  sections.
- **Schema as data, derived outputs.** One source generates human docs and machine metadata (`--help` and `--describe`
  from one struct; `migration-guide.json` from PEP 702 markers). Never specify parsing one derived output to produce
  another.
- **Deprecation coherence.** Markers, changelog, and removals must agree; no silent removals. Two-phase lifecycle:
  `deprecated_since` → grace period → `removed_in`, always with `replacement`.
- **Citation trail.** Every normative statement cites the standard it derives from (PEP, RFC, POSIX/GNU, OSV, K8s
  policy). Community practice with no normative authority (clig.dev, anc.dev, Agent-First CLI) is marked
  *(informative)*.

## Conventions

- Spec headers: `*Specification Version: X.Y-draft*` / `*Status: Draft*` / `*Created: YYYY*` (note the trailing periods
  inside emphasis where lint requires them).
- Commit messages use `feat:` / `fix:` / `chore:` prefixes.
- The top-level `standards/README.md` indexes every spec (sections per language + a Draft Standards list); per-suite
  READMEs index their own directory. New documents must be added to both.
- `.vscode/settings.json` (muted-gold workspace theme) is intentionally committed; the rest of `.vscode/` is ignored.
- The project name collides with Miri, the Rust UB interpreter — `standards/rust/README.md` carries the disambiguation
  note; keep it when touching Rust material.

## Working in this repo

### Memory bank

Session-persistent project context lives in `memory-bank/` (git-tracked). At the start of any non-trivial session,
read `memory-bank/activeContext.md` and `memory-bank/progress.md` first — they hold current focus, recent decisions,
the roadmap, and known issues. The foundation files (`projectbrief.md`, `productContext.md`, `systemPatterns.md`,
`techContext.md`) explain what the repo is and how it fits together. Update `activeContext.md` when direction changes
or a decision is made, and `progress.md` when something ships or a new risk appears; when the user says **update
memory bank**, review every file. Track discrete workstreams as files under `memory-bank/tasks/` (start from
`memory-bank/tasks/task-template.md`) and move finished ones to `memory-bank/archive/`. This is a public repo — keep
these files free of internal-only notes, private paths, and anything off-message from the project's public posture.
`memory-bank/` and `.claude/` are excluded from **cspell** only (`.cspell.json` `ignorePaths`). They ARE linted by
markdownlint and ARE link-checked, so their prose has to satisfy both — write cross-references as plain
backticked paths rather than markdown links, and match the repo's emphasis style (`_word_`, MD049). Note
`.markdownlintignore` does **not** exclude them despite its contents: that file is a markdownlint-cli **v1**
feature and this repo runs cli2, which only honours `#`-prefixed negated globs. Do not add a path there
expecting it to take effect.

### Skills

Project skills live in `.claude/skills/`. Load the matching one before the relevant work: `docs` for any prose/spec
writing or review (it encodes the house style and the exact markdownlint/cspell/link rules CI gates on);
`check-authoring` for adding, editing, or withdrawing a `standards/<target>/checks/*.yaml` definition;
`schema-governance` for JSON Schema changes, check-weight/checklist edits, example validation, and the site
generator (the weights-sum-to-100 and schema-enforces-the-spec invariants live there); `glossary` before
introducing a defined term, changing a closed vocabulary, or renaming anything, since `docs/glossary.md` is derived
from the specs and `make consistency` gates the parts of that derivation a machine can see. Three skills check the
English with arghos: `prose-check` for any prose change (AI-voice tells, clarity, flow; free and offline, plus paid
brief and panel reviews), `site-check` for auditing the generated site and fixing it in the sources, and
`rewrite-to-brief` for writing or reworking a long piece such as a blog post against an approved brief.
