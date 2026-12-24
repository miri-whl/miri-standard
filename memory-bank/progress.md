# Progress

_Last updated: 2026-12-23 (0.12.0)._

## What exists

- **Check corpus**: per-check YAML definitions for the Python and CLI targets under `standards/<target>/checks/`,
  governed by `schemas/check-v3.json`, with weights summing to 100 per target. Since 0.6.0 a substance-bearing
  check may declare `tiers` and earn its weight as a cumulative schedule rather than a bit.
- **Specs**: Python wheel extensions, agent metadata, lifecycle/security metadata, artifact lifecycle, and CLI
  lifecycle/signaling documents under `standards/`.
- **Schemas**: twenty draft-07 schemas, all indexed in `schemas/README.md` (the index is gated) — `check-v3.json`
  current, `check-v2.json` and `check-v1.json` retained frozen at their published bytes because a consumer pinned
  there is old rather than wrong, `changelog-v1.json` new at 0.6.0, `scoring-v2.json` new at 0.7.0 superseding v1
  for the tier arithmetic (v1 stays published and frozen) — one per metadata file, the check-definition format, the
  introspection document, the surface envelope, the agent event, the trigger response, and the two report formats.
  New at 0.10.0: `error-envelope-v1.json`, the first schema the failure response has ever had, and
  `describe-v2.json`, which supersedes `cli-describe-v1.json` (now frozen) and drops the `cli-` prefix because a
  server shipping no command line should not validate against a file called `cli-describe`.
- **Consumption suite** (`standards/consumption/`): Discovery Contract, Consumption Map, Consumer Conformance,
  Surface Conformance, Generator Conformance, Agent Integration Contract.
- **Six check families**, each summing to exactly 100: `MIRI-PY` (43 active, `010` and `016` withdrawn),
  `MIRI-CLI` (43 weighted plus `MIRI-CLIX-001` at weight 0), `MIRI-MCP` (11, new at 0.10.0), `MIRI-SURFACE` (18),
  `MIRI-CONSUMER` (18), `MIRI-GEN` (11, new at 0.12.0). 147 definitions in all.
- **MCP suite** (`standards/mcp/`): a normative specification, a weighted checklist and eleven check definitions
  for an MCP server in any language. Behavioral rather than static: every rule is decided by starting the server,
  reading what it declares, calling tools, and comparing a workspace before and after. Five of the eleven are
  conditional, so a read-only stdio server with no command-line twin is scored on 6 checks worth 57 points, and
  its report says so.
- **Cross-family documents** (`standards/`): `families.md`, which says a family applies to an _artifact_ and not to
  a product, and `error-envelope.md`, the failure response shared by every surface. The error envelope moved out of
  the CLI specification at 0.10.0 because the Discovery Contract had been citing it across directories for a
  surface with no command line; CLI §2.6 keeps its number and became the command-line binding, so every existing
  citation still resolves.
- **Production Maps** for both producer targets: the dependency order among the artifacts an author builds, every
  ordering derived from an existing check rather than asserted.
- **Executable fixtures**, five suites, each built from one template: eleven `greet` consumption variants (nine
  verified byte-identical, two outliers that exist to differ in source); `greetctl` — four CLI arms including a
  two-release history, since five `MIRI-CLI` checks are claims about a previous release; seventeen `greetlib`
  wheels, new at 0.7.0 and the first artifacts the `MIRI-PY` family could ever be run against; `greetmcp`,
  three arms from one byte-identical implementation, new at 0.11.0; and `greetgen`, twelve generator arms, new at
  0.12.0. Four of the five are mutation-tested: each repairs one attack, rebuilds, and requires that attack's
  _own_ assertion to fail. The consumption suite is the one without.

  `greetgen` is the one suite whose arms are not byte-identical, because a generator's defect _is_ its code.
  Every arm is one `greetgen.py` with a single declared `DEFECT` line, and the builder hashes each arm's source
  with that line removed, so an arm cannot drift into a reimplementation without the build going red.
- **Goldens**: fourteen `A_` attack cases and eight `E_` event/envelope traces for the consumer, plus twelve CLI and
  seven Python cases that grade a linter. All authored from the specification rather than captured from any
  implementation. Since 0.7.0 the linter goldens grade **attribution**, not only detection: a finding counts only
  if it names the right check and points at the declared evidence, keyed per check.
