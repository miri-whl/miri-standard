# Miri Linter Checklist: Python Wheels

*Specification Version: 0.3-draft*
*Status: Draft*
*Created: 2026*

## Purpose

The explicit, numbered list of every check a Miri-conformance linter runs against a Python wheel, with the standard each
check derives from and a scoring weight. Linter projects implement checks by number (`MIRI-PY-001` … `MIRI-PY-045`,
of which 43 are active and two withdrawn); the
weights sum to exactly **100**, so a wheel's Miri score is the sum of the weights of its passing checks over the weights
of the checks that **applied** — see the Scoring Model below, which is not simply a total out
of 100 when checks are excluded or forfeited.

## Scoring Model

- **Score** = Σ weights of passing checks ÷ Σ weights of *applicable* checks, as a percentage (0–100).
- **Level** column: **M** (MUST — required for conformance) or **S** (SHOULD — quality signal).
- A wheel with any failing **M** check is **non-conforming regardless of score**; its score is still reported, capped at
  74, to show distance from conformance.
- **Not-applicable is not a pass.** A *conditional* check whose condition does not apply is **not applicable**: it
  is **excluded from both** the numerator and the denominator — removed from the calculation, never counted as a
  failure — and the report MUST carry the not-applicable count and the effective denominator beside the score. The
  score is therefore a percentage of what was actually assessed.

  This replaces an earlier rule under which such a check scored its full weight automatically. That rule made the
  score a function of project age: an artifact with nothing to deprecate collected the whole deprecation category for
  free, and a mature artifact that had genuinely deprecated something had to earn the same points. Two scores of 75
  meant different things and could not be compared, which is the one thing a score exists to allow. Found by scoring
  a real CLI, where 20 of 100 points were awarded for never having deprecated anything.
- **First releases are not penalized.** The previous-release checks (MIRI-PY-030, 034) are *conditional*: a first
  release has no prior release to diff against, so they are not applicable and leave the denominator — a first
  release is scored on what it can be scored on, and can still reach Gold. Note the precedence rule above: this holds
  where the linter can **establish** that no prior release exists. Where it merely cannot reach one, it cannot
  distinguish a first release from an unreachable predecessor, and those checks are *forfeited* rather than excluded.
  The score is identical either way; the difference is that the forfeit leaves conformance undetermined for those
  checks, which is the honest report of not knowing.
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
- **Where a check is both conditional and capability-gated, evaluate the condition first.** Eight python-wheel
  checks carry a
  `conditional` flag *and* a `requirements` entry, and the order decides which they become:
  1. The condition **provably does not apply** → **excluded**. The capability is irrelevant.
  2. The condition **provably applies** and the capability is absent → **forfeited**.
  3. **Whether the condition applies cannot itself be decided** → **forfeited**, because a condition that cannot be
    settled is
     ignorance rather than scope.
- **Three checks gate rather than score.** `MIRI-PY-001` (wheel structure), `002` (core metadata) and `003`
  (version scheme) carry `scoring: gate` and weight 0. They remain MUSTs and an artifact failing any of them is
  non-conforming, exactly as before; what changed is that they are no longer *measured*. A precondition is not a
  measurement.

  The reason is empirical. These are properties an index enforces at upload, so every correctly built wheel earns
  all three, and the Packaging Baseline could not distinguish a Miri-ready wheel from any other — five unrelated
  wheels scored against the checklist returned an identical 8/10. Ten points of a hundred carried no information
  about the thing the standard exists to measure.

  It matters more after renormalization, not less, and that is the part worth stating because both sides of the
  discussion initially had it backwards. Scoring over *applicable* weight shrinks the denominator, and a constant
  numerator over a smaller denominator is a **larger** share: the Baseline's constant contribution went from
  8/100 (8%) to 8/57 (14%) for a wheel scored with no capabilities and nothing to deprecate. Renormalizing alone
  would have nearly doubled the fraction of a conformance score that carries nothing. Gating brings it to 2/57
  (3.5%).

  Those denominators are profile-specific and worth stating rather than quoting, because a reader who computes a
  different one has not made an error. Summing the weights that remain after exclusions and forfeits: **57** for a
  wheel with no capabilities available and no deprecation history, **75** for one where every condition applies but
  no capability is available. Both are derived from the check definitions; neither is a property of the standard.

  `MIRI-PY-004` and `005` stay scored. They are SHOULDs — declarative build config and publish attestations — and
  `005` is the only check in the category whose result varies, so removing it would discard the category's only
  signal.

  The six freed points went to the checks whose *contents* the standard cares about most: `007` and `008`
  (+2 each, the two content-bearing metadata documents) and `014` and `015` (+1 each, the two MUSTs that examples
  exist and run).

  One of those recipients, `015`, requires `execution`, so in the default offline posture its extra point leaves
  the denominator with it and the redistribution is worth 5 rather than 6. That is deliberate. Steering weight away
  from capability-gated checks would systematically under-weight exactly the obligations that need a capability to
  verify, which is a worse distortion than the one being fixed — and every weight in the checklist already behaves
  this way. Noted because a reader comparing an offline number against a documented total should know why they
  differ.

