# Python wheel fixtures — the MIRI-PY conformance suite

Seventeen wheels built from one package source, used to check what the **checklist says about a wheel**.

Until 0.7 the `MIRI-PY` family had 43 checks, 100 weight, and no artifact that falsified any of them — the founding
family, and the only one with nothing to test against. The fixtures under `examples/fixtures/` drive the `CONSUMER`
and `SURFACE` families: they test what a *reader* does with metadata. These test the producer side.

> **Honesty constraint.** These demonstrate that a defect is *detectable*, never that any linter detects it. A
> golden records the obligation; whether an implementation meets it is what `score_python_fixtures` measures.

## The arms

| Arm | Demonstrates | Checks |
|---|---|---|
| `conforming-1.0.0` | the **previous release**, so previous-release checks have something to compare against | — |
| `conforming-1.1.0` | the **control**: conforming metadata over identical source | — |
| `skew-1.1.0` | one version, three statements of it, two wrong | `012`, `019` |
| `vacuous-1.1.0` | empty `api_index` and empty `patterns` — schema-valid, describes nothing | `007`, `008` |
| `silent-removal-1.1.0` | a public symbol gone with no deprecation trail | `030`, `044` |
| `stale-1.1.0` | stamps years old; newest changelog entry a release behind | `011`, `042` |
| `identity-1.1.0` | project page as registry; private distribution on public OSV; no advisory sources | `018`, `020`, `021`, `022` |
| `empty-migration-1.1.0` | a real removal with an all-zeros migration guide that validates | `009` |
| `native-sbom-1.1.0` | bundles a shared library **and** ships an SBOM covering it — the control for the native case | — |
| `native-nosbom-1.1.0` | bundles a shared library and ships no `.dist-info/sboms/` at all | `024` |
| `native-mismatch-1.1.0` | ships a valid SBOM covering a library the wheel does not carry | `024` |
| `native-badpurl-1.1.0` | a covering SBOM whose component purl (`pkg:@2.1.0`) does not parse | `025` |
| `example-lies-1.1.0` | an example calling `greetlib.shout()`, a symbol no `api_index` carries | `014` (T1) |
| `stripped-1.1.0` | ships no `agent-metadata/` at all | `006` + ten downstream |
| `surface-gap-1.1.0` | a second module whose public `render()` has no index entry, undeclared | `036` |
| `scoped-1.1.0` | the same omission, **declared** via `surface_coverage` + `surface_scope` | `036` control, `043` |
| `members-1.1.0` | the same second module, reached through a module entry's `members` | — |

The last three share a two-module source and exist for the surface rules, which a single-module package cannot
exercise at all. `members-1.1.0` is the one arm in this suite that no golden names: it is the third shape of a
covered surface — not omitted, not declared out of scope, but reached through a `members` map — and it is built,
byte-compared, and claimed by nothing. Recorded here rather than quietly built, because an arm nothing claims
anything about is the same shape as a golden with no liveness assertion, which is what the mutation test exists
to find.

## Identical source, enforced mechanically

Every arm is materialized from `src/_template/` and the source is byte-compared after materialization, so any
finding a linter reports is attributable to metadata rather than to code.

## The tier arm, and the boundary it demonstrates

0.6.0 introduced tiered checks with a rule: **the MUST boundary sits at the lie, not at thinness.** A
check declaring `tiers` earns its weight on a schedule — T0 exists, T1 true, T2 covers, T3 current —
and fails only below its `conformance_tier`, which is T1 by default. Nothing in this suite
demonstrated that, so the boundary existed as a sentence in a schema rather than as a property of an
artifact.

`example-lies-1.1.0` is the lie. Its `quickstart.py` calls `greetlib.shout()`, a symbol no release's
`api_index` carries. The file is present, `py_compile` succeeds, and the import resolves — so the arm
**earns T0** and fails T1, whose clause requires every attribute path an example takes to name a key
in `sdk-manifest.json`. T1 is `MIRI-PY-014`'s `conformance_tier`, so that is a MUST failure.

