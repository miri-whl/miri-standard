# Task: Release 0.10.0

_Status: built, awaiting merge and tag — 2026-12-22._

All of the scope below is written and `make check` is green. What remains is procedural: merge
`feat/artifact-kind`, tag 0.10.0, and answer and close issues 30, 31, 32, 35, 36 and 37. Issue 33 (`MIRI-MCP`)
stayed out of scope and is 0.11.0. Archive this file once the tag is pushed.

## Goal

Answer the six proposals the reference linter's maintainers filed (issues #30 to #36, umbrella #34), ship the
accepted ones, and publish the check-families map so a project can tell which families judge it. The release also
carries the two surface fixes that have sat unreleased on `main` since 2026-11-10.

## Scope

- In scope: issues #30, #31, #32, #35 and #36; the families page; the lint-report artifact SHOULD; the overview
  docs fixes; the unreleased commit `3dbb3c9`.
- Out of scope: issue #33 (`MIRI-MCP`), which waits on a first draft of its check definitions. It is 0.11.0.
- Out of scope: anything in the linter repo. The standard owns the IDs, definitions, levels and conditions; the
  linter implements them.

## Version and the unreleased commit

`3dbb3c9` ("two surface MUSTs that no check scored") is on local `main`, one commit ahead of `origin/main`, and
carries a `## 0.9.1 — unreleased` heading. **Fold it into 0.10.0 and mark it BREAKING**, rather than releasing it
as a patch. `MIRI-SURFACE-030` now fires on a capped response that omits `matched`, so a surface that passed
before can fail now; the versioning policy at the top of `CHANGELOG.md` reserves a patch for fixes and
clarifications and says that under 0.x a minor may carry a breaking change when its entry names it. Renaming the
heading is the first step below.

## What 0.10.0 contains

| Item | Source | Breaking |
|---|---|---|
| `MIRI-SURFACE-030` requires `matched`; `MIRI-SURFACE-010` refuses a payload on an absent response | `3dbb3c9` | **Yes** |
| Nine stale check counts in the overview pages | #36, plus four found in the same sweep | No |
| The check-families map | `standards/families.md` | No |
| The five error codes are a floor, and how a tool adds its own | #30 | No |
| `cli-describe-v2` with `uses_model`, `open_world`, `error_codes` | #32 | No |
| A declared `artifact_kind`, five `MIRI-PY` checks conditional on a library | #31 | **Yes**, if `lifecycle-v1` is amended |
| Applicability, one grade per family, and the gate | #35 | No |
| A lint report SHOULD record the judged artifact's SHA-256 and filename | #34 | No |

## Disposition, proposal by proposal

### #36 and the stale counts: done in this branch

The five the issue names are real, verified at the lines it gives. A sweep of the same pages found four more that
it missed: `standards/README.md:105`, `standards/python/README.md:28` and `README.md:132` each said 40 Python
checks where 43 are active, and `standards/python/linter-checklist.md:10` gave the ID range as `001…043` where the
files run to `045` with two withdrawn. All nine are fixed here. Note that `consumer-conformance.md:164` is inside
a mermaid fence, so the committed rendering must be regenerated or the site falls back to printing the source.

### #30, error codes: accept the floor, decline two of the seven items

Accept items 1, 2 and 3. The spec is already contradicted by its own check: `MIRI-CLI-013.yaml:37` tells a tool to
"assign UPPER_SNAKE codes from a closed, documented set" and gives `AUTH_EXPIRED` and `RESOURCE_NOT_FOUND` as
examples, while the table at `cli-lifecycle-specification.md:99-105` is silent on whether a tool may add any. The
check has been right and the spec has been incomplete.

**Decline item 4.** Promoting `RESOURCE_NOT_FOUND` and `INTERNAL` into the standard table is not the same as
permitting them. The spec's next sentence is that "a defined code carries an obligation to raise it", so listing
them would oblige every conforming CLI to raise both, on the evidence that two tools happen to use them. The floor
plus the extension rule already lets those two tools keep their codes and lets a third tool recognize them.