- **In the default posture, conformance is `undetermined` — and that is the correct answer, not a bug.**
  `MIRI-PY-015`, `036` and `040` are MUST-level and require `execution`. A linter run without execution forfeits
  them, and a forfeited MUST leaves conformance undetermined, so every artifact scored that way reports
  `undetermined` rather than a grade.

  How many it forfeits depends on what the wheel declared. `040` is not conditional, so its obligation always
  applies and a run without execution forfeits it on every wheel. `015` and `036` became conditional on the
  artifact being a library at 0.10.0 (§3.4 of the lifecycle specification): a wheel declaring
  `artifact_kind: "tool"` **excludes** them rather than forfeiting them, because the condition provably does not
  apply and the capability is then irrelevant. A library, or any wheel that declares nothing, forfeits all three
  exactly as before. A tool forfeits one, and `undetermined` is still the answer, since one forfeited MUST is
  enough.

  This is stated because it will otherwise be read as a defect. A team implementing the rules correctly sees
  `undetermined` on every wheel, concludes their scorer is broken, and "fixes" it by suppressing forfeits in
  grading — which restores exactly the incomparability the scoring model exists to prevent. The honest reading is
  the plain one: a wheel's runtime behavior cannot be verified without running it, so a static-only run does not
  know whether the artifact conforms. It reports the score it could compute, its denominator, and that the verdict
  is undetermined.

  To obtain a conformance verdict, run with `execution` available. To obtain a comparable one, run with `network`
  and `previous-release` too. What a linter must not do is report a verdict it did not establish.

- **There is no coverage floor, deliberately.** A small denominator usually means a *simpler* artifact rather than a
  worse one, and withholding a grade for having less surface would penalize simplicity. A score is made interpretable
  by its denominator traveling with it, not by a minimum. A linter MUST NOT impose a floor of its own: one linter with
  a floor and one without produce incomparable grades, which defeats the purpose of scoring at all.
- **Gold additionally requires provenance**: a public-index wheel reaches Gold only if MIRI-PY-005 (PEP 740
  attestations) passes — provenance is the anchor for every trust decision the metadata supports (Lifecycle §9.5). A
  wheel otherwise scoring ≥90 without attestations is capped at Silver.

**Grade bands**: 90–100 **Gold** (agent-native) · 75–89 **Silver** (agent-ready) · 50–74 **Bronze** (partially legible)
· <50 non-conforming.

## Conformance Profiles

Two profiles let a package adopt Miri incrementally:

- **Miri Core** — the identity, security, and lifecycle layer a well-maintained package can adopt in a day without
  building an agent-metadata generation pipeline: the packaging baseline (MIRI-PY-001–005), JSON hygiene (MIRI-PY-013),
  the hand-authorable `lifecycle.json` identity and advisory fields (MIRI-PY-018–023), support-status coherence
  (MIRI-PY-033), and graceful degradation (MIRI-PY-040). A package is **Core-conforming** when it passes every MUST
  check in this 14-check set. Core is the recommended on-ramp and the standard's most defensible layer.