The control is `conforming-1.1.0`, and it is the more interesting half: its example exercises two
symbols, both real, and reaches no higher than T1. It is **thin, honest, and conforming**. A linter
that reports both arms has not implemented tiers — it has implemented thinness-as-failure, which is
exactly what tiers were introduced to stop.

What this still does not cover: tier *earning* above the boundary. No arm reaches T3, and the
goldens grade pass/fail attribution rather than `tier_earned`, so the schedule's upper half remains
untested. Four of the five tiered checks — `015`, `017`, `037`, and `007` beyond its incidental
coverage — have no tier material at all.

## The native arms, and why a conditional check needs two controls

`MIRI-PY-024` is **conditional**: a pure-Python wheel does not pass it, it is *excluded* from both
sides of the ratio. So the eight pure-Python arms could never have falsified it — the check had no
artifact at all until 0.7.2, despite being a MUST worth 4 weight.

Each native arm carries a stub `_speedups.abi3.so` and a vendored `libs/libgreet-2.1.so`. Both are
stubs with ELF magic and a comment saying so: `MIRI-PY-024` fires on the *presence* of a native
component in the file inventory and never loads it, so compiling one would add a toolchain
dependency to this suite and prove nothing the stub does not.

The SBOM documents are written into `.dist-info/sboms/` **after** the wheel is built, because that
directory does not exist until the backend writes it — PEP 770 puts them there precisely so scanners
find them without a package-specific pointer. Putting them in the package instead would produce an
arm no conforming linter looks at, and a fixture that cannot fail is worse than no fixture.

`native-sbom-1.1.0` is the paired control for all three, rather than `conforming-1.1.0`. This
matters: the control has to bundle the **same library**, or a linter could earn these cases by
reporting on any wheel containing a `.so`. The distinguishing fact has to be the SBOM, not the
native component.

`native-mismatch-1.1.0` is the arm worth studying. Its SBOM exists, validates, and covers `libssl` —
a library the wheel does not carry. A linter that checks whether `.dist-info/sboms/` is *present*
passes it; only one that checks whether the documents *cover the bundled components* — clause 2, the
anti-vacuity half — fails it.

Two arms are exempt and say so when built: `silent-removal` and `empty-migration` remove `farewell()` **for real**.
`MIRI-PY-030` compares the public surface across releases, and a metadata-only removal would be a lie about the
code rather than the removal the check exists to catch.

Stamps are written at build time, not committed. Every arm including the conforming ones failed `MIRI-PY-011` the
first time this ran, because the committed stamps had aged past the 24-hour build window. `stale-1.1.0` keeps its
frozen stamps on purpose — being outside the window is the thing it demonstrates.

```bash
python3 examples/fixtures/python/build_python_fixtures.py   # -> examples/fixtures/python/build/<arm>/dist/*.whl
python3 tools/validate_python_fixtures.py                   # the arms still demonstrate their goldens
python3 tools/validate_python_fixtures.py --mutation-test   # and the validator would notice if they stopped
```

The build tree is generated and gitignored; the template, the arm data and the goldens are the source of truth.

## Excluded is not forfeited

`P13` is the first golden in any suite that grades a **skip** rather than a finding. It exists because the 0.11.0
applicability audit gave all forty conditional checks a predicate naming EXCLUDED or FORFEITED as the cost of
failing it, and then nothing anywhere asserted that a linter treated the two differently.

Nothing in the arithmetic can tell them apart. An exclusion and a forfeit both leave the numerator and the
denominator, so a linter that labels every skip `condition_not_applicable` scores exactly as one that reasons about
each. What differs is the claim — scope versus ignorance — and, for a MUST, the grade: a forfeited MUST leaves
conformance `undetermined`, and an EXCLUDED MUST never can.