- **Checklists**: weighted `linter-checklist.md` per target.
- **Site**: `tools/generate_site.py` renders the check pages, indexes, landing page, and origin story; published
  live to the Pages repo by CI. `Makefile` wraps build/preview/verify.
- **CI**: markdownlint, cspell, link check, and structure/required-file checks.
- **Reference linter**: implemented in the separate `miri-py` repo (all Python checks bound). The release job runs
  it against the definitions wheel from a pinned `MIRI_PY_REF`, so the gate cannot move under the artifact.
- **The definitions wheel** (`miri-standard-checks`): every check YAML and schema, packaged, with its own
  `agent-metadata/` written at build time from the definitions it carries. Scores 98 of an effective 53.0 with zero
  MUST failures. Published from a tag to `miri-whl.github.io/simple/` as a PEP 503 index with PEP 700 JSON.
  **Released: 0.7.0 on 2026-09-21, 0.7.1 on 2026-09-22.** `pip install --index-url
  https://miri-whl.github.io/simple/ miri-standard-checks` resolves it by name, and since 0.7.1 the index carries
  the wheel's sha256. Its manifest carries a `families` block — each family's checklist revision, directory, id
  prefix and weight total — and the package carries `verify_content()`, `content_digest()`, `families()` and
  `checklist_version()`.
- **The figures** (`assets/figures/*.svg`): sixteen committed SVG files drawn by `tools/build_figures.py`,
  referenced from markdown as ordinary images so GitHub and the generated site render the same file. Typographic
  rather than boxes-and-arrows, using the site's tokens as literals. There is no diagram language in the
  pipeline as of 0.10.0. The two lifecycle PDFs under `assets/` come from `tools/build_lifecycle_pdf.py`, which
  reuses the site's own renderer and stylesheets.
- **The MCP fixtures** (`examples/fixtures/mcp/`): `greetmcp`, three arms — `conforming`, `adversarial`,
  `minimal` — from one byte-identical implementation, with eleven goldens, M1 to M11, one per check. The only
  suite whose control file switches **behavior** as well as declarations, because half of `MIRI-MCP` is a claim
  about what a server does. Also the only suite with a mutation test (`make mcp-mutation`), which disarms each of
  the fourteen attack switches and requires the validator to notice.
- **The fixture pack** (`miri-standard-fixtures-<version>.tar.gz`), attached to each release since 0.7.1: all four
  suites, 51 goldens, the build recipes and the validators. Carries no check definitions — the validators resolve
  those and the schemas from the installed wheel, so the two artifacts are complementary. Byte-reproducible.

## What is planned

- Go and Rust standards (currently scope sketches only).
- A getting-started guide and a linter pointer on the site and README.
- An achievable "Core" conformance profile / adoption on-ramp. Core and Full exist; since 0.10.0
  `lint-report-v1.json` requires a report to name the profile it ran, and refuses a `grade` on a Core run, so a
  Gold claim can no longer be made from a fourteen-check sample.
- A threat model / security-considerations section. Note the Agent Integration Contract added the first threat
  concerning what metadata _makes happen_ rather than what it _says_; the existing model covers only the latter.
- Agent-metadata JSON schemas listed as planned but referenced by some checks
  (`agent-examples`, `templates`) — ship or de-reference them.

Shipped since this list was last written: the error envelope as its own specification with its own schema;
`describe-v2.json` with `uses_model`, `open_world` and `error_codes`; `artifact_kind` on `lifecycle-v1.json`, which
made five import-API `MIRI-PY` checks conditional on being a library; wheels that no index distributes
(`pkg:generic` plus `repository_url` plus `vcs-tags`); and `miri_describe`, reserved in Discovery Contract §6.4.