**Answer item 5 yes.** `CONFIRMATION_REQUIRED` covers an MCP tool called without its plan's confirm token. The
code's meaning is that a destructive action needs explicit confirmation and the caller must supply it, and a plan
token is that confirmation. Say so in whatever section ends up owning the table (see #33 below), not in a sentence
that binds a server to the CLI spec.

Accept item 6, `legacy_code` for one minor release, as a SHOULD.

**Item 7 is already settled, and the real gap is larger.** `cli-describe-v1.json:9-11` already pins
`schema_version` to a string matching `^[0-9]+$`, and its description records that it was pinned because three
surfaces had diverged. A tool emitting the integer `1` in its describe document is already non-conforming. But the
**error envelope has no schema at all**: `cli-describe-v1.json` defines no `error` object, and the only envelope
schema in `schemas/` is the Discovery Contract's. The envelope lives in prose and one example, and `MIRI-CLI-013`
judges it by rule. That is the shape the standard has corrected twice before, most recently for
`AGENT_EXAMPLES.json` at 0.8.0. Propose `cli-error-v1.json` in this release.

### #32, cli-describe-v2: accept, and split the clarification out

Accept the three fields. `cli-describe-v1.json:134,148` closes both the flag and the command objects with
`additionalProperties: false`, so there is no way to add them without a new version.

**Split the `destructive` clarification into v1 now.** Saying that "runs untrusted code" includes running the
project's own build or setup code changes a description, not a shape. It can ship against v1 immediately, and it
is the half that catches a real defect: a tool marked read-only that executed a project's `setup.py`. Making it
wait for v2 would delay the only part of the proposal with a known victim.

### #31, artifact_kind: accept; the schema question is the real decision

The five checks are MUST and non-conditional today (`MIRI-PY-007`, `008`, `014`, `015`, `036`, weights 5, 4, 5, 5
and 3). Making them conditional disturbs no weight sum, because `conditional` excludes a check from numerator and
denominator alike (`check-v3.json`), and the family still sums to 100 for a library.

The decision is where `artifact_kind` lives. `lifecycle-v1.json` is closed, so a document carrying the field fails
every validator pinned to 0.9.0. Two options: amend `lifecycle-v1` and mark the release BREAKING, or publish
`lifecycle-v2` and freeze v1. **Recommend amending v1**, following 0.8.0, which shipped seven
`additionalProperties: false` additions in a minor with BREAKING named. A second schema version for one additive
field doubles what every consumer must handle, and the one pinned consumer re-syncs by commit.

Check the `fires_when` wording carefully when it is written. "The artifact is a library" must be decidable from
the artifact alone: absent `lifecycle.json`, or absent field, means library, which is the current behavior and
keeps every existing wheel scoring as it does now.

### #35, applicability and the verdict: accept 2 and 3, and rule on 1

Items 2 and 3 restate positions the standard already holds. `standards/consumption/README.md:24-25` gives the
reason for separate scores, and `standards/cli/linter-checklist.md:41-47` already says a forfeited MUST leaves
conformance undetermined and that undetermined is not non-conformance. Writing them once, where a product with
several artifacts can find them, costs nothing and stops each linter inventing its own gate.

Item 1 is the open ruling. **Recommend a declaration**, for the reason the standard gives everywhere else: an
artifact declares and a consumer computes. A flag makes a verdict depend on who ran the linter, and discovery has
to guess where to look. The declaration should be the same mechanism as #31's `artifact_kind`, not a second one.
That also answers the comment on #33 about how its check 2 learns that a product ships a CLI.

### #33, MIRI-MCP: 0.11.0, but answer two structural questions now

The family waits on its check definitions. Two things it needs from the standard can be settled in 0.10.0 so the
draft can be written against them:

1. **Where the error code table lives.** It is in the CLI spec today, so a server shipping no command line would
   be bound to a document about command lines. Move it to a section both families cite.
2. **How check 2 knows the product ships a CLI.** Answered by #35 item 1 above.

Two drafting constraints to pass on: every family's weights sum to exactly 100, so the 11 checks need weights
before they can be scored; and several of the proposed checks run the server, which means they declare the
`execution` capability and forfeit when a run cannot provide it.

### The lint report SHOULD

`lint-report-v1.json`'s `artifact` object is `additionalProperties: true` and declares **no properties at all**,
so a report may carry anything there and a reader can rely on nothing. Declare `sha256` and `filename` as optional
properties, keep the object open, and add the SHOULD to the checklist prose.

## Round two: where a product without a wheel declares

The implementers accepted the dispositions above and found a gap in the #35 recommendation. `artifact_kind` lives
in `lifecycle.json`, which lives inside a wheel. A Go or Rust command line has `--describe` and no `lifecycle.json`;
an MCP server with no command line has neither. So "declare it the same way as `artifact_kind`" does not reach two
of the four kinds of project.

**The ruling: each artifact type keeps its own declaration document, and the document shape is shared.**

| Artifact | Declaration document | Transport |
|---|---|---|
| A wheel | `agent-metadata/lifecycle.json` | A file inside the wheel |
| A command line | The describe document | `--describe` on argv |
| An MCP server | The same describe document | A reserved read-only MCP tool |

Serving the describe document over MCP needs no new vocabulary. The Discovery Contract §6 already reserves
`miri_*` tool names for its own operations, so a reserved tool is the established way for this standard to put a
document on an MCP transport. `MIRI-MCP` names the tool when it is drafted; the document is the one `--describe`
returns.

**Rename the schema at v2, because that is the only moment it is free.** A server that ships no command line
should not validate against a file called `cli-describe`, for the same reason the error code table is moving out
of the CLI specification. Adopting v2 already requires a tool to change its `$schema` string, so the new `$id`
costs nothing extra then and would cost a second migration later. `cli-describe-v1.json` stays published and
frozen.

**Error codes follow the document.** `error_codes` from #32 is a field of the describe document, so a command line
declares its codes through `--describe` and a server declares the same way. No second mechanism for servers.

**Products are joined by purl, not by a new field.** `cli-describe-v1.json` already requires `identity.purl` and
already describes it as the join key. A command line and a server from one distribution carry the same purl, which
is how a linter given both can tell they are one product, and is what #33's check 2 needs. This covers all four
kinds of project in `standards/families.md`. A product that distributes its artifacts through different channels
would carry different purls and would need an explicit companion declaration; none exists yet, so none is
specified. Declining an addition until something needs it is the same call the standard made on `indexed` at
0.9.0.

## Round two: four rulings for the MIRI-MCP draft

Measured against a real server by the implementers, and settled here so the draft is written against them.

1. **Gate what is costly, not what writes.** Level 2 applies to a tool that spends, runs project code, or is
   marked `destructiveHint: true`. A non-destructive write inside the workspace needs no token: it is still
   confined by check 5 and still labelled honestly by checks 1 and 3. A gate on every write becomes routine, and a
   gate that is routine is one people click through.
2. **An omitted hint is not declared.** MCP supplies a default, and a default cannot be told apart from a server
   that never considered the question. This is the rule the standard already applies to `truncated` and `matched`
   in Discovery Contract §4.1, both of which MUST be present rather than omitted as a shorthand, for exactly that
   reason. Check 1 requires the hints to be present.
3. **Pair a tool with its command by a declared link, not by name.** A tool may expose part of a command, such as
   a read-only planning tool beside a command that writes once confirmed, and its read-only label is honest. Name
   matching would report that honest pair as a disagreement.
4. **The run needs a fixed workspace.** A server may serve whatever its working folder names, so the fixture must
   pin one. A tool marked `openWorldHint: true` needs a local input or is left out of the run, the same way the
   surface fixtures keep a judged program off the network.

## The documentation surfaces this release touches

Step 9 below listed two docs items. A sweep of the derived surfaces found that a release of this size touches
sixteen, and that two of them hold prose #31 will falsify. Recorded here so nothing is found after the tag.

Handled by the error-envelope commit: `standards/README.md` (two index entries), `schemas/README.md`,
`docs/glossary.md` (three entries), `website/site.yaml`, `CHANGELOG.md`, and the root `README.md`, whose CLI row
still said 0.2-draft after the specification moved to 0.3-draft.

Still to do, by the piece that causes it:

| Piece | Surface | What changes |
|---|---|---|
| #32a | `examples/fixtures/cli/` | A new adversarial case against `MIRI-CLI-040`: a command marked read-only that runs the project's own build code. This is the half of #32 with a known victim, and the fixtures are where a victim is pinned. `checksums.json` regenerates with it |
| #32b | `schemas/README.md`, `standards/cli/README.md`, root `README.md:110` | The v2 entry, v1 marked frozen. The root README links `cli-describe-v1` by name |
| #32b | `examples/fixtures/cli/data/*.json` | Decide whether the fixture describe documents move to v2 or stay on frozen v1. Staying is defensible: a frozen schema with no fixture exercising it is untested forever |
| #31 | `standards/python/linter-checklist.md:52` | "Five python-wheel checks carry a `conditional` flag _and_ a `requirements` entry" becomes seven, since `015` and `036` already require `execution` |
| #31 | `standards/python/linter-checklist.md:98` | "`MIRI-PY-015`, `036` and `040` are MUST-level and require `execution`, and none of them is conditional" becomes false for two of the three. The default-posture story improves and must be rewritten to say so: a tool-shaped wheel excludes `015` and `036` rather than forfeiting them, so only `040` forfeits |
| #31 | `examples/sample-sdk/.../lifecycle.json` | Declare `artifact_kind`. A schema that gains a field whose shipped example omits it teaches the omission |
| #31 | `standards/python/README.md`, `docs/glossary.md` | The field, and the five conditional checks |
| #35 | `standards/families.md` §5, both conformance READMEs | §5 drops its _proposed_ marker; `standards/consumption/README.md` and the two checklists cite the new section |
| lint report | both `linter-checklist.md` files | The SHOULD, in prose beside the schema change |
| 4c / 4d | `standards/README.md` | Name the reference linter; say `MIRI-CLI` judges a command-line program in any language |
| release | `memory-bank/activeContext.md`, `memory-bank/progress.md` | Required by `CLAUDE.md` whenever direction changes or something ships |
| release | `website/site.yaml`, `CHANGELOG.md` | Versions and the dated heading |

There is no blog in `docs/`, so no release post is owed.

## Approach

1. Rename the `## 0.9.1 — unreleased` heading in `CHANGELOG.md` to `## 0.10.0 — unreleased`, and put **BREAKING**
   on the first line of the `MIRI-SURFACE-030` entry.
2. Land this branch: the nine count fixes, `standards/families.md`, and its three index entries.
3. Regenerate the mermaid rendering for `consumer-conformance.md` so the site does not fall back to source.
4. #30: amend `cli-lifecycle-specification.md` §6 with the floor, the extension rule and the answer to item 5;
   add `cli-error-v1.json`; reconcile `MIRI-CLI-013` and `033` with whatever §6 ends up saying.
5. #32: the `destructive` clarification against v1; then `cli-describe-v2.json` with the three fields, v1 frozen.
6. #31: `artifact_kind` in `lifecycle-v1.json` and in the agent-metadata spec §4.6; `conditional: true` plus a
   decidable `fires_when` on the five checks; the checklist table rows beside them.
7. #35: a short section on products that ship several artifacts, cited from each family's conformance page, and
   referenced from `standards/families.md` section 5, which drops its "proposed" marker at that point.
8. The lint-report fields, and the SHOULD in the checklist prose.
9. Docs: name the reference linter under "Reference Implementations" in `standards/README.md`, and say under "CLI
   Standards" that `MIRI-CLI` judges a command-line program in any language.
10. Release: `site.yaml` to 0.10.0, date the changelog heading, tag the merge commit on `main`.

## Decisions needed from the maintainer

1. Fold `3dbb3c9` into 0.10.0 as BREAKING, rather than releasing 0.9.1? (Recommended above.)
2. Amend `lifecycle-v1` for `artifact_kind`, or publish `lifecycle-v2`? (Amend, recommended above.)
3. Decline #30 item 4, promoting `RESOURCE_NOT_FOUND` and `INTERNAL` into the standard table? (Decline.)
4. Declaration rather than discovery for #35 item 1? (Declaration.)
5. File an issue for the conformance-profile point: a linter report naming the profile it judged, Core or Full, so
   a CLI targeting Core is not failed on `025`, `029` or `033`. The profiles are at
   `standards/cli/linter-checklist.md:60-69`; the point is not filed yet.

## Definition of done

- [ ] Change made at the authoritative source (schema / check YAML), not only in prose.
- [ ] Invariants hold: weights sum to 100 per family, check YAMLs validate, examples correct.
- [ ] Prose counts and definitions match the YAML.
- [ ] Every accepted proposal's issue is answered on the issue itself and closed by the release.
- [ ] Doc linters pass (markdownlint, cspell, links) and `make check` exits 0.
- [ ] Site regenerates cleanly and the new pages render.
- [ ] Downstream note recorded: `lifecycle-v1`, `cli-describe-v2` and the five conditional checks all affect the
      vendored mirror, which must be regenerated against the 0.10.0 tag.

## Notes / decisions

- The publish token expired once already. `MIRI_SITE_PUBLISH_TOKEN` and `MIRI_PY_TOKEN` are repository secrets on
  `miri-whl/miri-standard`; check both before the release, because the second fails open and leaves the
  sample-conformance gate silently skipped.
- The families page states counts taken from the YAML on 2026-12-21: `MIRI-PY` 43 active with 31 MUST and 15
  conditional, `MIRI-CLI` 43 with 36 MUST, `MIRI-SURFACE` 18 all MUST, `MIRI-CONSUMER` 18 with 17 MUST. Re-verify
  them whenever a check is added or withdrawn; stale counts in overview pages are what #36 is.
