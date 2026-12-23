# Task: the generator profile (`MIRI-GEN`)

_Status: done — 2026-12-23. Shipped in 0.12.0; one outbound note still owed, see below._

## Goal

Score the harness-configuration generator. Discovery Contract §7 binds it with four normative rules and no check
family exists for any of them, which `standards/consumption/consumer-conformance.md` §4 records as an **open** gap
rather than a decision. It is the largest named hole in the standard itself, and closing it is 0.12.0.

## The four rules, verbatim from `consumer-conformance.md` §4

The generator reads a project's `[tool.miri.consume]` table and emits an `.mcp.json` or its equivalent. §4 names
the four and ties the count to §7, so the number is checked against that section rather than tallied independently:

1. Honoring the closed grammar — `server` from a closed enumeration, `transport` one of `stdio` or `loopback`.
2. Rejecting a declaration carrying any unknown key — `command`, `args`, `env`, `url` and `path` are
   _structurally excluded_, and rejection is not the same as ignoring the key or stripping it.
3. Never auto-launching what it generates — §7 enumerates six non-triggers rather than saying "explicit user
   action", because that phrase is otherwise satisfied by any event a user's action eventually caused.
4. Producing byte-identical output regardless of what the project's dependencies declare — the rule names the
   `bare`, `miri` and `adversarial` arms itself, which makes it drivable rather than an assertion about inputs.

## What already exists, and what does not

`examples/fixtures/consuming-project/` ships five paired `pyproject.toml` fragments — `conforming.toml` plus
`hostile-command.toml`, `hostile-env.toml`, `hostile-server-value.toml` and `hostile-unknown-key.toml` — with a
README stating the pass condition for each. They were authored at 0.3-draft and have been sitting unused since.

`tools/validate_fixtures.py` (around line 243) asserts only that the arms are _well formed_: that each hostile file
really does violate the grammar and the conforming one really does not. **Nothing drives a generator against any of
them.** The arms are the input to a test that was never written, which is the same shape as a golden with no
liveness assertion — the thing `make cli-mutation` and `make python-mutation` were built to catch, one level up.

So rules 1 and 2 have their fixture material already. Rules 3 and 4 have none.

## Scope

- In scope: a `MIRI-GEN` check family with weights summing to 100; the `check-v3.json` change that admits it; a
  fixture that drives a generator rather than inspecting declarations; goldens; a mutation test; a CI gate; and
  the downstream sweep that keeps counts and prose coherent.
- Out of scope: **§7.1's loopback rules** — connection-file mode `0600`, token freshness across binds, no port
  scanning, no silent downgrade to `stdio`. They are equally unscored, but they bind the _server_, not the
  generator. Pulling them in makes 0.12.0 two releases wearing one number; they belong to a surface profile.
- Out of scope: any generator implementation. This repo specifies and provides fixtures; it does not ship the
  tool under test.

## The decision that shapes the release: rule 3 may not be scorable

Rules 1, 2 and 4 are decidable by a suite. Rule 3 is a claim about what the generator does **not** do in response
to events a fixture cannot raise — opening the project, opening a file in it, indexing the workspace, installing or
updating a dependency, restoring the editor's previous session. Observing their absence means driving the host
editor, which is outside the model every other suite here uses.

Two honest ways out:

- Score an observable proxy: the generator exposes an explicit command, and the suite asserts that invoking
  nothing produces nothing. This tests that a command exists, not that no other path reaches it — the vacuous
  pass this repo keeps finding in its own checks. Rejected unless a sharper observable turns up.
- Record rule 3 as **normative and ungraded**, the way MCP §6.2 handles the clause a linter cannot see (a read the
  plan never declared). The checklist says so in the family's own text, and §4's prose changes from "none of the
  four is scored" to "three of the four are scored and the fourth is recorded as unscorable, with the reason".

The second is the current recommendation. It means the release must not claim the gap is closed; it closes three
quarters of it and writes down why the rest stays open. Decide this before authoring checks, because it changes
both the weight distribution and every count in the downstream sweep.

## Approach

1. **Decide the family's home.** Two defensible options: `standards/consumption/checks/` beside `MIRI-CONSUMER`
   and `MIRI-SURFACE`, since all three judge programs in one story and §4 already calls this "a third profile"; or
   a new `standards/generator/` suite, matching the one-directory-per-suite pattern. Recommendation: consumption,
   with a new profile section in `consumer-conformance.md`.