- **Miri Full** — all 43 active checks, adding the generated agent-metadata surface (sdk-manifest, usage-patterns, changelog),
  embedded examples, deprecation-coherence machinery, and discovery APIs. The Bronze/Silver/Gold score is computed over
  the Full set.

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

## Reachability

**Every path a check requires of a wheel is relative to an installed import package, and is satisfied only when
the installed package can open it** — in practice, when
`importlib.resources.files(<import package>).joinpath(<path>)` resolves to a file. A member that installs outside
every import package, including any member routed through the PEP 427 `.data` scheme, does **not** satisfy a check
that requires that path, regardless of its presence in the archive or in `RECORD`.

This is stated once here rather than repeated in each check, and it governs every check that requires a path:
`MIRI-PY-006`, `014`, `015`, `037`, `038`, and `014`'s T3 clause (the join withdrawn `MIRI-PY-016` performed).
Added at 0.7.4 and changing no check's weight, level or intent.

**Why it needed saying.** It was not merely unstated — two checks said the opposite. `MIRI-PY-014` required
`examples/quickstart.py` *"present in the built wheel"* and fired when it was *"absent from the built wheel"*, which
is archive presence, the reading this clause excludes. An implementer following that text literally produced the
defect; they would have had to contradict the check to be correct. Reported by the miri-py team, who implemented it
twice three weeks apart — the second time in `MIRI-PY-006`, whose own text already said "under any import package",
which is how a rule that lives in one check's prose fails to reach the rest.

A wheel that routes `examples/` or `agent-metadata/` through `.data` installs those files to `<venv>/examples/`,
detached from the package, where `importlib.resources` cannot reach them and no consumer will look. The files exist
and are listed. Nothing that needs them can open them.

**Remediation text must distinguish absent from orphaned.** The two have opposite fixes: a producer who shipped
nothing has to write the file; a producer whose file installs out of reach has already written it and has to move
it. A check failing on reachability SHOULD name the path the file actually shipped at, because telling a producer
who wrote a quickstart to write a quickstart sends them looking for a file that is already there.

## The Checks