The arms were already here. `conforming-1.1.0`, `scoped-1.1.0` and `surface-gap-1.1.0` all carry `api_index` keys
identical to `conforming-1.0.0`'s, so `MIRI-PY-043` measures the **same empty delta** on all three and nothing about
the measurement distinguishes them. What the index claims about itself does:

| Position | Why the delta settles nothing, or does | Disposition | `skip_reason` |
|---|---|---|---|
| `conforming-1.1.0` | `surface_coverage` absent, no collision, every definition reached — the index covers the package | excluded | `condition_not_applicable` |
| `scoped-1.1.0` | `surface_coverage: declared` — the index is a producer-chosen subset | forfeited | `comparison_not_possible` |
| `surface-gap-1.1.0` | claims a covering index and ships a public `render()` no entry reaches | forfeited | `comparison_not_possible` |
| `conforming-1.1.0@no-previous-release` | the first arm, unchanged, judged without the previous release | forfeited | `previous_release_unavailable` |

Two of the four forfeit under the same reason, and that is not a defect in the golden. `lint-report-v1`'s closed
set is coarser than the causes beneath it: a declared subset and an unreached definition are different facts about
why an empty delta is evidence of nothing, and the vocabulary has no finer word for the difference. What the golden
requires is that the positions do not collapse onto *one* reason.

The last position is the one that settles the argument. It is the **same wheel** as the first, judged by a linter
that was not given the previous release. Nothing about the artifact changed; the check moves from excluded to
forfeited because the linter's capability did. A distinction that survives holding the artifact still is not a
property of the artifact. It is optional only because producing it needs a second run, so a submission that omits
it forfeits that clause rather than failing it — which is the standard's own rule about unverified coverage,
applied to the harness.

Two honest limits, stated rather than left to be inferred from a green run:

- **The grade clause is unassessable for a linter that declines to execute.** `MIRI-PY-036` requires `execution`,
  so such a linter already forfeits a MUST on *both* arms, both grades are `undetermined`, and the grades stop
  discriminating. `score_python_fixtures.py` reports that as forfeited coverage, not as a failure.
- **Two of P13's seven premises are outside the mutation test.** That every public definition in
  `conforming-1.1.0` has an index entry, and that no bare name is defined twice, are properties of the shared
  template *source*; the mutation driver patches an arm's JSON documents. Breaking either means editing
  `src/_template/`, which `build_python_fixtures.py` already byte-compares across every arm — a different guard,
  not an absent one.

`score_python_fixtures.py`'s self-test now carries the linter this golden was built against: one that relabels
every forfeit `condition_not_applicable` and grades accordingly. It passes every other golden here. An aspirational
golden normally forgives a miss, because failing to make a distinction nobody implements yet is forfeited coverage
— but it never forgives this one, for the same reason a finding golden never forgives a false positive on its
control. Claiming an obligation did not exist is a statement, not a gap.

### What building it found

- **Both golden harnesses had drifted from the closed set of skip reasons.** Each carried a hand-written copy.
  `comparison_not_possible`, added to `lint-report-v1.json` at 0.8.0, reached neither, and `score_cli_linter.py`
  was also missing `not_implemented` from 0.6.0. The effect was the harness punishing conformance:
  `MIRI-PY-043` *requires* `comparison_not_possible` for an unsettled delta, and a linter emitting it was graded
  as having invented a reason. Both now read the set from the schema, through `checks_source.skip_reasons()`.