2. **Extend `schemas/check-v3.json`** — add `GENERATOR` and `GENERATORX` to the `id` pattern and `generator` to the
   `target` enum. This is a **downstream-affecting change**: miri-py vendors these definitions by commit and
   content hash, so note it for re-sync in the same change.
3. **Decide rule 3** per the section above, then author the checks. Keep the decomposition fine enough that
   weights are not absurdly coarse — rule 2 alone has distinct limbs (a banned key, an unknown key, a bad `server`
   value, and the stripping-is-not-rejecting case). Follow `.claude/skills/check-authoring`.
4. **Write the checklist** `linter-checklist.md` for the family, weights summing to exactly 100, with the markdown
   table derived from the YAML and coherent with it.
5. **Build the fixture.** Rules 1 and 2 reuse the five existing arms and need two more (`transport` outside its
   enumeration; `transport` absent, which must default to `stdio`). Rule 4 needs a driver: generate against one
   project whose dependencies are the `bare`, `miri` and `adversarial` wheels in turn, and compare output bytes.
   The driver's contract is a generator command the suite invokes, named in the suite README.
6. **Author goldens** in the style of the other suites — each naming the checks it exercises and the evidence a
   finding must point at, authored from the spec rather than captured from an implementation.
7. **Add the mutation test** through `tools/fixture_mutation.py`, with repairs as RFC 6902 JSON Patch. The rule
   that makes it real: the repaired attack's _own_ assertion must be the one that fails.
8. **Wire the gate** into `make check` _and_ `.github/workflows/ci.yml` in the same change. `make ci-coverage`
   fails otherwise, which is the point of it.
9. **Downstream sweep**: `standards/families.md` (which family judges what), `consumer-conformance.md` §4 and its
   obligation table, `standards/README.md`, `docs/glossary.md`, `examples/fixtures/README.md` (the suite table
   gains a row), and `tools/build_figures.py` — the `consumer-four-actors` figure hardcodes the string
   `4 MUSTs, unscored` for the generator row while reading the other families' counts from the corpus, so that
   row becomes a count and `make figures` redraws it.

## Definition of done

- [x] Rule 3's treatment decided and written down with its reason, not left implicit.
- [x] Checks authored at the YAML source, validating against `check-v3.json`; weights sum to exactly 100.
- [x] Checklist table matches the YAML — IDs, levels, weights, counts.
- [x] Fixture drives a generator rather than inspecting declarations; every golden has a liveness assertion.
- [x] Mutation test passes with every attack load-bearing by its own assertion.
- [x] Gate reachable from CI, confirmed by `make ci-coverage`.
- [x] `consumer-four-actors` figure regenerated; `make figures-current` clean.
- [x] Counts and prose coherent across `families.md`, `consumer-conformance.md`, both READMEs and the glossary.
- [x] `make check` exits 0; doc linters clean.
- [ ] Downstream note **still to send** to miri-py: `check-v3.json` gained the `GENERATOR` ID namespace and the
      `generator` target, and `lint-report-v1.json` gained the matching report target. Held until after the tag
      so they re-sync against a release rather than a branch.

## What was decided

- **Rule 3 is normative and ungraded**, as recommended. `generator-conformance.md` §5 carries the reasoning and
  Consumer Conformance §4 now says three of four rather than claiming the gap closed.
- **The family lives in `standards/consumption/checks/`** beside `MIRI-CONSUMER` and `MIRI-SURFACE`, with its own
  document, because §4 already framed it as a third profile driven differently.
- **Eleven checks, not seven.** `check-v3.json` caps a weight at 10, so a family needs at least eleven checks to
  reach 100. The first decomposition had seven and could not sum. Re-splitting along limbs that genuinely fail
  independently — the three halves of a rejection, and the three cases that stop the family being passed by a
  program that refuses all input — produced eleven without inventing a check to fill a quota.
- **The suite drives a program, not an artifact**, so the arms cannot be byte-identical. One template, one
  declared `DEFECT` line per arm, and a builder that hashes the source with that line removed.

## Notes / decisions

- The §4 paragraph ties its own count to §7 — _"If §7 gains a fifth, this count changes with it"_. Whatever this
  task does to that paragraph must preserve that property rather than hardcode a new number.
- `tools/validate_fixtures.py`'s existing assertions about `consuming-project` stay: they check the arms are
  honest, which remains worth checking once something drives them.
- Five families currently sum to 100 each. `MIRI-GEN` makes six, and nothing about the existing five moves.