### A. Packaging Baseline (4 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-PY-001 | M | Wheel structure valid | `.dist-info/` with `METADATA`, `WHEEL`, `RECORD`; archive matches RECORD | [PEP 427](https://peps.python.org/pep-0427/) / [Binary Distribution Format](https://packaging.python.org/en/latest/specifications/binary-distribution-format/) | 0 |
| MIRI-PY-002 | M | Core metadata valid | `METADATA` parses as Core Metadata 2.x; name normalized | [PEP 566](https://peps.python.org/pep-0566/) / [PEP 503](https://peps.python.org/pep-0503/) | 0 |
| MIRI-PY-003 | M | Version scheme valid | Version parses under the canonical scheme | [PEP 440](https://peps.python.org/pep-0440/) | 0 |
| MIRI-PY-004 | S | Declarative build config | `pyproject.toml` with `[project]` table drives the build | [PEP 621](https://peps.python.org/pep-0621/) / [PEP 517](https://peps.python.org/pep-0517/) | 2 |
| MIRI-PY-005 | S | Publish attestations | Release carries index-hosted attestations (provenance) (*conditional*: public-index releases only)| [PEP 740](https://peps.python.org/pep-0740/) | 2 |

### B. Agent Metadata Core (24 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-PY-006 | M | agent-metadata/ present | Directory exists in the package | [Miri Wheel Ext. §3.2](miri-python-wheel-extensions.md) | 2 |
| MIRI-PY-007 | M | sdk-manifest.json valid | Present and validates against schema (*conditional*: library only) | [Agent Metadata §4.1](miri-agent-metadata-specification.md) / [schema](../../schemas/sdk-manifest-v1.json) | 5 |
| MIRI-PY-008 | M | usage-patterns.json valid | Present and validates against schema (*conditional*: library only) | [Agent Metadata §4.2](miri-agent-metadata-specification.md) / [schema](../../schemas/usage-patterns-v1.json) | 4 |
| MIRI-PY-009 | M | migration-guide.json valid | Present for any non-initial release; validates; reports a measured delta, not an all-zeros guide (*conditional*) | [Agent Metadata §4.3](miri-agent-metadata-specification.md) / [schema](../../schemas/migration-guide-v1.json) | 3 |
| MIRI-PY-045 | S | Precomputed code index declared | An index ships under `.dist-info/`, is listed in RECORD, and `sdk-manifest.json` `code_index` names its path and format | [Miri Wheel Ext. §5.5](miri-python-wheel-extensions.md) / [SCIP](https://github.com/sourcegraph/scip) | 1 |
| MIRI-PY-011 | M | Build-time generation | `generated_at` timestamps within the build window; not hand-edited afterward | [Agent Metadata §5](miri-agent-metadata-specification.md) | 2 |
| MIRI-PY-012 | M | Version coherence | `sdk_version` in every metadata file equals the wheel version | [Agent Metadata §4.1](miri-agent-metadata-specification.md) | 2 |
| MIRI-PY-013 | M | JSON hygiene | All metadata files parse as strict UTF-8 JSON (no NaN/Infinity, no comments) | RFC 8259 | 2 |
| MIRI-PY-041 | M | changelog.json valid | Present for any non-initial release; validates against schema (*conditional*) | [Agent Metadata §4.7](miri-agent-metadata-specification.md) / [schema](../../schemas/changelog-v1.json) | 3 |

### C. Examples (12 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-PY-014 | M | Quickstart exists | `examples/quickstart.py` present (*conditional*: library only) | [Miri Wheel Ext. §5.1](miri-python-wheel-extensions.md) | 5 |
| MIRI-PY-015 | M | Examples runnable | Every example compiles; runs in a clean virtual environment (except external credentials) (*conditional*: library only) | [Miri Wheel Ext. §7.2.2](miri-python-wheel-extensions.md) | 5 |
| MIRI-PY-017 | S | Error handling shown | Examples demonstrate the package's error/exception handling | [Miri Wheel Ext. §7.2.2](miri-python-wheel-extensions.md) | 2 |

*Withdrawn at 0.6.0:* **MIRI-PY-016** (Example index coherent, 2 points). Its both-ways index/file join is now
MIRI-PY-014's T3 clause and its weight moved there. The ID and its definition file remain.

*Withdrawn at 0.7.3:* **MIRI-PY-010** (api-graph.json valid, 1 point), together with the document it validated.
`api-graph.json` carried a name and a kind per node — no signature, no position, no identity surviving a rename,
and no way to tell whether a symbol changed shape between releases, which is the half of API change a consumer
most needs to hear about. It was optional and nothing but this check read it; the delta checks that need
structure (030, 043, 044) read `sdk-manifest.json` `api_index`. Its weight moved to MIRI-PY-045, which asks for
an index in a published format rather than one this standard maintains. The ID and its definition file remain.

### D. Identity & Security (23 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-PY-018 | M | lifecycle.json valid | Present and validates against schema | [Lifecycle Spec §3](lifecycle-security-metadata.md) / [schema](../../schemas/lifecycle-v1.json) | 4 |
| MIRI-PY-019 | M | purl coherence | `identity.purl` name+version exactly match `METADATA` | [purl spec](https://github.com/package-url/purl-spec) / [Lifecycle §8.2](lifecycle-security-metadata.md) | 3 |
| MIRI-PY-020 | M | Distribution & registry declared | `distribution` set; `registry` a well-formed index URL | [Lifecycle §3.1](lifecycle-security-metadata.md) | 2 |
| MIRI-PY-021 | M | Advisory sources present | ≥1 entry in `advisory_sources`, valid type and URL | [Lifecycle §3.1](lifecycle-security-metadata.md) / [OSV schema](https://ossf.github.io/osv-schema/) | 2 |
| MIRI-PY-022 | M | Private-source rule | `distribution: private` does not rely solely on public OSV | [Lifecycle §5.1](lifecycle-security-metadata.md) | 3 |
| MIRI-PY-023 | M | Update check declared | `update_check` type/URL valid (PyPI JSON or PEP 700 index) | [Lifecycle §3.1](lifecycle-security-metadata.md) / [PEP 691](https://peps.python.org/pep-0691/)/[700](https://peps.python.org/pep-0700/) | 2 |
| MIRI-PY-024 | M | SBOM when bundling | Wheels with non-Python components carry `.dist-info/sboms/` (*conditional*; binary-extension detection triggers it) | [PEP 770](https://peps.python.org/pep-0770/) / [Lifecycle §3.2](lifecycle-security-metadata.md) | 4 |
| MIRI-PY-025 | S | SBOM purls resolvable | SBOM component purls are well-formed (*conditional*) | [PEP 770](https://peps.python.org/pep-0770/) / [purl spec](https://github.com/package-url/purl-spec) | 1 |
| MIRI-PY-026 | S | VEX well-formed | `vex` URL, if present, serves an OpenVEX/CycloneDX VEX document | [OpenVEX](https://github.com/openvex/spec) | 1 |
| MIRI-PY-027 | S | Security policy declared | `support.security_policy` present and resolvable | [Lifecycle §3.1](lifecycle-security-metadata.md) | 1 |

### E. Deprecation & Lifecycle Coherence (28 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-PY-028 | M | PEP 702 markers | Every interface listed as deprecated carries `@deprecated`; decorator message names replacement + removal version (*conditional*: no deprecated surfaces to check)| [PEP 702](https://peps.python.org/pep-0702/) / [Lifecycle §6.1](lifecycle-security-metadata.md) | 3 |
| MIRI-PY-029 | M | Inventory derived | Every PEP 702 marker appears in `migration-guide.json` `deprecations` (*conditional*: no deprecated surfaces to check)| [Lifecycle §6.2/§6.4-1](lifecycle-security-metadata.md) | 3 |
| MIRI-PY-030 | M | No silent removals | Every public interface removed since the prior release was listed in an earlier release's `deprecations` (*conditional*: needs a prior release)| [Lifecycle §6.4-2](lifecycle-security-metadata.md) | 4 |
| MIRI-PY-031 | M | Replacements resolve | Every `deprecations[].replacement` exists in the new `sdk-manifest.json` (*conditional*: no deprecated surfaces to check)| [Lifecycle §6.4-3](lifecycle-security-metadata.md) | 3 |
| MIRI-PY-032 | M | Removal versions sane | Every `removal_version` is greater than the current release (*conditional*: no deprecated surfaces to check)| [Lifecycle §6.4-3](lifecycle-security-metadata.md) / [PEP 440](https://peps.python.org/pep-0440/) | 2 |
| MIRI-PY-033 | M | Support status coherent | `support.status` in enum; `deprecated`/`eol` ⇒ `replacement` present | [Lifecycle §3.1](lifecycle-security-metadata.md) / [schema](../../schemas/lifecycle-v1.json) | 2 |
| MIRI-PY-034 | S | Grace period | Deprecated interfaces survive ≥2 releases before removal (*conditional*: needs a prior release)| [PEP 387](https://peps.python.org/pep-0387/) / [Lifecycle §6.1](lifecycle-security-metadata.md) | 2 |
| MIRI-PY-035 | S | Runtime warnings fire | Importing/calling deprecated interfaces emits `DeprecationWarning` (*conditional*: no deprecated surfaces to check)| [PEP 565](https://peps.python.org/pep-0565/) | 2 |
| MIRI-PY-042 | M | Version silence | `changelog.json` `releases[0].version` equals the wheel's version (*conditional*: document present) | [Agent Metadata §4.7](miri-agent-metadata-specification.md) | 3 |
| MIRI-PY-043 | M | Uncovered delta | Every interface in the measured API delta appears in `releases[0]` (*conditional*: needs a prior release; forfeits rather than excludes when `surface_coverage` is `declared`) | [Agent Metadata §4.7](miri-agent-metadata-specification.md) / [Lifecycle §6.4-2](lifecycle-security-metadata.md) | 2 |
| MIRI-PY-044 | M | Dangling claim | Every symbol named in `changelog.json` resolves in the current or previous `api_index` (*conditional*: document present) | [Agent Metadata §4.7](miri-agent-metadata-specification.md) | 2 |

### F. Discovery & Degradation (9 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-PY-036 | M | Discovery and manifest verification | Discovery functions work; `sdk-manifest` api_index agrees with the installed API surface in both directions (*conditional*: library only) | [Miri Wheel Ext. §6](miri-python-wheel-extensions.md) / [Agent Metadata §4.1](miri-agent-metadata-specification.md) | 3 |
| MIRI-PY-037 | S | Embedded docs present | `docs/` directory with API reference and troubleshooting | [Miri Wheel Ext. §5.3](miri-python-wheel-extensions.md) | 2 |
| MIRI-PY-038 | S | Templates coherent | `TEMPLATES.json` entries ↔ template files; placeholders documented | [Miri Wheel Ext. §4.4](miri-python-wheel-extensions.md) | 1 |
| MIRI-PY-039 | S | Prompt templates valid | `prompt-templates.md`, if present, follows the specified structure | [Agent Metadata §4.4](miri-agent-metadata-specification.md) | 1 |
| MIRI-PY-040 | M | Graceful degradation | Package imports and functions normally with all Miri metadata stripped | [Miri Wheel Ext. §8.3](miri-python-wheel-extensions.md) | 2 |

## Category Summary

| Category | Points | Checks |
|---|---|---|
| A. Packaging Baseline | 4 | 001–005 (001–003 gate) |
| B. Agent Metadata Core | 24 | 006–009, 011–013, 041, 045 (010 withdrawn) |
| C. Examples | 12 | 014–017 (016 withdrawn) |
| D. Identity & Security | 23 | 018–027 |
| E. Deprecation & Lifecycle Coherence | 28 | 028–035, 042–044 |
| F. Discovery & Degradation | 9 | 036–040 |
| **Total** | **100** | **43 active** |

## Check Definitions (Source of Truth)

The standard's vocabulary: each *requirement* in a spec is verified by a *check*; each check failure instance is a
*violation*. (The word "alert" is deliberately unused, left to tooling layers such as code-scanning dashboards.)

Every check in this table has a canonical definition file in [`checks/`](checks/) — one YAML document per check
(`checks/MIRI-PY-NNN.yaml`), validated against [check-v3.json](../../schemas/check-v3.json). Each file carries the check's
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

- Report each check by its stable ID (`MIRI-PY-NNN`); IDs are never renumbered — retired checks are marked *withdrawn*
  and their weight redistributed in a new minor version of this checklist.
- A conditional check states the predicate that decides whether it applies as the first clause of its `fires_when`
  list, marked `APPLICABILITY`, and that clause says whether failing the predicate *excludes* the check (its weight
  leaves the denominator) or *forfeits* it (reported, and conformance undetermined). Read it before anything else in
  the check: an exclusion changes the denominator, so two linters that draw the line differently report different
  scores for the same wheel. `make consistency` fails a conditional check that states no such clause, and fails an
  unconditional one that states a clause anyway, since nothing would ever honour it.
- Checks declaring `previous-release` in their definition's `requirements` (currently MIRI-PY-030 and 034 alone —
  029/031 are computable from the current wheel) need the prior release; linters SHOULD fetch it via the declared
  `update_check` endpoint and degrade to *skipped (weight forfeited, reported)* when unavailable. The `requirements`
  field in each check definition is the authoritative list of such constraints and their fixed skip reasons.
- Linter output is schematized: the score computation follows [`scoring-v1.json`](../../schemas/scoring-v1.json) and
  the emitted report follows [`lint-report-v1.json`](../../schemas/lint-report-v1.json) (both draft — reconcile with the
  reference linter). The report's top-level version field is `schema_version`, never `report_version`.
- Machine-readable form: the [`checks/`](checks/) directory is the per-check source of truth; an aggregated
  `checklist.json` remains a planned convenience deliverable, following the same
  schema-as-data rule as everything else in Miri — this document and the JSON must be generated from one source.

## Companion

- [CLI Linter Checklist](../cli/linter-checklist.md) — the same model for command-line tools (`MIRI-CLI-NNN`).
