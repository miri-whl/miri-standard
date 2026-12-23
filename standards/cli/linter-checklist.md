# Miri Linter Checklist: Command-Line Tools

*Specification Version: 0.2-draft*
*Status: Draft*
*Created: 2026*

## Purpose

The explicit, numbered list of every check a Miri-conformance linter runs against a CLI, with the standard each check
derives from and a scoring weight. Linter projects implement checks by number (`MIRI-CLI-001` … `MIRI-CLI-043`); the
weights sum to exactly **100**, so a CLI's Miri score is the sum of the weights of its passing checks over the weights
of the checks that **applied** — see the Scoring Model below, which is not simply a total out
of 100 when checks are excluded or forfeited.

## Scoring Model

Identical to the [Python checklist](../python/linter-checklist.md): **Score** = Σ weights of passing checks ÷ Σ
weights of *applicable* checks, as a percentage; **M** checks are required for conformance (any M failure caps the
reported score at 74).

**Not-applicable is not a pass.** A *conditional* check whose condition does not apply is **excluded from
both** the numerator and the denominator — removed from the calculation, never counted as a failure — and the report
MUST carry the not-applicable count and the effective denominator beside the
score. The previous-release checks (MIRI-CLI-030, 033, 035, 036, 037) are *conditional*, so a first release — with no
prior release to diff against — is scored on what it can be scored on and can still reach Gold. A check forfeits
(also reported, also out of the denominator) when the condition does apply but the linter cannot assess it.

This replaces an earlier rule under which such checks scored full weight automatically, which made the score a
function of project age rather than of quality. It was found by scoring a real CLI: 20 of its 100 points came from
Deprecation Coherence, awarded for never having deprecated anything, which lifted a genuine 19 to a reported 39.

**Grade bands**: 90–100 **Gold** (agent-native) · 75–89 **Silver** (agent-ready) · 50–74 **Bronze** (partially legible)
· <50 non-conforming.

- **Excluded and forfeited are the same arithmetic and different claims.** Both leave the numerator and the
  denominator, so neither moves the score. They differ in what they assert about *knowledge*. An **exclusion** says
  the obligation does not exist for this artifact — a statement of scope, and nothing is unknown. A **forfeit** says
  the obligation exists and went unchecked — a statement of ignorance, and the artifact may be violating it. A report
  MUST carry the two counts **separately**: 90 of 90 with ten excluded is fully known, and 90 of 90 with ten forfeited
  has ten points nobody looked at. Collapsing them would discard the only part of the distinction a reader needs.
- **A forfeited MUST leaves conformance `undetermined` for that check; an excluded MUST does not.** An excluded MUST
  was never an obligation here, so it neither caps the score nor withholds conformance. A forfeited MUST *was* an
  obligation and was not assessed, so a linter MUST report conformance as **undetermined** rather than as met. This is
  the rule the consumption profiles already state, made explicit here because the producer targets did not.
  `undetermined` is **not** non-conformance: an artifact whose only unmet MUSTs were forfeited is not known to fail,
  and its score is still reported with its denominator. The 74 cap applies to a MUST that **failed**, never to one
  excluded or forfeited.
- **Where a check is both conditional and capability-gated, evaluate the condition first.** Five CLI checks carry a
  `conditional` flag *and* a `requirements` entry, and the order decides which they become:
  1. The condition **provably does not apply** → **excluded**. The capability is irrelevant.
  2. The condition **provably applies** and the capability is absent → **forfeited**.
  3. **Whether the condition applies cannot itself be decided** → **forfeited**, because a condition that cannot be
    settled is
     ignorance rather than scope.
- **There is no coverage floor, deliberately.** A small denominator usually means a *simpler* artifact rather than a
  worse one, and withholding a grade for having less surface would penalize simplicity. A score is made interpretable
  by its denominator traveling with it, not by a minimum. A linter MUST NOT impose a floor of its own: one linter with
  a floor and one without produce incomparable grades, which defeats the purpose of scoring at all.

## Conformance Profiles

