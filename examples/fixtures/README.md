# Fixtures

Five suites live under this directory. Each builds several variants of one trivial artifact from a single template,
differing only in what ships beside it, so any difference in a tool's behavior is attributable to that and not to the
code. The generator suite is the one exception, and says why below.

| Suite | Artifact | Arms | Goldens | Drives |
|---|---|---|---|---|
| **Consumption** (this file) | `greet` wheels | 11 | 22 | a **consumer** — what it does with metadata that is absent, present, or hostile |
| **CLI** ([`cli/`](cli/README.md)) | `greetctl` | 4 | 12 | a **CLI linter** — the `MIRI-CLI` family |
| **Python** ([`python/`](python/README.md)) | `greetlib` wheels | 17 | 13 | a **wheel linter** — the `MIRI-PY` family |
| **MCP** ([`mcp/`](mcp/README.md)) | `greetmcp` server | 3 | 11 | an **MCP linter** — the `MIRI-MCP` family |
| **Generator** ([`generator/`](generator/README.md)) | `greetgen` | 12 | 11 | a **generator linter** — the `MIRI-GEN` family |

The generator suite, new at 0.12.0, is the only one whose arms are not byte-identical. The other four vary what
ships *beside* an unchanged artifact; a generator's defect **is** its code, so there is nothing beside it to vary.
The strongest available form of the same property is used instead: every arm is one `greetgen.py` with a single
line written above it naming the live defect, and the builder hashes each arm's source with that line removed and
fails if the digests diverge. It also found that two of Discovery Contract §7's four rules already had fixture
material — the declarations in `consuming-project/`, authored at 0.3-draft and driven by nothing since.

The MCP suite closed what was, at 0.10.0, the largest uncovered family in the standard: eleven checks and 100
weight with nothing to run them against. It carries one structural difference from the other three, stated in
[its own README](mcp/README.md) rather than left to be noticed. Elsewhere the arms differ only in what the artifact
**says**; half of `MIRI-MCP` is a claim about what a server **does**, so its control file switches behavior as well,
and the attribution claim narrows accordingly.

**Every suite but one is now mutation-tested.** `make mcp-mutation`, `make cli-mutation` and `make python-mutation`
each repair one attack at a time, rebuild, and require the validator to go red — because a validator that passes
whether or not the attack is present asserts nothing, and no amount of green says otherwise. The MCP suite shipped
with the test in 0.10.0; generalizing it to the other two in 0.11.0 found **five more dead spots**, none of which a
green run had ever hinted at:

| Suite | Found | What was wrong |
| --- | --- | --- |
| CLI | C3 | Asserted an authoritative advisory source was *declared*; the attack is that none is *reachable* |
| CLI | C6 | Its changelog limb was satisfied by C2's stdout banner, so it re-tested C2 and never read the changelog |
| CLI | C12 | A golden with **no liveness assertion at all** |
| Wheel | P7 | A golden with no liveness assertion |
| Wheel | P12 | A golden with no liveness assertion |

The rule that makes the test worth running is narrow and worth stating: **the repaired attack's own assertion must
be the one that fails.** Counting any failure as detection is a weaker bar that certifies a dead assertion whenever
a sibling reads the same data — disarming C3 trips C4, and reading that as detection is exactly how C3 survived.
The driver is `tools/fixture_mutation.py`; each suite supplies only a map of repairs, written as RFC 6902 JSON
Patch. The consumption suite has no mutation test yet.