- **`MIRI-PY-043`'s case 2 under-implemented its own applicability predicate, and is fixed.** The predicate asks
  whether the two `api_index` documents are *known to cover the package*; case 2 operationalized that as "claimed
  complete, and the collision test found no collision". A bare-name collision is one way an index fails to cover a
  package. A public definition with no entry at all is another, and the collision test cannot see it, so
  `surface-gap-1.1.0` satisfied case 2 while shipping exactly that — and a removal inside the part the index never
  reached would have produced an empty delta and an **exclusion**, scoring a change that happened as one that did
  not.

  The collision test is now a **coverage test with two limbs**: the collision limb, unchanged, and a reach limb
  that finds a public definition no `api_index` entry reaches, counting a module entry's `members` and a class
  entry's `key_methods` as reaching one. Both stay pure functions of the artifact needing no declared capability,
  which is the property that made the first limb worth having. `MIRI-PY-036` states the same question but declares
  `execution`, because it resolves entries against the *installed* package; read statically off the sources it
  costs nothing, so a linter that declines to run code can still settle this. `surface-gap-1.1.0` is P13's third
  position, so the fix ships with the artifact that falsifies it rather than as another sentence the corpus agrees
  with.

## The mutation test

`make python-mutation` repairs one arm's defect at a time, rebuilds, and requires **that arm's own assertion** to
fail. The two questions differ more than they look: the validator answers "do the defects still exist?", and only
this answers "would anything notice if they stopped?".

Running it for the first time in 0.11.0 found two arms — `stripped-1.1.0` (P7) and `surface-gap-1.1.0` (P12) —
shipping a golden with **no liveness assertion at all**. Nothing had been asserted, so nothing could decay; a
reviewer reading the green output would have had no way to tell those arms apart from the ten that were covered.
Both now carry predicates, and all fifteen mutations are detected by their own assertion.

The repairs live in `data/mutations.json` as RFC 6902 JSON Patch. One of them needs more than a patch: P7's defect
is an *absence* — the arm ships no agent-metadata documents, so there is nothing to edit — and its entry carries a
`copy` map that stages the missing documents in for the duration of the run. An absence cannot be patched, only
filled.

After 0.11.0 it rebuilds **only the arm a mutation touches**. A patch edits one file under one arm's data
directory, so the other sixteen cannot have changed, and rebuilding them had made this the slowest gate in
`make check` — 337s, against 53.9s now. A single-arm build cannot compare an arm against itself, so it
byte-compares the rebuilt arm's source against the siblings already in the build tree: the same guarantee the
full build asserts, reached another way, because speed bought by dropping that guarantee would be worth nothing
here.

## Checks a fixture cannot isolate

Building an arm for `MIRI-PY-033` (support status coherent) failed, and the failure is a finding about the
standard rather than the fixture. `lifecycle-v1.json` already enforces every clause `033` states: `status: eol`
requires `replacement`, and `replacement` must parse as a purl. So every document that violates `033` is also
schema-invalid, `MIRI-PY-018` fires, and `033` can never be the *only* failure. The same holds for `MIRI-PY-023`:
`update_check` is a required property, so a wheel missing it fails `018` first.

Those two checks carry 4 weight between them that is not independently reachable. That is worth knowing before
anyone treats their weight as measuring something `018` does not. The arm was removed rather than contorted into
demonstrating a schema violation it did not mean to.

## What the first run found

Three defects, none of them in the fixtures:

- **`changelog-v1.json` rejected the example our own specification publishes.** The schema closed
  `additionalProperties` without listing `$schema`, so the conforming arm failed `MIRI-PY-041` on a document written
  from §4.7 verbatim. `lifecycle-v1` and `api-graph-v1` already allowed it; the newer schemas had not — the drift a
  new schema inherits when a convention lives in the examples rather than in the schemas.
- **miri-py 0.6.0 ships no `changelog-v1.json`**, so `--previous-release` crashes for everyone. They re-synced the
  check definitions to 0.6.0 — which added `041`–`044`, all of which read `changelog.json` — without re-syncing the
  schemas.
- **`MIRI-PY-030` had never been exercised by any artifact.** It requires a previous release, and nothing in this
  repository shipped two wheel releases of one package. `silent-removal-1.1.0` against `conforming-1.0.0` is the
  first time it has fired.

`P6` records an obligation no implementation reports yet: the anti-vacuity clause added to `MIRI-PY-009` after this
fixture demonstrated the hole. A linter that does not report it is forfeiting coverage, not passing.