- **Miri Core** — the conventions, machine-readable output, self-identification, and safety layer: Baseline Conventions
  (MIRI-CLI-001–007), Machine Output (008–014), Identity & Introspection (015–024), and Safety (039–043). A CLI is
  **Core-conforming** when it passes every MUST check in this set. Core is the recommended adoption target and the
  standard's most defensible layer.
- **Miri Full** — all 43 checks, adding the Update & Changelog (025–030) and Deprecation Coherence (031–038) machinery
  that tracks lifecycle history across releases. The Bronze/Silver/Gold score is computed over the Full set.

The two profiles share one check corpus and one weighting; Core is a named subset, not a separate standard.

**A product that ships several artifacts.** Where this artifact is one of several a product ships, each family is
scored on its own and no blended number is reported; a build fails when any applicable family reports a MUST
failure, and a family reporting `undetermined` does not fail it. Artifacts are recognized as one product by their
purl, and nothing is inferred about an artifact that was not judged.
See [Check Families §3.1 and §5](../families.md).

A report MUST name the profile it judged. `lint-report-v1.json` requires `scores.profile`, because an omitted
profile cannot be told apart from a linter that does not implement profiles: a reader cannot tell a Core pass from
a Full one, and a tool that targets Core gets failed on checks it never claimed.

**A Core-scoped run reports no Bronze/Silver/Gold grade.** The bands above are defined over the Full set, so a
grade computed over Core would be a different quantity wearing the same name. The schema refuses a report
carrying both `profile: "core"` and a `grade`. A Core run answers Core-conforming or not, which the conformance
score and the MUST-failure list already carry.

A report SHOULD also record the `sha256` and `filename` of the bytes it scored. A score is a claim about one
specific file, and a version string does not identify one: a wheel rebuilt from the same version is a different
artifact, and without the digest a report cannot be matched back to what was actually judged.

## The Checks