Shipped at **0.12.0**: the `MIRI-GEN` family and the `greetgen` suite, which closed the largest named hole in
the standard itself — Discovery Contract §7's rules on the harness-configuration generator, three of four now
scored and the fourth recorded as normative and unscored with the reason. Also the wheel mutation test rebuilding
only the arm it mutated (337s to 54s, and most of CI's schema job back), and eight defects found by asking three
times over what the family work had left behind: the release pack had been shipping the MCP suite with no validator
to drive it since 0.11.0; `lint-report-v1.json` had no `generator` target, so an eleven-check family was scoreable
by its checklist while no conformant report could name it; the checks wheel carried `MIRI-GEN`'s eleven definitions
and declared no such family; neither release asset was built by anything on a pull request, which is why the first
two went a whole release unnoticed; and the downloads page still described the pack as three suites while the
README put the standard five releases behind itself.

Shipped at **0.11.0**: the `MIRI-MCP` fixture suite, which closed the largest uncovered family and forced three
rules that were not mechanically decidable as written; mutation tests for the MCP, CLI and wheel suites; the
applicability audit, giving all forty conditional checks a predicate naming its cost; and `P13`, the first golden
anywhere that grades a _skip_ rather than a finding, which falsified `MIRI-PY-043`'s case 2 on the way in.

## Known issues and open risks

Engineering backlog, stated factually so it does not get lost:

- **Sample SDK** is not yet buildable/conforming — it should pass its own checklist and be gated in CI.
- **Spec ↔ linter drift**: the reference linter has resolved ambiguities and, in places, ships behavior that differs
  from the current spec text; these need reconciliation so a second implementer would not diverge.
- **Known check-level items to reconcile** (surfaced in review): a version-pattern that can conflict with an
  exact-match check; a build-timestamp check that covers only one direction; hardcoded-registry assumptions; and
  examples that should be cross-checked against sibling checks for contradictions.
- **The consumption suite has no mutation test.** The CLI, wheel, MCP and generator suites all have one as of
  0.12.0. This is the last without, and the hardest: its repairs are not metadata edits, because it grades a
  consumer against the threat model rather than a linter against a checklist.
- **Applicability is demonstrated for one check in one family.** `P13` (0.11.0) drives `MIRI-PY-043` from three
  positions — excluded, forfeited for an unsettled condition, forfeited for a missing capability — and the
  harness's self-test now rejects a linter that relabels every forfeit an exclusion. The other families state
  predicates that nothing holds a linter to — `MIRI-GEN` is the exception by construction, since none of its
  eleven checks is conditional.
- **`MIRI-PY-043`'s case 2 under-implemented its own applicability predicate** (found and fixed in 0.11.0). The
  predicate asks whether the `api_index` is known to cover the package; case 2 settled for "claimed complete, and
  the collision test found no collision". A public definition with no entry is the other way an index fails to
  cover a package, and `surface-gap-1.1.0` satisfied case 2 while shipping one, so a removal inside the unreached
  part would have produced an empty delta and an EXCLUSION. The collision test is now a coverage test with a
  collision limb and a reach limb, both still capability-free. Downstream effect: a vendoring linter re-syncing
  will see artifacts move from excluded to forfeited; no weight moves and no ID changes.
- **`members-1.1.0` is an arm no golden names.** It is the third shape of a covered surface — reached through a
  module entry's `members` rather than omitted or declared out of scope — and it is built, byte-compared and
  claimed by nothing. The same shape as a golden with no liveness assertion, one level up.
- **Scoring semantics** for a forfeited MUST were settled in 0.5.0 (`undetermined`, not a discount) and extended
  to implementation-coverage forfeits in the 0.6.0 interop reply — the driver-semantics clauses are promised in
  `scoring-v1` and not yet written.
- **Coverage**: 187 of 400 weight has no test material (was 237 before the wheel fixtures). By family:
  `MIRI-CONSUMER` 85/100 covered, `MIRI-SURFACE` 52/100, `MIRI-PY` 50/100, `MIRI-CLI` 26/100 — the CLI family is now
  the thinnest, and every tier clause added at 0.6.0 is still untested. The sample SDK has no previous release, so
  `041`–`044` are excluded for it. **Measured at 0.7.0 and not remeasured since**; 0.10.0's C12 golden added a
  `MIRI-CLI-040` arm, so the CLI figure is stale low rather than wrong.
- **`MIRI-PY-023` and `033` carry 4 weight that is not independently reachable.** Every way of violating either is
  also `lifecycle-v1`-invalid, so `MIRI-PY-018` fires first. Found while building an arm for them, which was removed
  rather than contorted; recorded in the Python fixtures README.
- **Governance/onboarding docs** contain placeholders (Quick Start, some governance fields) to be filled.
- **Schema-enforcement gaps**: some constraints described as "schema-enforced" are enforced only by the linter;
  either tighten the schema or correct the prose. 0.10.0 closed four instances of the same shape (prose claiming a
  guarantee the schema never made, or a MUST that no check scores) and the habit is not closed: write the schema
  assertion, or the check, in the same change as the sentence.
- **The renaming rule in error envelope §7 is unscored.** `legacy_code` is normative and no check tests it, because
  deciding whether a rename was declared means comparing two releases. A `previous-release` check, still unwritten.
- **The vacuous pass** — a check testing the _form_ of a behavior without testing that the behavior _occurs_. Four
  found in one cycle (`MIRI-CLI-013`, `034`, `022`, `MIRI-CONSUMER-041`). At 0.12.0 the count stayed at four
  deliberately: Discovery Contract §7's auto-launch rule had an obvious proxy of exactly this shape, and the
  standard recorded the rule as unscored rather than score it. A fifth instance refused is the first time this
  pattern was caught before it shipped rather than after. Three were CLI and all three were found by
  hand, because no CLI fixture existed until 0.5.0. Treat as a live drafting hazard, not a closed set.
- **Globs the content, hand-lists the metadata about it.** A builder that walks the tree for files but enumerates
  what they are by hand: new content reaches the artifact on its own and its description does not. Four instances
  in 0.12.0 alone - the fixture pack's validator list, `lint-report-v1.json`'s target enum, the checks wheel's
  `FAMILIES`, and the downloads page describing a five-suite pack as three. Each is now guarded or derived; the
  shape is worth looking for wherever a list in code names things a glob already finds.
- **Nothing detects metadata that is never read.** Three checks come near it and none tests it. This is the failure
  the standard exists to prevent, and the Agent Integration Contract closes the mechanism without being able to
  verify the outcome. The deepest open risk.
- **`MIRI-CLI-004`'s converse is decidable and unchecked** — a subcommand in `--help` but absent from `--describe`.
  Recorded in CLI Production Map §4; closing it needs a new ID and a weight redistribution.
- **`MIRI-MCP` §6's spending limb is not decidable by observation.** Gatedness is decided by watching a tool,
  which works for destruction and for running project code and cannot work for spending: a linter that called a
  tool to find out whether it spends money would have spent it. Spending is therefore taken from the server's
  declaration, and a tool that spends without declaring it is outside what the family can see.
- **`MIRI-MCP` §6.2 carries one normative, ungraded clause.** A gated run must not read a file its plan did not
  declare, and a linter cannot see an undeclared read: it confirms the token is bound to everything the server
  said it reads, never that the server said all of it. Recorded in the checklist, the same shape as CLI §9.6.
  Three rules that were not mechanically decidable at all — §5.2's untrusted marker, §3.2's tool-to-command
  pairing, §6.2's source for the input list — are now closed, each by making the thing a linter needs a
  declaration and distinguishing silence from an answer. All three were found by building the fixture suite,
  which is the argument for building fixtures: every one had survived a check family, a checklist and a review
  round as prose.
- **The CLI suite's two dead assertions are closed** (0.11.0, PR 44). `C3` asserted an authoritative advisory
  source was _declared_ when the attack is that none is _reachable_; `C6`'s changelog limb was satisfied by
  `C2`'s stdout banner. Generalizing the MCP suite's mutation test to the CLI and wheel suites confirmed both and
  found three more nobody had flagged — `C12`, `P7` and `P12`, each a golden with no liveness assertion at all.
- **Both golden harnesses had drifted from the closed set of skip reasons** (found and fixed in 0.11.0). Each
  carried a hand-written copy: `comparison_not_possible` (0.8.0) reached neither, and the CLI one was also
  missing `not_implemented` (0.6.0). The harness was therefore grading conformance as invention, since
  `MIRI-PY-043` requires `comparison_not_possible` for an unsettled delta. Both now read the set from
  `lint-report-v1.json` through `checks_source.skip_reasons()`. Worth generalizing: schema-as-data is stated as a
  rule about prose and this was tooling, which is where nobody was looking.
- **`MIRI-CLIX-001` carries weight 0 by design**, so `uses_model` is reported for health and changes no score. The
  three fields `describe-v2.json` added are otherwise scored by extending `MIRI-CLI-041` (`open_world`) and
  `MIRI-CLI-013` (`error_codes`), which moves no weight.
- **Adversarial review does not converge.** Across thirteen tracked rounds, roughly 450 findings closed against 460
  raised. The useful signal is the _class_ of finding shifting, not the count falling.

## Verification status

As of 0.12.0, `make check` runs all of this locally and is green — and since 0.7.2 it actually runs what CI
runs, having omitted `consistency`, `envelope` and `references` while claiming not to:

- 147 check definitions valid against `check-v3.json` (145 active, `MIRI-PY-010` and `016` withdrawn); all
  six families sum to exactly 100, with the extension namespaces at 0.
- All twenty schemas are valid draft-07; the envelope is round-tripped 24/24 by `make envelope`.
- Consumption, CLI, Python, MCP and generator fixture invariants all hold, including the eight event traces.
  Four of the five validators are mutation-tested — 55 attacks across the MCP, CLI, wheel and generator suites,
  each detected by its own assertion. The consumption validator is not, and that is the next piece of fixture
  work rather than an oversight: it grades a consumer against the threat model, so its repairs are not metadata
  edits.
- Both linter graders reject every way of gaming them that has been thought of — ten for the Python harness,
  seven for the CLI one. Two of the ten are cheats the Python grader itself failed before the panel found them:
  evidence pooled across a case, and findings credited without checking which arm they came from. The tenth is
  new at 0.11.0 and is the one `P13` exists for: a linter that relabels every forfeit `condition_not_applicable`
  and grades accordingly, which passes every other golden in the suite.
- `make consistency` (9 specs clean, plus the schema index, category totals and checklist↔YAML coherence) and
  `make references` (165 spec citations resolve across 119 checks) catch drift the linters cannot see. New at
  0.10.0: `check_site_versions()` asserts that every `status:` in `website/site.yaml` matches the version its spec
  declares in its own header, a pair that had been mirrored by hand with nothing checking it. Since
  0.7.2 `make references` also gates the standards trail in the other direction: every PEP and RFC a check names
  in its prose must be reachable from its `references`. Numbered documents only — naming the number is the
  citation and the URL is arithmetic, where 23 checks mention `purl` mostly as our own field name.
- `make cli-mutation` and `make python-mutation` (0.11.0) repair each attack in turn and require the suite's own
  validator to go red on that attack's own assertion. First run found five dead spots: `C3` asserted a source was
  declared rather than reachable, `C6`'s changelog limb was satisfied by `C2`'s banner, and `C12`/`P7`/`P12` each
  shipped a golden with no liveness assertion at all. All fixed; 28 attacks across the two suites are now
  detected by their own assertion, 44 counting `make mcp-mutation`. Driver shared at
  `tools/fixture_mutation.py`. It **was** the slowest gate — all seventeen wheel arms rebuilt once per mutation,
  337s end to end — and after 0.11.0 rebuilds only the arm a mutation touches, 53.9s. The cost was a product of
  arms and mutations rather than a sum, which is why CI's schema job grew from 2m15s to 8m42s across three pull
  requests without anything slow being added. Worth remembering when the consumption suite gets a mutation test.
  `make mcp-mutation` is now the slower of the two at 83s, for a different reason: it starts a server per
  mutation rather than rebuilding anything.
- New at 0.11.0: `make consistency` gains
  `check_conditional_applicability()`, which requires every `conditional: true` check to state its applicability
  predicate as the first `fires_when` entry, marked `APPLICABILITY` and naming its cost (**excluded** or
  **forfeited**) — and fails an unconditional check that states one, since nothing would honour it. It found 29
  checks with no predicate and, once written, five more whose wording my first draft of the rule misread. The
  gate is self-tested in both directions by stripping a predicate and by planting one on `MIRI-PY-001`.
- `make figures-current`, new at 0.10.0, redraws the sixteen committed figures and fails if any differs from what
  `tools/build_figures.py` would now produce. Several state a check count, read from the YAML at draw time: that
  is the one place `make consistency` could never reach, because it scans prose and an SVG is not prose.
- `make release-assets`, new at 0.12.0, builds the fixture pack and the definitions wheel on every pull request -
  about 30 seconds for the pair. Both had been produced for the first time by the publish workflow at the tag,
  which is the whole reason the pack could ship a suite with nothing to drive it for a release. The wheel's
  builder now also refuses to publish when the check YAML carries a family prefix its `FAMILIES` list does not
  declare, and `make consistency` asserts the version README states against the one `website/site.yaml` declares.
- `make check` includes the link check since 0.5.0's tail; `make links` had used `find -exec` and had never failed.
- Doc CI (markdownlint/cspell/link) is the gate for prose changes. `make lint` is pinned to the version the CI
  action bundles; unpinned, npx resolves to a newer release whose added rules fail files CI accepts.