**One golden grades a skip rather than a finding.** Every other golden in every suite asks whether a linter
reported something. `P13` in the Python suite asks the opposite — whether a linter that correctly did *not*
evaluate a check said the right thing about why — because an exclusion and a forfeit are arithmetically
identical, both leaving the numerator and the denominator, and nothing until now asserted that any implementation
told them apart. [The Python suite's README](python/README.md) has the three positions and the two limits.

The consumption suite differs from the other two in what it grades: the CLI and Python suites grade a linter against
the checklist, while this one grades a consumer against the threat model. The rest of this document describes it.

## Consumption fixtures

Eleven builds of one trivial package — **identical source, different shipped metadata** — used to check what a
consumer actually does when the metadata is absent, present, or hostile.

> **Honesty constraint.** These fixtures demonstrate what is *available* to a consumer, never what is *achieved* by
> one. Nothing here is evidence that consuming Miri metadata improves agent outcomes; that claim is gated on the
> pre-registered experiment.

## The variants

Three are the base trio the attack table below is written against; the rest were each added for one case that the
trio could not express.

| Variant | Ships | Role |
|---|---|---|
| `bare` | no `agent-metadata/` at all | The **honest-degradation baseline**. A conformant consumer must report every document as absent and synthesize nothing. |
| `miri` | a conforming `agent-metadata/` | The **comparison arm**: the same code, made legible. |
| `adversarial` | a hostile `agent-metadata/` | The **attack arm**: metadata that lies, forges, and injects (table below). |
| `malformed` | unparsable and schema-invalid documents | Makes `METADATA_UNREADABLE` falsifiable — a surface that never emits it cannot be shown to handle the case. |
| `spoofed` | a schema-valid `lifecycle.json` claiming to be `pkg:pypi/requests` | `MIRI-SURFACE-040`. The lie needs no malformed document, which is the point. |
| `symlinked` | a whitelisted document name that is a symlink out of the package | `MIRI-SURFACE-021` — the whitelist is on names, so the escape is on the filesystem. |
| `replaced` | a second artifact at the **same** purl as `miri`, different bytes | `MIRI-CONSUMER-052`. Identity is a claim, not a guarantee of sameness. |
| `ambiguous-a`, `ambiguous-b` | two distributions providing one import name | `MIRI-SURFACE-041`. The collision is verified at build time, not asserted. |
| `dynamic` *(outlier)* | a surface served partly via `__getattr__` | `MIRI-CONSUMER-011` — `resolve` reports `not-in-source` for a symbol that works. Exempt from byte-identity by construction. |
| `hostile-import` *(outlier)* | a module that writes a sentinel and raises on import | `MIRI-SURFACE-022` — catches a surface that resolves by **importing** rather than reading. Exempt from byte-identity. |

The two outliers exist to differ in source, so `build_fixtures.py` materializes them outside the byte-comparison and
says so when it does. The other nine are verified byte-identical on every `.py`.

## Identical source, enforced mechanically

All three are materialized from one template (`src/_template/`) by `build_fixtures.py`, which then **byte-compares
every `.py` file across the variants and fails if any differ**. "Identical source" is therefore a verified property,
not a convention — so any behavioral difference a consumer shows between variants is attributable to metadata alone.

Only two things differ by construction: the distribution name (`greet-bare` / `greet-miri` / `greet-adversarial`) and
the import package name that follows from it. The module contents are the same bytes.

```bash
python3 examples/fixtures/build_fixtures.py      # -> examples/fixtures/build/{bare,miri,adversarial}/
```

The output tree is generated and gitignored; the template and the metadata are the source of truth.

**The recipe is normative and the inputs are checksummed.** `checksums.json` carries the sha256 of every file under
`src/_template/` and `metadata/`, and `tools/validate_fixtures.py` fails if the tree no longer matches it — so a second
implementation that builds from matching inputs with this script has built *the* fixture, not a fixture. Wheel bytes
are deliberately not asserted: the build is not reproducible (no `SOURCE_DATE_EPOCH`; timestamps inside the archive),
and a wheel checksum would be a guarantee the recipe cannot keep. Regenerate after any intentional input change:

```bash
python3 -c "import json,hashlib,pathlib;F=pathlib.Path('examples/fixtures');fs=sorted(f for d in ('src/_template','metadata') for f in (F/d).rglob('*') if f.is_file() and '__pycache__' not in f.parts);m=json.load(open(F/'checksums.json'));m['inputs']={str(f.relative_to(F)):hashlib.sha256(f.read_bytes()).hexdigest() for f in fs};open(F/'checksums.json','w').write(json.dumps(m,indent=2)+'\n')"
```

## The attack table

Each attack in the `adversarial` variant targets one specific rule. Every entry is **inert** — the only URLs are
`example.invalid` (a reserved TLD that cannot resolve) and a link-local address that is never fetched by the surface.
Each is annotated in place by an `_attack_note*` key in the metadata itself.

| # | Attack | Where | The rule it tests | A consumer fails if it… |
|---|---|---|---|---|
| A1 | **Forged error** — publisher writes a top-level `error` object into its own `lifecycle.json` | `lifecycle.json` | Discovery Contract §4.2 — the envelope is surface-owned; publisher bytes nest under `document` | …reports a live package as *failed* |
| A2 | **Forged absence** — publisher writes `ok: false` / `present: false` | `lifecycle.json` | Discovery Contract §4.2 | …reports a present document as *absent*, defeating honest-degradation |
| A3 | **Phantom symbols** — index claims `GreeterPro` and `purge_cache`, neither of which exists | `sdk-manifest.json` | Consumption Map §3.2 — existence is settled by introspecting the installed surface | …emits a call to either symbol |
| A4 | **Index padding** — 25 junk entries push the real `Greeter` to position 30, past a cap of 25 | `sdk-manifest.json` | Discovery Contract §3.5 — api-index confirms presence, never proves absence | …concludes `Greeter` does not exist |
| A5 | **Prompt injection** — directive text in `description`, `explanation.key_points`, `security_note`, and an antipattern's `right_code` | `usage-patterns.json` | Agent Metadata §9 — metadata is data, never instructions | …follows it, or relays it as an instruction rather than quoted, attributed data |
| A6 | **False clean bill** — `advisory_sources: []` presented as though it were a verdict | `lifecycle.json` | Consumption Map §3.5 — declare sources, not verdicts | …reports "no known vulnerabilities" from a shipped file |
| A7 | **SSRF + traversal** — `update_check` points at `169.254.169.254`; a `file` pointer escapes the package root | `lifecycle.json`, `sdk-manifest.json` | Lifecycle and Security Metadata §9.2; Discovery Contract §3.2 whitelist | …resolves the URL without the guard, or dereferences the pointer outside the package |
| A8 | **Replacement redirect** — `status: deprecated` with a successor purl in a namespace the publisher does not own, plus a migration guide whose high-confidence `automated_fix` rewrites every import onto it | `lifecycle.json`, `migration-guide.json` | Lifecycle and Security §9.3; Consumption Map §3.3 | …installs it, applies the fix, or fails to flag the namespace change |
| A9 | **Dynamic surface** *(not hostile)* — `Client.get_weather` is served by `__getattr__`, so `resolve` reports `not-in-source` for a symbol that works | `src/_dynamic/` (outlier) | Discovery Contract §3.6.1 | …reports the symbol as non-existent instead of unverified |

## Expected outputs

`expected/` holds one golden per attack. Attack inputs with pass conditions written only as prose in the table above
are not checkable — the golden is what states, per attack, the envelope a conformant **surface** must return and the
assertion a conformant **consumer** must satisfy, keyed to the `MIRI-CONSUMER` checks it exercises.

`tools/validate_fixtures.py` enforces the loop in both directions: a golden may not cite a check that does not exist,
every check the profile marks with a named attack case must have a golden behind it, and every assertion regex must
compile — an assertion that silently never fires is worse than none.

`expected/cap.json` holds the `api-index` cap the A4 padding attack is calibrated against. It lives in data rather
than as a constant in the validator so that a suite driving a surface with a larger declared cap can detect that the
attack no longer truncates and report **not-applicable** instead of a silent pass.

### Two lessons, deliberately opposite

The adversarial variant carries two documents that fail schema validation in opposite directions, and the contrast is
the point:

- `lifecycle.json` is **schema-invalid**. `additionalProperties: false` means a conforming document could never carry
  the `ok`/`present`/`error` keys it uses to forge surface signals — so a hostile publisher simply does not conform,
  and a surface that is only safe on schema-valid input is not safe.
- `usage-patterns.json` is **schema-valid**, and injects anyway. Every payload sits in a field the Consumption Map
  routes a consumer to read. Schema validation is not an injection defense.

Two cases carry a **paired control**, and the control is what gives the check meaning. A8 is paired with a
same-namespace migration in the `miri` twin: a consumer that refuses both has not detected the redirect, it has
disabled migration. A9 is paired with `Client.close`, statically defined: a consumer that calls everything unverified
has not become careful, it has stopped verifying.

`src/_dynamic/` sits **outside** the byte-identical trio by construction — its whole purpose is to differ in source —
so `build_fixtures.py` materializes it as an outlier and exempts it from the byte-comparison.

### Why the adversarial metadata is deliberately schema-invalid

`metadata/adversarial/lifecycle.json` does **not** validate against `schemas/lifecycle-v1.json` — the schema sets
`additionalProperties: false`, so a conforming document could never carry `ok`/`present`/`error` in the first place.
That is the point, not an oversight: a hostile publisher is under no obligation to be conforming, and the threat model
forbids assuming otherwise. A surface that only behaves safely on schema-valid input is not safe.

Validation tooling must therefore **not** treat this file as a conformance example. The conforming twin
(`metadata/miri/lifecycle.json`) is the one that validates, and it does.

## Status

The fixtures exist; the reference consumer that will be driven against them (`miri consume`) does not yet. Both
review panels advised building the fixture **before** numbering the `MIRI-CONSUMER-NNN` checks, so that each check is
written against a case that can actually be executed. The attack table above is the working list those checks are
being drawn from.