### A. Baseline Conventions (12 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLI-001 | M | POSIX option syntax | `-` short options, `--` terminator, options-before-operands accepted | [POSIX XBD §12.2](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap12.html) | 2 |
| MIRI-CLI-002 | M | Conforming --help | `--help` prints to stdout, exits 0, never pages or blocks | [GNU Coding Standards §4.7](https://www.gnu.org/prep/standards/html_node/_002d_002dhelp.html) | 2 |
| MIRI-CLI-003 | M | --version | Prints version to stdout, exits 0 | [GNU Coding Standards §4.7](https://www.gnu.org/prep/standards/html_node/_002d_002dversion.html) | 1 |
| MIRI-CLI-004 | S | Per-subcommand help | `<cli> <sub> --help` works for every subcommand | [clig.dev](https://clig.dev/) *(informative)* | 1 |
| MIRI-CLI-005 | S | Color & TTY discipline | Honors `NO_COLOR`; detects non-TTY and drops decoration | [no-color.org](https://no-color.org/) / [clig.dev](https://clig.dev/) | 2 |
| MIRI-CLI-006 | M | Non-interactive default | No command blocks on a prompt when stdin is not a TTY | [CLI Spec §2.5](cli-lifecycle-specification.md) / [anc.dev](https://anc.dev/) *(informative)* | 3 |
| MIRI-CLI-007 | S | Pipeline composability | Handles SIGPIPE cleanly; accepts stdin where input is expected | [clig.dev](https://clig.dev/) *(informative)* | 1 |

### B. Machine Output (18 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLI-008 | M | JSON everywhere | Every command supports JSON output | [CLI Spec §2.5](cli-lifecycle-specification.md) | 4 |
| MIRI-CLI-009 | M | One output flag | The same flag (e.g. `--json`) selects it on every command — no per-command variants | [Landscape §2.3 (Chow)](landscape-and-prior-art.md) | 2 |
| MIRI-CLI-010 | M | schema_version stamped | Every JSON payload carries top-level `schema_version` | [CLI Spec §3.1](cli-lifecycle-specification.md) | 3 |
| MIRI-CLI-011 | M | Clean payload channel | No ANSI codes, prose, or warnings mixed into stdout JSON | [CLI Spec §2.5](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-012 | S | Deterministic ordering | Same inputs produce identically ordered output | [Landscape §2.1 P03](landscape-and-prior-art.md) *(informative)* | 2 |
| MIRI-CLI-013 | M | Structured errors | Failures emit JSON with a stable machine `error.code` | [CLI Spec §6](cli-lifecycle-specification.md) | 3 |
| MIRI-CLI-014 | S | Recoverable errors | Errors carry `retryable` and `suggestions` | [CLI Spec §6](cli-lifecycle-specification.md) / [Signaling §3.3-3](update-and-vulnerability-signaling.md) | 2 |

### C. Identity & Introspection (22 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLI-015 | M | --describe implemented | Machine-readable introspection output exists and is valid JSON | [CLI Spec §3](cli-lifecycle-specification.md) | 3 |
| MIRI-CLI-016 | M | Identity purl | `identity.purl` present, well-formed, agreeing with the advisory ecosystem it declares | [CLI Spec §3.1](cli-lifecycle-specification.md) / [purl spec](https://github.com/package-url/purl-spec) | 3 |
| MIRI-CLI-017 | M | Version coherence | `identity.version` equals the binary's actual `--version` | [CLI Spec §9-1](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-018 | M | Wire schema versioned | Top-level `schema_version` is independent of the release version | [CLI Spec §3.1](cli-lifecycle-specification.md) | 1 |
| MIRI-CLI-019 | M | Distribution declared | `identity.distribution` is `open-source` or `private` | [CLI Spec §3.1](cli-lifecycle-specification.md) | 1 |
| MIRI-CLI-020 | M | Support block | `support` present with valid `status` | [CLI Spec §3.2](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-021 | M | EOL coherence | `support.status` `deprecated`/`eol` ⇒ `replacement` present | [CLI Spec §3.2](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-022 | M | Advisory sources | ≥1 valid entry in `advisory_sources` | [CLI Spec §4](cli-lifecycle-specification.md) / [OSV schema](https://ossf.github.io/osv-schema/) | 3 |
| MIRI-CLI-023 | M | Private-source rule | `distribution: private` does not rely solely on public OSV | [CLI Spec §4](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-024 | M | Composition legible | Standalone binary carries embedded module info or references a release SBOM (*conditional*: registry-distributed CLIs are out of scope, excluded rather than passed) | [CLI Spec §3.1/§7.1](cli-lifecycle-specification.md) / [CycloneDX](https://cyclonedx.org/)/[SPDX](https://spdx.dev/) | 3 |

### D. Update & Changelog (14 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLI-025 | M | check-update implemented | `check-update --json` returns the specified shape | [CLI Spec §5.1](cli-lifecycle-specification.md) | 4 |
| MIRI-CLI-026 | M | Passive by default | No implicit update check on normal invocations; nothing printed to other commands' stdout | [CLI Spec §5.1](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-027 | M | Offline degradation | Offline returns `update_available: null`, exit 0 — not an error | [CLI Spec §5.1](cli-lifecycle-specification.md) | 1 |
| MIRI-CLI-028 | M | Security urgency | `urgency: security` set when an advisory covers the running version | [CLI Spec §5.1](cli-lifecycle-specification.md) | 2 |
| MIRI-CLI-029 | M | changelog --since | `changelog --since <v> --json` implemented | [CLI Spec §5.2](cli-lifecycle-specification.md) | 4 |
| MIRI-CLI-030 | M | Changelog coverage | Output covers added/removed/deprecated surfaces, schema bumps, exit-code changes (*conditional*: needs a prior release)| [CLI Spec §5.2](cli-lifecycle-specification.md) | 1 |

### E. Deprecation Coherence (22 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLI-031 | M | Lifecycle blocks | Every deprecated flag/subcommand carries a `lifecycle` object (*conditional*: no deprecated surfaces to check)| [CLI Spec §6](cli-lifecycle-specification.md) | 3 |
| MIRI-CLI-032 | M | Two-phase fields | `deprecated_since` and `removed_in`/`replacement` populated (*conditional*: no deprecated surfaces to check)| [CLI Spec §6.1](cli-lifecycle-specification.md) / [RFC 9745](https://datatracker.ietf.org/doc/html/rfc9745) + [RFC 8594](https://datatracker.ietf.org/doc/html/rfc8594) | 2 |
| MIRI-CLI-033 | M | Teaching errors | Invoking a removed surface yields the structured error (code, `retryable: false`, `suggestions`) — not a generic parse failure (*conditional*: no removed surfaces to invoke)| [CLI Spec §6/§6.3-4](cli-lifecycle-specification.md) | 4 |
| MIRI-CLI-034 | M | Warnings on stderr | Grace-period deprecation warnings never touch stdout (*conditional*: no deprecated surfaces to check)| [CLI Spec §2.5](cli-lifecycle-specification.md) / [Signaling §3.3-5](update-and-vulnerability-signaling.md) | 2 |
| MIRI-CLI-035 | M | Grace period | Deprecated surfaces function for ≥1 minor release before removal (*conditional*: needs a prior release)| [CLI Spec §7.3](cli-lifecycle-specification.md) / [K8s deprecation policy](https://kubernetes.io/docs/reference/using-api/deprecation-policy/) *(informative)* | 3 |
| MIRI-CLI-036 | M | Changelog coherence | Every deprecation appears in `changelog --since` of the deprecating release (*conditional*: no deprecations to appear)| [CLI Spec §6.3-1](cli-lifecycle-specification.md) | 3 |
| MIRI-CLI-037 | M | No silent removals | Every removed surface was deprecated in ≥1 earlier release (*conditional*: no removed surfaces)| [CLI Spec §6.3-2](cli-lifecycle-specification.md) | 3 |
| MIRI-CLI-038 | M | Replacements resolve | Every `replacement` names a surface in the current `--describe` (*conditional*: no deprecated surfaces to check)| [CLI Spec §6.3-3](cli-lifecycle-specification.md) | 2 |

### F. Safety (12 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLI-039 | M | Dry run on writes | Every mutating command supports `--dry-run` with faithful simulation | [Landscape §2.2 (anc.dev)](landscape-and-prior-art.md) / [CLI Spec §9](cli-lifecycle-specification.md) | 4 |
| MIRI-CLI-040 | M | Danger marked | Destructive operations flagged as such in `--describe` | [Landscape §2.1 P16](landscape-and-prior-art.md) | 3 |
| MIRI-CLI-041 | M | Read/write visible | The read-vs-write nature of each command is determinable from `--describe`/`--help` alone | [Landscape §2.2 (anc.dev)](landscape-and-prior-art.md) | 2 |
| MIRI-CLI-042 | S | Safe retries | Mutations support idempotency keys or optimistic-lock version guards | [Landscape §2.3 (desk) / §2.4 (Docker)](landscape-and-prior-art.md) | 2 |
| MIRI-CLI-043 | S | Graceful cancellation | SIGINT/SIGTERM cleans up partial state before exit | [Landscape §2.1 P11](landscape-and-prior-art.md) | 1 |

## Extension Checks

Extension checks carry **weight 0** and are reported for health only. They never move a conformance score, and a
linter MUST report them separately from the weighted set so that neither is mistaken for the other.

The namespace exists so that a rule can be defined and reported before it is weighted. The weighted set sums to
exactly 100, so funding a new check means taking weight from one that has been scoring real artifacts for
releases. Doing that for a field no tool emits yet would move every artifact's score to make room for an
obligation nothing can currently satisfy. An extension check puts the rule on the record, lets a maintainer act on
it, and leaves the decision to weight it for a release where the evidence of adoption exists.

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-CLIX-001 | S | Model use declared | Every command in a `describe-v2` document carries `uses_model`, `false` included (*conditional*: needs a v2 document) | [CLI Spec §6.5](cli-lifecycle-specification.md) / [schema](../../schemas/describe-v2.json) | 0 |

## Category Summary

| Category | Points | Checks |
|---|---|---|
| A. Baseline Conventions | 12 | 001–007 |
| B. Machine Output | 18 | 008–014 |
| C. Identity & Introspection | 22 | 015–024 |
| D. Update & Changelog | 14 | 025–030 |
| E. Deprecation Coherence | 22 | 031–038 |
| F. Safety | 12 | 039–043 |
| **Total** | **100** | **43** |

## Check Definitions (Source of Truth)

The standard's vocabulary: each *requirement* in a spec is verified by a *check*; each check failure instance is a
*violation*. (The word "alert" is deliberately unused, left to tooling layers such as code-scanning dashboards.)

Every check in this table has a canonical definition file in [`checks/`](checks/) — one YAML document per check
(`checks/MIRI-CLI-NNN.yaml`), validated against [check-v3.json](../../schemas/check-v3.json). Each file carries the check's
name, level, category, weight, short and long descriptions, an example violation, a suggested fix, the standards
references, versioning (`added_in`/`withdrawn_in`), canonical
URLs (`urls.definition` on GitHub, `urls.html` on the published site — for linter reports to link), and — critically —
the **canonical severity**: a default
severity (`LOW`/`MINOR`/`MEDIUM`/`HIGH`/`CRITICAL`, numeric 1–5) and the `violation_unit` defining what counts as one
violation.

The severity assignment exists so that magnitude-aware health scoring is comparable across implementations: severity is
defined by the standard, never by the linter. Linter implementations MUST consume these definitions rather than
maintaining their own copies, and MUST NOT override severity or violation units. Per-instance checks additionally carry a
canonical `population_unit` — the denominator for report-level violation density; populations are reported,
never scored, and never invented by implementations. Definitions also declare `requirements` — the operating capabilities
(`network`, `previous-release`, `execution`) beyond the target's baseline analysis mode a check needs; a linter
lacking one MUST skip with the fixed reason, and MUST NOT skip otherwise.

This table is the human rendering of the same data; the YAML files are authoritative, and coherence between the two
(IDs, levels, weights, and the 100-point sum) is verified mechanically.

## Notes for Linter Implementers

- Report each check by its stable ID (`MIRI-CLI-NNN`); IDs are never renumbered — retired checks are marked *withdrawn*
  and their weight redistributed in a new minor version of this checklist.
- Checks declaring `previous-release` in their definition's `requirements` (030/033/035/036/037) need a prior
  release; linters SHOULD obtain it via `check-update`'s `manifest` and degrade to *skipped (weight forfeited,
  reported)* when unavailable. The `requirements` field in each check definition is the authoritative list of such
  constraints and their fixed skip reasons.
- References marked *(informative)* cite community practice (clig.dev, anc.dev, Agent-First CLI principles) that has no
  normative authority — the normative source for those checks is the Miri CLI specification itself; the citation records
  lineage per the [landscape survey](landscape-and-prior-art.md).
- A conditional check states the predicate that decides whether it applies as the first clause of its `fires_when`
  list, marked `APPLICABILITY`, and that clause says whether failing the predicate *excludes* the check (its weight
  leaves the denominator) or *forfeits* it (reported, and the artifact's conformance is undetermined). Read it before
  anything else in the check: an exclusion moves weight out of the score's denominator, so two linters that draw the
  line differently report different scores for the same CLI. `make consistency` fails a conditional check that states
  no such clause.
- Two checks carry a trigger that fires only on a describe-v2 document: 013's `error_codes` clause and 041's
  `open_world` clause. Nothing in this checklist requires adopting v2, so a CLI still emitting v1 never trips either,
  and the obligations are in that sense escapable. This is deliberate and not a gap being left open by accident: a v2
  field cannot be demanded of a document whose schema does not define it, and the alternative - making v2 adoption
  itself a MUST - would fail every conforming CLI released before v2 existed. The checks remain unconditional because
  their other triggers apply to both versions; only those two clauses wait for the migration.
- Machine-readable form: the [`checks/`](checks/) directory is the per-check source of truth; an aggregated
  `checklist.json` remains a planned convenience deliverable — this document and the
  JSON must be generated from one source.

## Companion

- [Python Linter Checklist](../python/linter-checklist.md) — the same model for wheels (`MIRI-PY-NNN`).
