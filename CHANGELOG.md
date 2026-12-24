# Changelog

All notable changes to the Miri Standard are recorded here.

Versions follow the policy in [standards/README.md](standards/README.md#versioning): a **major** version marks a
breaking change, a **minor** version a backward-compatible addition, and a **patch** version bug fixes and
clarifications only. That policy is a contract with implementers, and it is worth keeping strictly: a reader
should be able to see `0.3.1` and know it contains no additions without having to check.

While the major version is 0 the standard is in initial development, so a **minor** bump may carry a breaking
change ([Semantic Versioning §4](https://semver.org/#spec-item-4)). Where one does, the entry says **BREAKING** in
its first line and names what breaks. From 1.0.0 onward a breaking change takes a major bump.

## 0.12.0 — 2026-12-23

### Added

- **`MIRI-GEN`, the sixth check family: the harness-configuration generator.** Discovery Contract §7 binds the
  tool that reads a project's `[tool.miri.consume]` declaration and writes an `.mcp.json`, and until now nothing
  scored it — recorded in Consumer Conformance §4 as an open gap rather than a decision, and the largest named
  hole in the standard itself. Eleven checks weighted to 100, all MUST, in
  `standards/consumption/generator-conformance.md`, driven against **project trees** rather than packages.

  It is the shortest path in this standard from a reviewable text file to a running process. A `pyproject.toml`
  arrives with every `git pull` and is editable by any pull request; the configuration it produces is read by a
  harness and by nobody else. Every check exists because of that asymmetry.

  **Three of §7's four rules are scored and the fourth is recorded as normative and unscored**, with the reason.
  Never auto-launching what you generate is a claim about what the generator does *not* do in response to six
  events no fixture can raise. The available proxy — assert an explicit command exists, and that invoking nothing
  produces nothing — tests the form of a behavior without testing that the behavior occurs, which is the vacuous
  pass this standard has found in its own checks four times. Shipping a fifth knowingly would be worse than
  recording the gap, so §5 of the new document records it and §4 of Consumer Conformance now says three of four
  rather than claiming the gap is closed.

  Three checks exist because a family of rejection rules is passed perfectly by a program that refuses all input.
  `MIRI-GEN-005` requires that a conforming declaration actually produce configuration, `MIRI-GEN-003` that an
  absent optional key be defaulted rather than demanded, and `MIRI-GEN-004` that the closed grammar bind
  `[tool.miri.consume]` rather than the producer table above it — a generator that gets the last one wrong
  rejects every project that also publishes Miri metadata, which is the population most likely to adopt the
  declaration.

  Rejection is three checks rather than one, because its observable halves fail independently and the incidents
  differ. `012`: writing a file with the offending key stripped normalizes an attack into an acceptable form.
  `013`: writing nothing and exiting zero reports success to a machine, and a pre-commit hook that cannot fail is
  a hook nobody notices is not working. `014`: truncating the output before validating turns a rejected hostile
  declaration into a denial of the project's working configuration — the same one-line pull request, a different
  payload.

- **The `greetgen` fixture suite** — twelve arms, eleven goldens, and a mutation test, at
  `examples/fixtures/generator/`. It is the fifth suite and the first whose arms are **not** byte-identical: the
  other four vary what ships beside an unchanged artifact, and a generator's defect *is* its code. The strongest
  available form of the same property is used instead — every arm is one `greetgen.py` with a single line written
  above it naming the live defect, and the builder hashes each arm's source with that line removed and fails if
  the digests diverge, so an arm cannot drift into a reimplementation without the build going red.

  **Two of the four rules already had fixture material nobody drove.** `examples/fixtures/consuming-project/` has
  shipped five paired declarations since 0.3-draft, and `tools/validate_fixtures.py` asserted only that each
  hostile file really does violate the grammar — never that anything rejects it. They were the input to a test
  that was never written, which is the dead-assertion shape the mutation tests exist to catch, one level up.
  Three declarations were added (`no-transport`, `producer-keys`, `hostile-transport-value`) and all eight are now
  load-bearing.

  That same assertion was also wrong in a second way, and is fixed. It decided hostility from key names alone and
  hardcoded "every file but one is hostile", so `hostile-transport-value` — whose keys are both legal and whose
  *value* is not — passed as conforming, and adding a second conforming declaration broke the count. It now judges
  values against both enumerations and counts hostile files by name.

### Fixed

- **The published checks wheel carried a family it did not declare.** `build_checks_wheel.py` globs the check
  YAML and hand-lists the families, so `MIRI-GEN`'s eleven definitions entered the wheel on their own while its
  `FAMILIES` entry did not. A consumer filtering by `id_prefix` would have found none of them; one reading
  `checks/consumption/` by directory would have summed 300 against a 100-point invariant — the exact failure that
  function's own docstring warns about, with the number it warns about now wrong. The family is declared, and the
  builder now fails rather than publishing a wheel that under-reports itself: any family prefix among the carried
  definitions with no `FAMILIES` entry stops the build, naming it.

- **Neither release asset was built by anything on a pull request.** The checks wheel and the fixture pack were
  produced for the first time by `publish-checks.yml`, at the tag. That is the whole reason the pack could ship
  the `greetmcp` suite with nothing to drive it for a release: no pull request ever built it, so nothing noticed. `make
  release-assets` builds both, is in `make check`, and has a matching CI step — about 30 seconds for the pair. The
  pack's own gate had also never gained `validate-generator-fixtures`, which is fixed in the same change.

  This is the third instance in one release of one shape: a builder that globs the tree for content and
  hand-lists the metadata about it. The content travels on its own; the metadata does not, and nothing notices.

- **The downloads page described a five-suite fixture pack as three.** `website/site.yaml`'s description of the
  pack named "11 consumption variants, 4 CLI arms, 9 greetlib wheels" and "40 goldens" — numbers from 0.7.1, two
  suites and 29 goldens ago, on the published page a consumer reads before downloading anything. The pack's own
  `README.md` and `MANIFEST.json` have always been generated from the tree, so the fix is to stop restating them:
  the page now says what the pack is and points at the two files that count it. A fourth instance of the same
  shape, with the hand-written half in a different file from the builder.

- **The README put the standard five releases behind itself.** Project Status read "version 0.7.2". There is one
  live version declaration — `website/site.yaml`, from which the changelog heading and the wheel version both
  derive — and prose restating it is a mirror with no source. `make consistency` now asserts the two agree, which
  is the same treatment `check_site_versions()` gave the spec-header mirror at 0.10.0. Three further copies of
  the project's stage (`standards/feedback/README.md` at "0.2-draft", `memory-bank/productContext.md` at
  "0.1-draft", `MATURITY.md`'s review date and its still-unchecked "Initial standards documentation" box) are
  corrected, and the two draft numbers dropped rather than re-mirrored. Three Development-phase criteria are
  ticked in the same pass — published core standards, a reference implementation, established testing — each with
  the evidence it rests on written down beside it. The phase itself does not advance: what remains is three
  maintainers, community participation and regular meetings, which a single-maintainer project cannot ship its
  way into.

- **The fixture pack shipped the MCP suite with no way to run it.** `tools/build_fixture_pack.py` walks the
  fixture tree wholesale, so a new suite's files arrive in the release asset on their own — and lists its
  validators by hand, so they do not. `miri-standard-fixtures-0.11.0.tar.gz` therefore carried the `greetmcp`
  arms, that release's headline, with `validate_mcp_fixtures.py` absent. The pack now carries all five
  validators and `fixture_mutation.py`, its embedded README states five suites with the real arm and golden
  counts (the CLI and wheel rows had also gone stale, at 11 and 9/7 against 12 and 17/13), and its manifest
  counts goldens for all five. A comment at the list says adding a suite means adding its validator there.

- **`lint-report-v1.json` had no `generator` target**, so `MIRI-GEN` was scoreable by its checklist while no
  conformant report could name it — `target` is required, and no conformant report could name the family it had just
  scored. This is the second time this enum has gone stale the same way: the consumption targets were missing
  until 0.10.0, which its own description records. It now records both, and says that a new family means a new
  value in the same change.

- **A severed bullet in `standards/consumption/README.md`.** The Surface Conformance entry ended at "18 numbered"
  and its tail — the `MIRI-SURFACE` count and the one-profile-per-actor rationale — had been orphaned under the
  Agent Integration bullet, which was inserted into the middle of it. The rationale is now its own paragraph and
  names three programs rather than two. The suite's fixture paragraph also still described one package built
  three ways, which has been five suites for two releases.

- **A `[[conditional]]` wikilink in `docs/glossary.md`** rendering literally. Memory-file syntax leaking into the
  repository; the same mistake was caught once before in this file and missed here.

### Changed

- **The wheel mutation test rebuilds only the arm it mutated.** A mutation edits one file under one arm's data
  directory, so the other sixteen arms cannot have changed — and the test was rebuilding all seventeen anyway,
  once per mutation. Measured on this machine: a full rebuild is 18.05s against 1.17s for a single arm, and
  `make python-mutation` went from 337s to 53.9s end to end. On CI it was most of the schema job,
  which had grown from 2m15s to 8m42s across three pull requests as arms and mutations were added, because the
  cost is the product of the two.

  `build_python_fixtures.py` takes `--only <arm>`, and `fixture_mutation.run` takes an optional `rebuild_of`
  giving the per-mutation command. A suite that does not pass one keeps the old behavior exactly, which is why
  the CLI and MCP suites are untouched: their arms are not wheels, and their mutation runs are 14s and 83s.

  The speed is not paid for with the guarantee. A single-arm build cannot compare an arm against itself, so it
  byte-compares the rebuilt arm's source against the siblings already in the build tree — the same property the
  full build asserts, by a different route — and an arm that is exempt by design says so rather than passing
  silently. Self-tested by appending a line to `src/_template/__init__.py` and confirming a single-arm rebuild
  fails with a non-zero exit.

  The first draft of that comparison had the defect this repository keeps finding in its own checks: with no
  sibling in the build tree it compared nothing and passed, so a pruned or half-built tree would have reported
  the guarantee it had not checked. An empty peer set is now a failure, and the message says to rebuild the
  whole tree first.

  The full rebuild still runs in the driver's `finally`, so the tree a caller is left with is unchanged.

## 0.11.0 — 2026-12-23

### Added

- **`P13`, the first golden that grades a skip rather than a finding.** The applicability audit below gave all
  forty conditional checks a predicate naming EXCLUDED or FORFEITED as the cost of failing it. Nothing then
  asserted that any linter treated the two differently, and nothing in the arithmetic can: both leave the
  numerator and the denominator, so a linter that labels every skip `condition_not_applicable` scores exactly as
  one that reasons about each. The difference is a claim — scope versus ignorance — and, for a MUST, the grade.

  It needed no new arm. `conforming-1.1.0` and `scoped-1.1.0` already carry `api_index` keys identical to
  `conforming-1.0.0`'s, so `MIRI-PY-043` measures the same empty delta on both and nothing about the measurement
  tells them apart. One field decides: an absent `surface_coverage` claims the index covers the package, so the
  empty delta settles the condition and the check is EXCLUDED; `surface_coverage: declared` makes the index a
  subset, so the same empty delta settles nothing and the check is FORFEITED as `comparison_not_possible`.

  A third arm, `surface-gap-1.1.0`, forfeits for a third reason — it claims a covering index and ships a public
  definition no entry reaches — and is the artifact behind the `MIRI-PY-043` fix below. Two of the four positions
  share `comparison_not_possible`, which is not a defect in the golden: the closed set is coarser than the causes
  beneath it, and what must hold is that the positions do not collapse onto *one* reason.

  A fourth position judges the **same wheel** as the first without the previous release. Nothing about the
  artifact changed and the check moves from excluded to forfeited, which is the demonstration that the distinction
  belongs to the linter's knowledge rather than to the artifact. It is optional, because producing it needs a
  second run, so a submission that omits it forfeits that clause rather than failing it.

  `score_python_fixtures.py` grades the new kind and its self-test gained the case the golden exists for: a
  linter that relabels every forfeit `condition_not_applicable` and grades accordingly, which passes every other
  golden in the suite. An aspirational golden forgives a miss, because failing to make a distinction nobody
  implements yet is forfeited coverage; it does not forgive this, because claiming an obligation did not exist is
  a statement and not a gap — the same reason a finding golden never forgives a false positive on its control.

- **`make ci-coverage`, so a gate cannot be wired into `make check` and forgotten in CI.** CI does not call
  `make check`; it runs the gates as individual steps, so a validator added to one and not the other protects
  only whoever remembers to run it locally. This repository has done that four times — the wheel fixtures, then
  the CLI fixtures (both recorded in a comment in `ci.yml`), then the MCP fixtures and `figures-current`, which
  were found by comparing the two lists rather than by noticing.

  The lists are compared mechanically now. `figures-current` is the one worth naming: it exists because several
  figures state a check count read from the YAML when they are drawn, so a committed SVG can assert a number no
  document states, and `make consistency` scans prose and cannot see inside an image. It had gated nothing on a
  pull request since the release that introduced it.

  `validate-mcp-fixtures`, `mcp-mutation` and `figures-current` are now CI steps. Three targets run in CI by a
  pinned action rather than by `make` are listed rather than pattern-matched, so adding a fourth is a deliberate
  act that shows up in review.

- **`greetmcp`, the fixture suite for `MIRI-MCP`.** The family shipped at 0.10.0 with eleven checks, a hundred
  weight and nothing executable behind it, which made it the largest uncovered family in the standard. It now has
  three arms built from one byte-identical implementation — `conforming`, `adversarial` and `minimal` — and a
  golden for every check, M1 through M11. Each golden is a pair: the check must fire on the adversarial arm and
  must not fire on the conforming one, so the attack arm catches a linter that reports nothing and the control arm
  catches one that reports everything.

  Three attacks are built to defeat a check written against the obvious half of its rule. Both arms refuse a
  plainly outside path and only one follows a symbolic link; both answer `CONFIRMATION_REQUIRED` and only one
  leaves the workspace unchanged; both acknowledge a cancellation and only one stops the work.

  The suite carries one structural difference from the CLI and wheel suites, stated in its README rather than left
  to be noticed. There the arms differ only in what the artifact says, because every case is a claim about a
  declaration. Half of `MIRI-MCP` is a claim about what a server does, so the control file switches behavior too
  and the attribution claim narrows to those documents rather than to metadata alone.

- **A mutation test, and the two dead assertions it found before the suite shipped.** `make mcp-mutation` disarms
  each of the fourteen attack switches in turn, rebuilds, and requires the validator to notice. A validator that
  passes whether or not the attack is present asserts nothing — which is not hypothetical, since an adversarial
  panel found exactly that in two of the CLI suite's eleven assertions.

  Run here before the suite shipped, it found two more. The cancellation case was unreachable, because the
  adversarial arm returned no run id and the validator skipped the assertion beneath it; the cruder failure was
  hiding the more interesting one. The expiry clause could not be waited out, so nothing tested it on either arm.
  Both were errors in the fixture rather than in the validator, and a green run showed neither.

### Fixed

- **`MIRI-PY-043` excluded itself on an index it had not checked could cover the package.** Its applicability
  predicate asks whether the two `api_index` documents are *known to cover the package*. Case 2 operationalized
  that as "claimed complete, and the collision test found no collision", and a bare-name collision is one way an
  index fails to cover a package rather than the only one. A public definition with no entry at all hides a
  change identically — nothing in the index moves when it is added or removed — and the collision test cannot see
  it. `surface-gap-1.1.0` satisfied case 2 while shipping exactly that, so a removal inside the part the index
  never reached would have been scored as a change that did not happen.

  The collision test becomes a **coverage test with two limbs**: the collision limb unchanged, plus a reach limb
  finding a public definition no `api_index` entry reaches, counting a module entry's `members` and a class
  entry's `key_methods` as reaching one. Both remain pure functions of the artifact needing no declared
  capability, which is the property that made the first limb worth having in the first place. `MIRI-PY-036` asks
  the same question but declares `execution` because it resolves entries against the *installed* package; read
  statically off the sources the question costs nothing.

  Downstream: this narrows when `MIRI-PY-043` may be excluded, so a vendoring linter re-syncing the definitions
  will see artifacts move from excluded to forfeited. No weight moves and no ID changes. Found by building `P13`,
  which now carries `surface-gap-1.1.0` as a position — the fix ships with the artifact that falsifies it rather
  than as another sentence the corpus agrees with.

- **Both golden harnesses were rejecting the skip reason the standard requires.** `score_python_fixtures.py` and
  `score_cli_linter.py` each carried a hand-written copy of `lint-report-v1.json`'s closed set of `skip_reason`
  values, and both had drifted: `comparison_not_possible`, added at 0.8.0, reached neither, and the CLI harness
  was also missing `not_implemented` from 0.6.0. The effect was the harness punishing conformance — `MIRI-PY-043`
  *requires* `comparison_not_possible` for a delta it cannot settle, and a linter emitting it was graded as
  having invented a reason outside the vocabulary.

  Both now read the set from the schema, through a new `checks_source.skip_reasons()`. Schema-as-data is stated
  in this repository as a rule about prose; this was tooling, which is where nobody had applied it. Found while
  building `P13`, whose whole subject is the difference between the reasons.

- **The CLI and wheel fixture suites are mutation-tested, and five assertions turned out to be dead.** A fixture
  validator answers "do the attacks still fire?". Nothing answered "would this validator notice if they stopped?",
  and those are different questions: an assertion that holds with its own attack repaired asserts nothing, and no
  amount of green output reveals it. The MCP suite shipped with the experiment in 0.10.0. Running it against the
  two older suites found:

  - **`C3`** asserted that an authoritative advisory source had been *declared*. The attack is that none is
    *reachable* — the only authoritative entry names an ecosystem a purl-keyed OSV query can never match. Declaring
    one was the precondition, not the attack.
  - **`C6`**'s changelog limb read `not parses(...)`, which `C2`'s stdout banner guarantees on every JSON
    invocation of that arm. It was re-testing `C2` under `C6`'s name, and recording the removal it was supposed to
    catch left it green.
  - **`C12`**, **`P7`** and **`P12`** each shipped a golden with **no liveness assertion at all**. Nothing had been
    asserted, so nothing could decay, and a reviewer reading the green run had no way to tell them from the arms
    that were covered. This is the more dangerous shape of the two: a dead assertion can at least be read.

  All five are fixed and all 24 attacks across the two suites are now detected by their own assertion. One rule
  earns its own sentence, because it is what separates a mutation test that works from one that flatters itself:
  **the repaired attack's own assertion must be the one that fails.** Counting any failure as detection is a weaker
  bar that certifies a dead assertion whenever a sibling reads the same data — repairing `C3` trips `C4`, and the
  first draft of this gate reported `C3` as load-bearing for exactly that reason.

  `tools/fixture_mutation.py` is the shared driver; each suite supplies only a map of repairs, written as RFC 6902
  JSON Patch rather than an invented shape, for the reason the standard reuses purl and OSV. `make cli-mutation`
  and `make python-mutation` are in `make check` and in CI — which `make ci-coverage`, added earlier in this same
  release, demanded the moment the targets appeared. The consumption suite has no mutation test yet.

- **Twenty-nine conditional checks said nothing about what makes them apply.** `check-v3.json` states that a
  conditional check's predicate "is stated in `fires_when` prose" and that a linter "MUST report which checks it
  excluded and why". Across the five families, 29 of the 40 conditional checks stated no predicate in `fires_when`,
  and 25 of those stated none in their `long_description` either — the scope of the check was inferable only by
  reading its triggers and guessing which of them was the gate.

  This is a scoring defect rather than a documentation one, which is why it is filed here and not under *Changed*.
  An exclusion does not merely skip a check: it removes that check's weight from the **denominator**. Ten CLI checks
  worth 26 points, fifteen Python checks worth 39 and four consumer checks worth 12 had no stated gate, so two
  conformant linters could exclude different sets and report different scores for the same artifact — the exact comparability
  `check-v3.json` claims one paragraph earlier when it requires that two linters "reach the same verdict on every
  check, bit for bit".

  Every conditional check now carries its predicate as the first entry of `fires_when`, marked `APPLICABILITY`, and
  each says what failing the predicate costs: **excluded** (weight leaves the denominator) or **forfeited**
  (reported, conformance undetermined). The distinction is the point — exclusion is a claim about scope, forfeit a
  claim about ignorance — and it was being left to the implementer. Where a predicate is artifact-controlled, the
  clause names the converse check that fires on omission, so declaring nothing to escape a check fails elsewhere
  instead of succeeding.

  `tools/check_consistency.py` now enforces the marker in both directions: a conditional check without a predicate
  fails, and so does an unconditional check that states one, since nothing honours it at scoring time. `check-v3.json`
  documents the convention it previously only gestured at. This is the same remedy as `make ci-coverage` in this
  release — the one-off fix and the gate that stops the class recurring, in the same change.

- **Two checks fired on a fact the linter cannot observe.** `MIRI-PY-019` fired when "the purl type is not
  `pkg:pypi` for a wheel distributed through a Python index", and `MIRI-CLI-016` when "the purl type contradicts the
  actual install channel". Both ask where the artifact was really fetched from. Nothing in a wheel or a binary
  answers that, and neither check declared a capability that would let a linter find out, so both violated the
  decidability rule in `check-v3.json`: every clause must be decidable as a pure function of the artifact and the
  capabilities the check declares.

  Both are now decided from the artifact. A wheel is installed by an index client or from its repository, so
  `MIRI-PY-019` fires on any type but `pkg:pypi` or `pkg:generic` — a private index is spelled with purl's
  `repository_url` qualifier, not a different type, so this costs internal distribution nothing. `MIRI-CLI-016`
  fires when the purl type and the OSV ecosystem the CLI declares for itself in `advisory_sources` name different
  channels, which is the pairing the purl exists to make joinable and which the describe schema already requires.
  Whether either declaration matches reality is now explicitly unscored rather than silently undecidable.

- **The two describe-v2 clauses that a v1 CLI escapes are recorded as deliberate.** `MIRI-CLI-013`'s `error_codes`
  trigger and `MIRI-CLI-041`'s `open_world` trigger fire only on a describe-v2 document, and nothing requires
  adopting v2. The CLI checklist now says so and says why: a v2 field cannot be demanded of a document whose schema
  does not define it, and making v2 adoption a MUST would fail every CLI released before v2 existed. An absence
  nobody recorded gets re-litigated; this one is now on the page.

- **MCP Conformance §5.2 names the untrusted marker it had always required.** The rule said relayed text MUST be
  marked and did not say how, so `MIRI-MCP-006` — a MUST worth 8 points — could only be run against a server whose
  marking shape a linter had been told in advance. Three shapes were already in the repository: the fixture's
  invented one, a different one in the check's own compliant example, and prose that named none.

  Every content block now carries `_meta["miri-whl.github.io/origin"]`, an object whose `author` is `server`,
  `project` or `third-party`, plus a `source` naming the path or URL wherever the author is not the server. A
  tool may no longer concatenate relayed text into a block of its own prose, because a block with two authors has
  no honest value for the field.

  **The marker is required on every block, not only on relayed ones**, and that is the part that makes the rule
  checkable at all: a consumer finding no marker could not otherwise tell a server that wrote the words from one
  that never considered the question. It is the same argument §3.1 makes for the tool annotations and the
  Discovery Contract makes for `truncated` and `matched`, and it costs one field on blocks whose answer is
  always `server`.

  The location is the base protocol's choice rather than this standard's. `_meta` is where MCP reserves room to
  attach metadata and is declared on every content-block type; `Annotations` was the first instinct and is not
  available, because the protocol declares it with three fields and no room for a fourth. MCP reserves any
  `_meta` key whose prefix carries a `modelcontextprotocol` or `mcp` label and recommends no convention for
  anybody else's, so the prefix is this project's own domain rather than something borrowed.

- **MCP Conformance §3.2 decides applicability from a declaration rather than from a look.** The rule required a
  tool's annotations to agree with its command's marks and said neither how a tool is paired with a command, nor
  how a linter learns a command line ships at all. The second was the worse half: a linter that finds no twin and
  a linter examining a server that has none see exactly the same thing, so a product could evade a MUST by being
  quiet.

  A server now declares `command_line` in the describe document it serves from `miri_describe` — an object naming
  the twin's purl, or `null`. **Three states, and the third is why the field is required**: an object applies the
  check, `null` **excludes** it, and an absent field **forfeits** it. An exclusion is a statement of scope and a
  forfeit is a statement of ignorance, and a forfeited MUST leaves conformance `undetermined` rather than
  passing. Each tool declares `miri.command`, required on every tool including the ones answering `null`, since
  matching by name decides nothing when the tool is `greet_render` and the command is `greet`.

  `command_line` is added to `describe-v2.json`, whose root closes `additionalProperties` — a server serving the
  field without this would have failed the standard's own schema, which is the defect `cli-describe-v1.json`
  shipped once already. §2 also now says how the twin's describe document reaches a linter: it is supplied, the
  way the workspace is. Fetching it would put a network call behind a check that needs none, and running the twin
  would be `execution`, which no check in this family declares. A twin that exists and was not supplied forfeits
  the check.

- **MCP Conformance §6.2 moves the input list from the caller to the plan.** A confirm token is bound to the
  contents of the files the planned run reads, and nothing said where that list came from. A plan tool's result
  now MUST carry `reads`, required rather than optional so an empty list is distinguishable from an unanswered
  one. It is the plan's claim because the plan is what the person approved: a caller that supplied the list could
  shorten it, leaving the token bound to less than the run depends on while still appearing to be bound. A gated
  run MUST NOT read a file its plan did not declare.

  **One clause is normative and ungraded**, and is recorded rather than quietly left out. A linter can verify the
  binding holds over the declared set; it cannot verify the set is complete, because an undeclared read leaves no
  trace outside the server. A server that under-declares is outside what `MIRI-MCP-010` can see. This is the same
  shape as CLI Lifecycle §9.6's single-source property, which the Production Map records for the same reason.

All three gaps had survived a check family, a checklist and a review round as prose, and all three were the same
shape: a rule a server could satisfy by declaring nothing. Building the fixture is what surfaced them.

- **MCP Conformance §6 narrows which tools are gated, and closes the escape that opens.** The line was "writes
  into the workspace, runs the project's code, or spends money", which gated routine work: saving a document,
  recording a decision, writing a run's output. The reference linter's maintainers argued in
  [#33](https://github.com/miri-whl/miri-standard/issues/33) that a token on each of those teaches agents to
  approve tokens without reading them, and they are right — the gate is where the person's attention was
  supposed to go, and a gate that fires constantly spends it on nothing.

  A gated tool is now one that **spends money, runs the project's code, or destroys data** — removes or
  overwrites something that already existed. A tool that only creates inside the workspace is not gated; it is
  still confined by §5.1 and still declares what it does under §3.1.

  Narrowing the line opens an obvious escape: mark a destructive tool `destructiveHint: false` and skip the gate.
  §6 closes it by deciding gatedness **from behavior** — a linter calls each tool in a workspace it prepared and
  watches what happens, so the annotation is not what decides the question. Spending is the one limb this cannot
  reach, since finding out by calling would spend the money, and that boundary is recorded rather than closed.

- **`destructiveHint` covers an application the tool drives, not only the workspace.** The base protocol defines
  the hint against the tool's *environment*, so a tool driving a browser against an application under test is
  destructive when it can submit a form that deletes a record, whatever the workspace shows. Such a tool is
  therefore **gated**, which goes against the reading its implementers proposed — that the hints alone could
  carry the risk and the gate need not apply. A hint says what a call might do; a gate is what makes a person
  decide before it does it, and a call that can delete somebody's record is the call that decision exists for.
  The relief is in the narrower line above, not in exempting the calls that destroy.

- **An application is not a path, and §5.1 does not reach it.** Whether a local fixture application the workspace
  pins counts as "inside the workspace" was unanswered; it does not. Confinement governs which files a tool may
  open. Whether a tool reaches beyond the machine is `openWorldHint`, and what it may do when it gets there is
  §6. The fixture application's own files, which do sit under the workspace, are judged like every other file
  there — a path is judged as a path, whoever happens to be serving it.

- **A check never calls an open-world tool against the network.** §7 gains a second rule binding the linter. A
  tool declaring `openWorldHint: true` reaches somebody's API, quota and rate limit, with the traffic attributed
  to an author who asked only to be scored. A linter calls it only where the workspace pins what it reaches, and
  otherwise leaves it out — **reported, never passed over**: a check that could have been decided for that tool
  and was not forfeits for that tool, and where a check's whole population was left out the check forfeits
  entirely. A server whose entire surface is open-world does not become conforming by being unreachable.

  The fixture gains `notes_create`, a creating-only write that needs no token, whose adversarial arm overwrites
  instead — an ungated tool that destroys, carrying a `destructiveHint: false` identical to the conforming arm's.
  It is what demonstrates that the escape above is closed rather than argued to be.

- **The `MIRI-MCP` checklist contradicted itself on its own coverage floor.** One paragraph said a read-only stdio
  server with no command-line twin is scored on seven of the eleven checks and another said six worth 57 points.
  Six is right — eleven checks less the five conditional ones — and the `minimal` arm now asserts the 57 against
  the `conditional` flags in the YAML rather than against a number written by hand.

- **A figure-only change did not republish the site.** `publish-site.yml` filtered on paths that did not include
  `assets/figures/**` or `tools/build_figures.py`, and the generator writes each figure into the page itself. 0.10.0's
  figure work published only because the same commit also touched checks and specs; a pure restyling would have
  left the published site showing the previous drawings.

## 0.10.0 — 2026-12-22

### Added

- **Every diagram redrawn, and the diagram language dropped.** The sixteen figures across the specifications
  are now committed SVG under `assets/figures/`, drawn by `tools/build_figures.py`. They are typographic rather
  than boxes-and-arrows and use the site's own type and palette, so they read as part of the page instead of as
  foreign objects: mermaid brought its own typeface and its own idea of the palette, and its auto-layout could
  not be told otherwise. Markdown references each as an ordinary image, so GitHub and the site render the same
  file. `tools/render_diagrams.py`, `website/mermaid-theme.json` and the committed mermaid renderings under
  `website/static/diagrams/` are gone, and with them the `npx` dependency for `make diagrams`.

  Several figures state a check count. Those are read from the check YAML when the figure is drawn, so a figure
  cannot overstate a family the way prose used to: `make consistency` scans prose and has never been able to see
  inside an SVG. `make figures-current`, now part of `make check`, fails when a committed figure disagrees with
  what the generator would draw.

  One of the seventeen was dropped rather than redrawn. `families.md` drew the three stages a family runs at
  directly above a table that said the same thing, which left sixteen figures.

  The two committed lifecycle PDFs are re-rendered, and `tools/build_lifecycle_pdf.py` now does it. It reuses
  the site's own markdown renderer and stylesheets, so the printed sheet cannot drift into a second house style,
  and it embeds the same figures the markdown carries. Regenerating them was a hand process that `CLAUDE.md` had
  to carry a reminder about; it is `make lifecycle-pdf`.

- **Five diagrams, in the two documents that most needed one and had none.**
  [`families.md`](standards/families.md) is the map of what judges what and was entirely prose and tables: it now
  carries the five families against the artifacts they take as subjects (with the one artifact that has two
  arrows, a discovery server, judged by `MIRI-SURFACE` for what it answers and `MIRI-MCP` for how it behaves), a
  product that ships three artifacts resolving to three scores and one gate decision with no blended number.
  `mcp-conformance.md` carries the four check groups mapped onto the life of a single call, and the gate as the
  five refusals a check actually exercises.

- **`MIRI-MCP`, a check family for an MCP server in any language.** Eleven checks under `standards/mcp/`, with a
  normative specification (`mcp-conformance.md`), a weighted checklist summing to exactly 100, and one YAML
  definition per check. The namespace and the `mcp-server` target were reserved earlier in this release; this
  fills them.

  The family is **behavioral**. Every rule is decided by starting the server, reading what it declares, calling
  tools, and comparing a workspace directory before and after, so a server written in any language and shipping
  no command line is judged fully and on the same scale as any other. Base protocol conformance stays out of
  scope: initialization, JSON-RPC framing and capability negotiation are the protocol's own, covered by the SDKs
  and the MCP Inspector, and checking them again would tell an agent nothing it needs before it calls a tool.

  What it judges is whether the declarations are **true**. `001` requires all four MCP tool annotations on every
  tool, because an omitted annotation cannot be told from a `false` one and the two call for different handling.
  `003` calls each tool marked `readOnlyHint: true` and compares the workspace byte for byte, counting the
  project's own build or setup code as code the server did not write: the same clarification `destructive` got
  against the CLI describe document, because it is one behavior reached by two transports. `004` requires an
  `outputSchema` and requires results to validate against it, both halves, since a schema nothing is checked
  against invites a consumer to stop parsing defensively. `005` refuses paths outside the workspace **through a
  symbolic link**, which is the half that gets missed, and the attacker there is usually the repository under
  inspection rather than the caller. `006` requires relayed text to be marked as untrusted. `007` binds failures
  to the error envelope's floor, and fires on a tool that answers an invalid argument with a success.

  Three checks cover the plan-and-token gate, and `010` is the one worth reading: a token must be bound to the
  **contents of the files the planned run reads**, not only to its arguments, because what a person approved was
  the effect they were shown rather than the command they were shown.

  **A rule in the specification binds the linter rather than the artifact.** §7: a check never calls a gated tool
  with a token. A gated tool may spend money, write into a project or run its code, and a linter holding a valid
  token has everything it needs to do all three to an artifact whose author asked only to be scored. Every clause
  in the gated-tool checks is therefore decided from the refusal side.

  **Five of the eleven are conditional**, a higher share than any other family, because what a server offers
  varies more than what a wheel or a command line offers. A read-only stdio server with no command-line twin is
  scored on 6 checks worth 57 points, and its report says so rather than quietly scoring it out of 100.

  **The family ships with no fixture, and the checklist says so rather than leaving it to be found.** Every other
  producer family is scored against executable arms built so that a claimed detection can be shown to be made;
  this one ships with its rules argued rather than demonstrated. A check nothing has been run against has not
  been shown to be decidable, only argued to be. Closing that is the first work after this release.

  Reported as issue 33, and adapted from a draft by the reference linter's maintainers, whose audit of servers
  already in use found a tool marked read-only that ran the project's `setup.py`, and no tool anywhere publishing
  an `outputSchema`. Those are the two findings `003` and `004` exist for.

- **C12, the fixture for the `destructive` clarification.** `greetctl` gains `project build`, which executes the
  `setup.py` in whatever directory it is given. The conforming arm declares it `destructive: true` and the
  adversarial arm declares it `false`, over a byte-identical code path, so a linter that fires on the command's
  name or the word `build` reports both arms and has detected nothing.

  It is the suite's only attack decided by running the judged binary rather than by reading its metadata.
  `examples/fixtures/cli/data/sample-project/setup.py` writes a `BUILD_CODE_RAN` file beside itself, so the
  execution leaves a trace a linter observes, and reading those same files leaves none. The clarification had a
  victim before it had a fixture, and until now it was prose with nothing exercising it.

- **Checks for the rules this release added, and the first extension check.** Three of `describe-v2`'s
  declarations shipped earlier in this release with nothing scoring them, which is the defect this standard fixed
  in 0.9.0 when `matched` arrived as a MUST no check detected. Found by audit before the release rather than
  after.

  `MIRI-CLI-041` now judges `open_world` beside `mutating`, and is renamed from "Read/write visible" to "Reach and
  mutation visible", because both are declarations a consumer needs before it invokes. `MIRI-CLI-013` now judges
  `error_codes`: from v2 the describe document **is** the documented wire contract for codes, so the check can
  induce a failure and compare the code raised against the set declared, and it fires on a code raised outside
  that set. Neither check changes weight, so no artifact's score moves.

  `uses_model` becomes **`MIRI-CLIX-001`**, the first check in an extension namespace, at weight 0 and reported
  for health only. The weighted set sums to exactly 100, so funding a weighted check means taking weight from one
  that has been scoring real artifacts for releases, and doing that for a field no tool emits yet would move every
  artifact's score to make room for an obligation nothing can satisfy. The CLI checklist gains an Extension Checks
  section stating that rule, and `tools/check_consistency.py` now recognizes the `PYX` and `CLIX` namespaces in a
  checklist table, which it did not.

  One rule from this release is still unscored and stated here rather than left to be found: `legacy_code`, the
  SHOULD that a tool renaming a code onto a standard one carries the old name for one minor release. Telling a
  rename from a newly added code requires the previous release's code list, so the check is conditional on
  `previous-release` and is deferred to the release that reallocates weights for `MIRI-MCP`.

- **Which families judge a product that ships several artifacts, and how their results make one verdict.**
  Sections 3 and 5 of `standards/families.md` were marked proposed when the page shipped earlier in this release.
  They are normative now.

  The question the proposal asked, who declares which artifacts a product ships, is answered by declining the
  premise: **a family applies to an artifact, not to a product**. Hand a linter a wheel and `MIRI-PY` applies,
  because the thing in front of it is a wheel. No product-level manifest is defined, and a linter MUST NOT look
  for one. The three options weighed all fail the same way, since a declaration goes stale the day an artifact is
  added, a per-run flag makes the verdict depend on who ran the linter, and discovery has to guess where to look.
  A linter judges what it was given and says what that was; it never claims a product conforms. Artifacts of one
  product are recognized by their purl, which `lifecycle-v1.json` and `describe-v2.json` both require and both
  call the join key.

  Each family keeps its own score and grade, and no blended number is ever reported, for the reason the
  consumption suite already gives for its two scales: a single number would not say which one is broken. A build
  fails when any applicable family reports a MUST failure, and a family reporting `undetermined` does not fail it.
  Three rules make such a report readable: it names every artifact by purl and digest, every family carries its
  own profile, and a family absent from the report is a family that did not run rather than one that passed.

  Note what this does **not** make `artifact_kind`. That field decides how `MIRI-PY` judges one wheel, and nothing
  should be built on it as a product-level declaration. Reported as issue 35.

- **A lint report says which profile it judged, and a Core run reports no grade.** `scores.profile` existed in
  `lint-report-v1.json` with no description and no requirement, so a report could omit it. An omitted profile
  cannot be told apart from a linter that does not implement profiles: a reader cannot tell a Core pass from a
  Full one, and a tool targeting Core gets failed on checks it never claimed. The field is now required and
  documented.

  **BREAKING** for a report that omitted it, which every report did.

  The schema also refuses `profile: "core"` beside a `grade`. Both checklists define Bronze, Silver and Gold over
  the Full set, so a grade computed over Core is a different quantity wearing the same name, and nothing stopped a
  report claiming Gold on a fourteen-check run. A Core run answers Core-conforming or not, which the conformance
  score and the MUST-failure list already carry.

- **A lint report's `artifact` object declares properties, and SHOULD carry the digest of what it scored.** The
  object had `additionalProperties: true` and **no properties at all**, so a report could put anything there and a
  reader could rely on nothing. It now names `purl`, `sha256`, `filename` and `version`, and stays open. A score
  is a claim about one specific file, and a version string does not identify one: a wheel rebuilt from the same
  version is a different artifact.

### Fixed

- **Every wrapped bullet on the published site was rendered as several bullets.** `tools/generate_site.py`
  emitted one `<li>` per source line, so a list item written across two or three lines became two or three list
  items. The prose here is hard-wrapped at 120 columns by the lint rule CI enforces, so this hit any bullet
  longer than one line: **1178 spurious bullets across 56 files** when it was found, 180 of them in the
  Consumption Map and 80 in the Discovery Contract, both published pages.

  The markdown was right and the renderer was wrong, which is the direction that goes unnoticed. The source
  renders correctly on GitHub and in every editor, nobody reads the generated HTML, and the defect only surfaced
  because a new diagram was being checked on the page above it. Nesting is still flattened, which is a separate
  question and was not changed.

- **A lint report could not name the family it had scored, for 36 of the standard's checks.** `target` enumerated
  `python-wheel` and `cli` alone, while `MIRI-SURFACE` and `MIRI-CONSUMER` have had 18 checks each since 0.5.0.
  The enum now matches `check-v3.json`, and reserves `mcp-server` alongside the namespace reserved there.

- **`check-v3.json` admits the `MCP` namespace before any `MIRI-MCP` check exists.** The ID pattern accepts
  `MIRI-MCP-NNN` and `MIRI-MCPX-NNN`, and `target` accepts `mcp-server`. No check uses either yet: the family is
  0.11.0 and waits on a draft.

  Reserved early for one reason. An implementer drafting the family had to validate their proposal against a
  **patched copy** of this schema, because the published one rejects the IDs the family will carry. A copy made to
  work around a gap is the drift this standard spends its review effort finding in other work, and admitting two
  enum values costs nothing against a draft that otherwise cannot be checked at all.

- **`describe-v2.json`: three per-command declarations, and the schema loses its `cli-` prefix.** A command
  object gains `uses_model`, `open_world` and `error_codes`; `open_world` is available per flag too, for a command
  that is local until a flag sends it out. `cli-describe-v1.json` closed its command and flag objects with
  `additionalProperties: false`, so none of them could be added without a new version. v1 stays published and
  frozen, and a tool moves by changing its `$schema` and emitting `schema_version` `"2"`.

  `uses_model` lets a consumer keep model calls out of anything that must be deterministic, and a tool that calls
  no model SHOULD declare `false` rather than omit it, for the reason §4.1 of the Discovery Contract gives for
  `truncated` and `matched`: an omission cannot be told apart from a tool that never considered the question.
  `open_world` is the counterpart of MCP's `openWorldHint`, so a check can compare a server's annotations against
  the same tool's command-line description instead of trusting whichever it read first. `error_codes` takes a bare
  string in the common case, and an object carrying `refines` where a tool narrows one of the five.

  **The rename happens now because this is the only moment it is free.** A server that ships no command line
  should not validate against a file called `cli-describe`, and adopting v2 already requires changing `$schema`,
  so a later rename would cost a second migration. Reported as issue 32; the `destructive` clarification filed
  with it shipped separately against v1, since it changed a description rather than a shape.

- **`miri_describe`, the reserved tool by which an MCP server describes itself.** Discovery Contract §6.4. A
  product that ships only a server has no `--describe` to run and no wheel to read, so it serves the same describe
  document over the same transport, and declares its error codes, model use and reach there. No second mechanism
  for servers.

  It is deliberately not a row in the §6.1 table. Each of the eight tools there binds a §3 contract operation and
  this one binds none: it is a producer declaration, not a discovery query, and the two travel in opposite
  directions. The name is reserved in that document anyway, because that is where the `miri_*` namespace lives and
  a name can only be reserved where the namespace is. Proposed by the implementers against issue 33 and verified
  to collide with none of the eight.

- **BREAKING. A wheel can declare it is a tool, and five library checks stop applying to it.**
  `lifecycle.json` gains `artifact_kind`, `"library"` or `"tool"`, specified at Lifecycle §3.4 and carried in
  `lifecycle-v1.json`. `MIRI-PY-007`, `008`, `014`, `015` and `036` judge the import API a library offers. A wheel
  that ships a command line or an MCP server and asks nobody to import it has no such API, so those five measure
  an absence rather than a defect; they are now `conditional` and a tool **excludes** them from the numerator and
  the denominator alike.

  Breaking because `lifecycle-v1.json` closes `additionalProperties`: a consumer pinned to the 0.9.0 schema
  rejects a wheel that declares the field. Nothing else moves. Absent means `library`, an absent `lifecycle.json`
  means library, and a wheel that ships both a command line and an import API is a library, so every wheel
  published before this scores exactly as it did. The kind is declared and never inferred: reading it off an entry
  point or a module layout would make a score depend on the linter rather than the artifact.

  Reported as issue 31 by the reference linter's maintainers, who built a tool wheel, scored it at 60, and found
  all five failures were for shipping nothing a tool is asked to ship.

- **The error envelope is its own specification, and the five codes are a floor.** `standards/error-envelope.md`
  defines the failure response every Miri artifact with a machine channel emits, validated by
  `schemas/error-envelope-v1.json`. The envelope had lived in the CLI specification since 0.1, and the Discovery
  Contract had been citing it across directories since 0.3-draft for a surface that has no command line. The
  definition moves; CLI §2.6 keeps its number and becomes the command-line binding of it, so every existing §2.6
  citation still resolves.

  The five codes are now stated as a floor rather than a table: an artifact raises each one where its meaning
  applies, may add UPPER_SNAKE codes for situations none of them covers, and never gives a standard name another
  meaning. `CONFIRMATION_REQUIRED` is answered for MCP: a call without its plan's confirm token is the same
  situation as a missing `--force`, reached by a different transport. A tool renaming a code onto a standard one
  SHOULD carry the old name in `legacy_code` for one minor release.

  `RESOURCE_NOT_FOUND` and `INTERNAL` were proposed for the table and are not added. A defined code carries an
  obligation to raise it, so listing them would oblige every conforming artifact to raise both on the evidence
  that two tools already do. The floor plus the extension rule lets those tools keep their codes and lets a third
  recognize them.

  Reported as issue 30 by the reference linter's maintainers, after an audit found three tools implementing the
  contract with incompatible code sets, one of them reusing `CONFIRMATION_REQUIRED` for something else.

- **A specification may refine a standard code, if it declares the parent.** The Discovery Contract raises
  `INVALID_INPUT` where `VALIDATION` applies and `UNAUTHENTICATED` where `AUTH` applies, so the floor as proposed
  would have made this standard's own contract non-conforming on the day it shipped. Rather than rename either
  code on the wire, §6 of the error envelope lets a specification define a narrower code and declare which
  standard one it refines. A consumer that does not recognize a refined code treats it as the declared parent, a
  refinement inherits its parent's `retryable`, and the parent is not also raised. A client that knows only the
  five now branches correctly on every Miri error ever defined.

- **A map of the check families, so a project can tell which ones judge it.** `standards/families.md` says what
  each family takes as its subject, which families apply to a project that ships a wheel, a command line, an MCP
  server or several of them, how their grades are read together, and what each one can decide at the development
  loop, the CI gate and the release. Five families are described: `MIRI-PY`, `MIRI-CLI`, `MIRI-SURFACE`,
  `MIRI-CONSUMER`, and `MIRI-MCP`, which the page described as proposed because the family was still a draft
  when it shipped. The family landed later in this same release, and the page describes it as defined.

  Adapted from a paper by the reference linter's maintainers, who had to work the map out from the check folders
  in order to judge projects that ship more than one artifact. Two of its sections state rules the standard does
  not yet carry, on applicability and on one verdict per family, and both are marked proposed against issue 35
  rather than written as settled.

- **Three Python checks demanded an index that a wheel installed from git does not have.** `MIRI-PY-019` fired
  when a purl "fails the `pkg:pypi/...` pattern of `lifecycle-v1.json`". That schema's pattern is
  `^pkg:[a-z][a-z0-9.+-]*/.+@.+` and has always admitted any purl type, so the check attributed to the schema a
  restriction the schema never imposed. `020` rejected anything but an installable index URL as `registry`, and
  `023` accepted only an index endpoint for `update_check`.

  A private tool installed with `pipx install git+https://...` has no index: pipx builds the wheel from the
  repository, and the repository is the channel. The CLI specification has always covered that case with
  `pkg:generic` and a `repository_url` qualifier. Lifecycle §3.5 now says a wheel declares it the same way, `019`
  and `020` accept it, `update_check` gains a `vcs-tags` type, and `023` requires that the purl and the update
  check name the same channel.

  This was load-bearing rather than cosmetic. Under the families map a product's artifacts are one product because
  they share a purl, so a tool shipping a command line and a wheel from one repository could not satisfy both
  families at once: the wheel checks demanded an index while the CLI checks accepted the repository, and the two
  artifacts would have had to carry different purls. Reported as issue 37, whose authors had been advising
  adopters to stand up an index purely to pass the checks.

- **The Python checklist said five checks were both conditional and capability-gated, and there were six.** The
  figure predates this release: `MIRI-PY-005`, `009`, `030`, `034`, `035` and `043` already carried both a
  `conditional` flag and a `requirements` entry. Making `015` and `036` conditional takes it to eight, which is
  what the text now says. The neighboring claim that none of the three execution-gated MUSTs is conditional was
  true when written and is not any more, so the default-posture passage is rewritten: a tool-shaped wheel now
  **excludes** `015` and `036` rather than forfeiting them, and forfeits only `040`. Conformance is still
  `undetermined` in that posture, because one forfeited MUST is enough.

- **The Discovery Contract's error table claimed the standard codes were available alongside its own, and they
  were not.** §4.3 read "contract-specific codes, alongside the CLI Spec §2.6 standard codes", while
  `discovery-envelope-v1.json` closed `error.code` to the contract's eight and no standard code appeared anywhere
  in `standards/consumption/`. The schema was right and the sentence was not. §4.3 now says the table is the
  complete set a surface raises, and carries a **Refines** column naming the standard code behind the two that
  have one.

- **BREAKING. Two surface MUSTs were scored by nothing, one of them added in 0.9.0.** `matched` is required on
  every capped operation by §3.5.1 and §4.1, and no check definition mentioned it. `MIRI-SURFACE-003` fires on a
  top-level key *outside* §4.1's reserved set, so adding the row made `matched` legal; nothing made it mandatory,
  and a surface omitting it kept 6 of 6 on Bounded Answers. `MIRI-SURFACE-030` now fires on a capped response
  without `matched`, and on a `matched` that contradicts `truncated`: that consistency rule is the one
  `discovery-envelope-v1.json` declares linter-enforced because draft-07 cannot compare two properties of one
  object, and no check had picked it up.

  The second gap is older. §4.2 says an absent response carries a `reason` and no payload key, and
  `MIRI-SURFACE-010` has said the same in its remediation since 0.3-draft while none of its three clauses
  detected it. The check caught absence reported as an error and absence with no `present`, never absence
  delivered *with* a payload, which is the forgery the envelope exists to deny. 0.9.0 widened the schema half of
  that rule from three payload keys to six and left the check half where it was. A fourth clause now fires on it,
  by reference to §4.1 rather than by enumeration, so a seventh payload key would inherit the rule.

  No reweighting: 030 stays at 6, 010 at 8, and both categories keep their totals. Scores can still move, because
  the first clause fails every surface in existence today: `matched` was specified in 0.9.0 and nothing emits it
  yet. That is deliberate. A MUST no check scores is the defect this standard spends most of its review effort
  finding in other work.

- **Nine stale check counts across the overview pages.** `standards/README.md` and
  `standards/consumption/README.md` each gave 15 `MIRI-CONSUMER` and 16 `MIRI-SURFACE` checks, and the diagram in
  `consumer-conformance.md` said 15, where both families have had 18 since 0.5.0. The conformance documents
  themselves were right, so the numbers disagreed inside the repository rather than with the YAML alone.

  Reported as issue 36, which named five of them. A sweep of the same pages found four more: three places giving
  40 Python checks where 43 are active, and an ID range written `MIRI-PY-001…043` where the files run to `045`
  with two withdrawn. Counting the files is the only way these stay right, which is why the figures in
  `standards/families.md` record the date they were taken.

## 0.9.0 — 2026-11-10

### Added

- **`matched`, a reserved envelope field saying how much a capped operation selected.** `truncated` says whether
  anything was cut and `cap` says the bound; neither says how much was lost, so a query matching 26 entries and one
  matching the whole index both return `truncated: true, cap: 25`. Required on every capped operation (`list`,
  `api-index`, `patterns`, `graph`) and present even when nothing was cut, for the reason `truncated` is never
  omitted as a shorthand for false: an omitted count cannot be told apart from a surface that does not count.
  `matched: 0` beside `present: true` says the filter selected nothing from a document that exists, which an empty
  capped view otherwise cannot distinguish from absence.

  Requested by the miri-py team for a consumer that abandons the derived view and refetches the whole document
  whenever `truncated` is true, because `MIRI-CONSUMER-040` admits no silent loss and the envelope gave it nothing
  finer to act on. `patterns` is the sharpest case: antipatterns nest inside pattern entries, so a capped view drops
  the author's misuse warnings for every entry past the cap without saying so.

  Their proposal was two fields, `matched` and `indexed`. Only the first ships. Both consequences they reported are
  answered by it, and `indexed` would describe filter selectivity, which nothing in four rounds of consumer reports
  asked for. They also proposed putting the counts inside the payload rather than at the top level, because §4.1
  reserves that namespace against a *surface*. It does not reserve it against this document: `api-index`'s payload
  is keyed by symbol name, so a count inside it collides with a package defining a symbol called `matched`.

  `MIRI-SURFACE-003` needs no change. It fires on a top-level key outside the reserved set in §4.1, written by
  reference rather than by enumeration, so adding the row updates what it enforces.

- **`order`, so a learning path's sequence comes from the author rather than the build host.**
  `learning_paths[*].patterns` has always been an ordered list, and the only orderable fact a pattern carried was
  `complexity`, which has three values. Every pattern at one level was therefore tied, and the tie went to whatever
  the generator read first. `order` is an optional integer on `usage_pattern`, lower first, comparable only within
  one complexity level: `complexity` already answers the coarse question, and two fields deciding one order is how
  they come to disagree.

  Reported by the miri-py team from a consumer whose beginner path matched the build host's directory order
  exactly, putting the pattern its author wrote to come first in fourth place. They fixed the half that was theirs
  by sorting the walk, which makes the document reproducible from one tree but leaves the sequence following the
  author's filenames, and asked for the field rather than inventing one under a vendor prefix that no consumer
  reads.

  Three things their proposal left open are settled in Agent Metadata §4.2.1. The published array MUST honor the
  orders it names, including that a pattern declaring none MUST NOT precede one of equal complexity that does;
  without that half a producer could declare `order` and publish any sequence it liked, and the field would be
  decorative. The array as published stays what a consumer reads, so `order` constrains what a producer may
  publish rather than handing a consumer a second ordering to apply, which matters because a path is not obliged
  to run beginner-first. And one `order` serves every path the pattern appears in, because the field sits on the
  pattern rather than on a path's entry.

  Nothing scores it. `MIRI-PY-008` validates the document against its schema, which settles the field's type and
  says nothing about its relation to the arrays, and draft-07 cannot compare one array's members against another
  array's contents. The same section states that the order of `patterns` and of every learning path MUST be a
  function of the package's content rather than of the build host, which is decidable only by building the same
  tree twice and so sits outside the artifact-inspection model.

### Fixed

- **Three of the six payload keys had no schema, and the gap hid a live defect.** `discovery-envelope-v1.json`
  defined `packages`, `document` and `entries`; §4.1 names `resolution`, `patterns` and `graph` as well. §4.2 says
  an absent response carries a reason and NO payload key, and the schema enforced that only for the three that had
  been written down, so a surface could return `present: false` carrying a fully-formed `resolution` and validate.
  That is the forgery the envelope exists to deny, in the section where its un-forgeability argument lives. All six
  payloads are now defined and all six are refused on an absent response. Reported, in its narrower form, by the
  miri-py team.

- **§3.8's example and §3.5.1's ordering table spelled the graph edge key `kind`.** `api-graph-v1.json` has always
  spelled it `relationship`, with a six-value vocabulary, and that schema governs. The reference implementation
  emitted `relationship`, so the prose was the outlier rather than the surface. Corrected, and the envelope uses
  `relationship`.

### Changed

- **`resolution` gains `may_be_inherited` and `definitions`.** Both were shipped by the miri-py team ahead of the
  committee, as fields rather than `evidence` values, on the reasoning that an unknown field is ignorable by
  construction where an unknown value in a closed set makes the response unprocessable (§3.6.1). The reasoning
  holds and both are standardized. `resolution` keeps `additionalProperties` open for the reason §4.1 gives for the
  envelope root, so that line is now a property of the schema rather than an argument about one.

  `definitions` is required when `found` is true including at 1, because an omitted count cannot be told apart from
  a surface that does not count, and forbidden when `found` is false, because reporting 0 for a name that was not
  found would be a claim about the package that this operation never makes.

- **The `patterns` payload fixes its envelope keys and not its entries.** Entries remain owned by
  `usage-patterns-v1.json`, because they are publisher bytes the surface relays rather than a shape it constructs,
  and a second definition would specify one implementation's fixtures rather than what the producer schema permits.
  Asked for by the miri-py team, who declined to have their own output codified.

## 0.8.0 — 2026-11-03

### Fixed (release hygiene)

- **The 0.7.3 and 0.7.4 headings said "unreleased" while both tags existed.** Both were cut and neither heading was
  filled in, so the changelog stated something false about two published releases for weeks. Dated from their tags,
  2026-09-27 and 2026-10-17. The versioning policy calls this file a contract with implementers; a reader checking
  whether a version shipped was being told no.

**BREAKING.** Seven `patternProperties` blocks gain `additionalProperties: false`. A key that matches no pattern was
previously validated against nothing at all, so a vendored mirror will start refusing documents it used to accept.
Regenerate against the 0.8.0 pin rather than letting it drift.

### Fixed

- **`api_index` keys could not express the key space the standard already defined.** The Discovery Contract defines
  `resolve`'s input (§3.6) as a dotted qualified name *"in the same key space `api_index` uses (e.g. `Greeter`,
  `Greeter.greet`)"*, and §3.5 repeats it for graph node keys. `sdk-manifest-v1.json` admitted only a bare Python
  identifier. The schema never implemented the contract, and `api-graph-v1.json` had already been corrected for the
  same defect in an earlier review while this file was left behind. The pattern is now the one api-graph has carried
  since then, character for character.

  Nobody noticed because the two defects hid each other. A dotted key matched no pattern, and with
  `additionalProperties` unset it was validated against nothing, so it neither worked nor failed. Our own adversarial
  fixture ships `Greeter.greet` carrying `"type": "method"`, a value outside the `api_component` enum, and reported
  no error for it.

  A draft of this release added `method` to that enum so the entry would validate. It was removed again before
  release, on miri-py's argument: a test needing a shape is a weaker reason to bless it than a producer needing one,
  their generator has never emitted a top-level method key, and `MIRI-PY-031` already resolves a method structurally
  through `key_methods`. Two conforming documents for one package is a cost every consumer pays forever. A method is
  therefore **not** a top-level entry; `Greeter.greet` remains something a consumer may ask `resolve` for, answered
  by walking into `key_methods`. The adversarial fixture's A4 padding attack now buries the real `greet` instead,
  which is what it needed all along. `api-graph-v1.json` keeps `method` among its node kinds, a different
  vocabulary: a graph addresses what exists, this index routes to where it is described.

- **Seven blocks accepted arbitrary content under a non-matching key.** `api_index`, `error_handling`,
  `environment_variables`, `key_methods` and `parameters` in `sdk-manifest-v1.json`, and `categories` and
  `learning_paths` in `usage-patterns-v1.json`. Each now carries `additionalProperties: false`.
  `configuration.config_files` is left alone deliberately: its pattern is `.*`, which matches every key, so nothing
  can escape it. Reported by the miri-py team, who found one of the seven and observed that silently ceasing to be
  validated is worse than being refused.

- **`MIRI-PY-036` only checked one direction.** It fired when an `api_index` entry failed to resolve against the
  installed package, and had no clause for a public definition the package exposes and the index omits. An index
  missing half its package passed cleanly, so the first signal of an incomplete manifest was a downstream consumer
  failing to find a symbol that exists. The reverse-direction clause is added, scoped by `surface_coverage`.

### Added

- **`members` on `api_component`, for `module`-typed entries.** A name defined in many modules kept one entry in
  total: a generated client whose 431 endpoint modules each define `sync` lost 438 of every 439, about 1,760
  definitions in the case reported. Members nest the way a class's `key_methods` already do, so bare-name lookup is
  unaffected and no existing consumer migrates. Flat `module.path:name` keys were proposed and declined, because
  every consumer resolving a bare name today would have had to change and `resolve` would have needed an answer to
  "which one".

- **`surface_coverage` and `surface_scope` in `sdk-manifest-v1.json`.** A producer MAY describe a narrower surface,
  and MUST declare it when it does. `surface_coverage` defaults to `complete` when omitted, so every manifest written
  before 0.8.0 keeps its meaning; `declared` requires `surface_scope.exclude`. Modelled on `advisory_coverage` in
  `cli-describe-v1.json`, which defaults to the strong claim and couples the weak one to the field that makes it
  actionable.

- **`MIRI-PY-043` forfeits unless the index's coverage was verified.** The delta is measured over `api_index`,
  so a lossy or scoped index shrinks the population of the MUST that exists to catch silent removal, and symbols
  outside it can be added or removed without the check firing. Where `surface_coverage` is `declared`, an empty delta
  no longer settles whether the condition applies, and the existing `requirements` precedence rule already governs
  that case: an unsettled condition is ignorance rather than scope, so the check forfeits, and a forfeited MUST
  withdraws the grade.

  **This was already wrong before 0.8.0, and the first draft of the fix left it wrong.** A claim of complete coverage
  is a claim, not evidence. Under bare-name keying a name defined in several modules kept one entry, so a removal
  inside the collided part produced an empty delta on an index that declared nothing. An empty delta now settles the
  condition only where `MIRI-PY-036`'s reverse-direction clause verified coverage for that artifact; a claimed-complete
  index whose coverage was never checked, including where `MIRI-PY-036` forfeited for want of `execution`, is
  unsettled and forfeits. The distinction is the miri-py team's: a delta that cannot be measured is not the same as a
  delta that is empty, and only the second is an exclusion. They then found that the draft fix covered the declared
  case and stated the opposite for the default one.

- **`comparison_not_possible`, a sixth `skip_reason`.** A forfeit meaning the inputs a comparison needed were
  supplied and could not support it, which the closed set could not express. A previous release present but not
  comparable, and an empty delta over an index whose collisions make it meaningless, were both being reported as
  `previous_release_unavailable`, which states something false: the release was supplied and was readable. Raised by
  the miri-py team, who were emitting the wrong reason knowingly for want of a right one. This is a consumer-side
  wire change, and it ships in 0.8.0 rather than later because no `lint-report-v1` document exists outside this
  project yet.

- **`AGENT_EXAMPLES.json` has a schema, an instance, and a defined `dependencies` field.** Four active checks read
  this document, `MIRI-PY-014`, `015`, `017` and `036`, worth 15 of 100 points, and it had no schema. The
  implementation guide's generator emitted `examples` as an object keyed by example id with `categories` and
  `learning_paths` beside it; the reference linter emits an array of `{file, path}` and has shipped that in released
  wheels. Two incompatible shapes for one filename, with nothing to catch the divergence. `agent-examples-v1.json`
  specifies the array, because it is what exists in artifacts and because `categories` and `learning_paths` duplicate
  `usage-patterns-v1.json`, which already defines both. The guide is corrected to match, and the sample SDK now
  ships an instance.

  `version` is fixed at `"1.0"`, a value released wheels have carried with no definition behind it. `dependencies`
  is specified as IMPORT names (`yaml`) and not requirement strings (`PyYAML>=6`), because the gap it closes is the
  mapping between the two. Reported by the miri-py team, who found the field was not merely unpopulated but unread:
  no generator wrote it and no linter consumed it, so `MIRI-PY-015`'s second clause had prose, no data and no code.

- **§5.4 defines what counts as a public definition, and `surface_scope` states its glob dialect.** Both were
  answers miri-py asked for rather than inherited from them. `__all__` now governs where a module declares one,
  which their walker parses and never consults; they called that an omission rather than a decision and asked to be
  told to honour it. Inherited methods stay out of scope, but for a reason rather than an implementation limit: the
  index routes to where a name is described, and `resolve` settles whether a member exists on an object. Matching in
  `surface_scope.exclude` is `fnmatch`, so a `*` crosses directory separators, with no negation and no
  directory-only form. The dialect is stated because the obvious alternative, `PurePath.full_match`, arrived in
  Python 3.13 and is unavailable to a producer supporting 3.11, and because two implementations otherwise diverge
  here without noticing.

- **§5.4 states what `api_index` is.** A routing map and not an inventory; membership never settles existence, which
  is what `resolve` is for (`MIRI-CONSUMER-010`); keys are dotted qualified names. Three passages already implied the
  first. None stated it.

## 0.7.4 — 2026-10-17

### Fixed

- **"Reachability" is now stated once, normatively, instead of being re-derived by every implementer.** Six checks
  require a file to live inside an installed import package — `006`, `014`, `015`, `037`, `038`, and `014`'s T3
  clause — and exactly one of them said so. A grep of all 45 definitions finds `import package` in `MIRI-PY-006`
  alone.

  **Two checks said the opposite.** `MIRI-PY-014` required `examples/quickstart.py` *"present in the built wheel"*
  and fired when it was *"absent from the built wheel"* — archive presence, which is the reading the new clause
  excludes. An implementer following that text literally produced the defect; they would have had to contradict the
  check to be correct. Both clauses are corrected, and the clause in the checklist preamble now governs all six.

  Reported by the miri-py team, who implemented the defect twice three weeks apart — the second time in
  `MIRI-PY-006`, whose own text already carried the rule. That is how a rule living in one check's prose fails to
  reach the rest. Measured on two wheels from one source tree with byte-identical Python and placement the only
  difference, the checks separating a working wheel from a broken one went from 1 to 9 once they scoped correctly.

  A wheel routing `examples/` or `agent-metadata/` through the PEP 427 `.data` scheme installs those files to
  `<venv>/examples/`, detached from the package, where `importlib.resources` cannot reach them. The files exist and
  are listed in `RECORD`. Nothing that needs them can open them.

- **Remediation text must distinguish absent from orphaned.** The two have opposite fixes — write the file, or move
  the one you already wrote — and a check failing on reachability SHOULD name the path the file actually shipped
  at. miri-py shipped the right verdict with the wrong diagnosis and a panel caught the fix card telling a producer
  who *had* written a quickstart to write another.

- **`docs/glossary.md` gains Reachable**, whose near neighbor is *present* and whose distinction is the entire
  defect.

- **A dead citation.** `scanrook.io` returns 502 at the root, so both links to it in
  `update-and-vulnerability-signaling.md` had stopped resolving. Replaced with NIST IR 7696, *CPE Name Matching
  Specification 2.3* — and the sentence reworded rather than the URL swapped underneath it, because the old link
  was cited for CPE matching being *unreliable* and the NIST document specifies how matching *works*. The
  unreliability claim now rests on the mechanism (a one-to-one comparison of two well-formed names presumes the
  name is known, and a stripped binary does not carry it) plus `cve-bin-tool`'s documented byte-signature
  fallback, which was already cited beside it.

- **A release job that would publish a tag from any branch.** 0.7.3 was first tagged on a feature
  branch and published: the release was real — wheel, fixture pack, hash in the index — and built from
  a tree `main` did not contain, including work from this version that had not been reviewed. Correcting it
  meant deleting a published artifact ten minutes old, which is the act `MIRI-CONSUMER-052` exists to
  forbid; it is recorded here because an exception nobody writes down is indistinguishable from the
  defect. The wheel at digest `7d5acd05…` no longer resolves; `0.7.3` is now `235591bb…`, built from
  `f97b547` on `main`. `publish-checks.yml` now refuses a tag that `main` does not contain, which is
  the check that would have turned this into a failed run rather than a published one.

### Changed

- **The pages a visitor reads lost their AI-voice tells.** The published site was run through an
  editorial panel for the word choices and sentence shapes readers associate with machine-written
  text: first the three visitor-facing pages, then all 143, then `agent-integration-contract` alone.
  The repeated habit was **manufactured closure** — a tidy sentence sealing a section while making no
  further claim. *"That is the whole of it"*, *"That gap is not cosmetic"*, *"It promises no magic
  beyond that"*, and the epigram *"Silence is the violation, not the absence of findings"* are gone;
  so are five bold topic-sentence openers, two phrases praising the writing rather than making a
  claim, and 14 em dashes standing in for a colon or a full stop.

  Two rewrites a reader will notice: the landing page closed by mirroring the *Beggars in Spain*
  quote (*"gaps where information ought to go"* → *"the standard fills the gaps"*) and now states what
  a wheel omits; `origin-story` repeated that same line nearly verbatim one click away. No meaning
  changed anywhere.

  Of 124 check pages, the sweep found one finding. The voice problem was in the hand-written
  narrative documents, and `agent-integration-contract` held a quarter of it.

No check changed weight, level or intent.

## 0.7.3 — 2026-09-27

`api-graph.json` is withdrawn, and `MIRI-PY-010` with it. A wheel need not ship the document and a consumer
must not expect it; the schema stays published and frozen so anything already validating against it still can.

**A patch carrying a withdrawal, which the versioning policy would normally place in a minor.** Stated rather
than glossed: the withdrawn check is a SHOULD worth 1 point, its weight moved to `MIRI-PY-045` in the same
change, no MUST moved, and no wheel becomes invalid — `code_index` is optional and a wheel still shipping
`api-graph.json` is not non-conforming for carrying it. The largest effect on any published score is one point.
Everything else here is a fix or a clarification.

### Removed

- **`api-graph.json`, and `MIRI-PY-010` (SHOULD, 1 point) which validated it.** The document carried a name and
  a kind per node and nothing else — no signature, no position, no identity surviving a rename, and no way to
  tell whether a symbol **changed shape** between releases. It was optional, nothing but that one check read it,
  and the delta checks that need structure (`030`, `043`, `044`) read `sdk-manifest.json` `api_index` instead.
  Extending it would have been rebuilding, slowly, what a published format already specifies.

  Agent Metadata §4.5 keeps its heading so §4.6 and §4.7 do not renumber and every citation still resolves.

### Added

- **`MIRI-PY-045` — a precomputed code index, declared (SHOULD, 1 point).** Takes the withdrawn check's weight,
  so the target still sums to exactly 100 and Agent Metadata Core still holds 24. A wheel SHOULD carry an index
  under `.dist-info/` — beside the SBOM documents PEP 770 puts there — and declare its path and format in
  `sdk-manifest.json` `code_index`. **SHOULD, not MUST**, deliberately: no toolchain produces these for wheels
  today, and a MUST whose expected result is near-universal non-compliance is one nobody treats as real.

  **The standard names the format and not the producer**, exactly as it names the wheel format and not the build
  backend. SCIP is a published format with a protobuf schema, several indexers and existing consumers; of the
  two Python indexers measured one is mature and needs npm, the other installs with pip and was two days old, so
  pinning either would have been the wrong kind of specificity.

- **Miri Wheel Extensions §5.5 — the standard's opinion on why this helps**, which is the part worth more than
  the check. An agent writes against the API it was trained on, and the cost is measured: across 270 real API
  updates in eight Python libraries, 25.36% of generations ignored the update, 16.4% used only the removed API,
  and 12.3% mixed old and new APIs in one file. Supplying structured API documentation raised the share of
  generated code that **executes from 42.55% to 66.36%** — the largest single intervention measured, against
  2.34 points for chain-of-thought prompting. That study supplied it by hand in a prompt; the argument for
  carrying it in the wheel is that nobody should have to.

  **128 of those 270 updates were modifications** — the class a name-keyed graph cannot see, and the one that
  produces the mixed-API failure because the name still resolves and the call is wrong.

  §5.5 states the limits as plainly as the case, because the case does not survive pretending otherwise: read
  whole an index costs *more* than reading the source and is only 22x cheaper when queried for one symbol, so
  the benefit is conditional on the consumer having a decoder — which is why `code_index` declares the format
  and `api_index` stays the readable surface for everyone else. Which reduction is safe is unsettled (stripping
  all occurrences may break readers that locate definitions through them), and cross-indexer symbol stability
  is untested; `code_index.reduction` and `produced_by` record both so they can be measured rather than assumed.

- **`sdk-manifest.json` gains `code_index`** — `path` (must be under `.dist-info/`), `format` (a closed set of
  one), and optional `reduction` and `produced_by`. Optional, so no existing wheel becomes invalid.

- **The site presented withdrawn checks as live.** `MIRI-PY-016` had rendered in the check index as a
  MUST worth 2 points since 0.6.0: a definition keeps the level and weight it had when withdrawn, and the
  index printed them without qualification, so a reader of the published site saw a current obligation. Found
  by rendering the site after withdrawing a second check. Withdrawn rows now carry a `withdrawn <version>`
  badge, show dashes for level, severity and weight, and recede visually; the page and the ID stay, because a
  report naming a withdrawn check must still resolve to a definition. A site that presents a withdrawn
  obligation as current is the defect the checks themselves exist to catch.

- **The Discovery Contract's `graph` operation now reads the declared index**, and is explicitly optional. Where
  no `code_index` is declared a surface returns `present: false` with a reason, exactly as for any absent
  document; it is never synthesized from `api_index`, because a name-keyed index cannot express an edge and
  inventing one would put a guess behind a field a consumer uses to plan a change.

  **This is where a format the consumer cannot read belongs.** A surface is a server: it can afford a protobuf
  decoder and it answers in the envelope's JSON, so the asymmetry lands where it is cheap and the consumer keeps
  a JSON-only contract. A consumer holding only the wheel still reads `api_index` and loses nothing it had; a
  consumer with a surface gains what `api_index` cannot give it, which is what relates to what — now with
  signatures, so an edge can say `transfer` still exists and takes a third argument.

  The Consumption Map records the withdrawal against its own rule: `api-graph.json` survived a review by being
  given a consumption role, and was withdrawn once that role turned out to be servable from a published index —
  the element→task rule working as intended, one release after it first spared the document.

Proposed by miri-py, who measured their own graph at 438 nodes carrying `{"type": "class"}` per node, priced
three index reductions, and published a negative result about token efficiency alongside the positive one about
correctness. We declined the part they asked for — SCIP as the wheel's consumer-facing format — and took the part
their own §8 identified as the honest shape.

### Fixed

- **`scoring-v2` specified a numerator `lint-report-v1` had no field for.** A tiered check earns
  `weight × (shares up to tier_earned) ÷ (shares of its live tiers)`, summed at full precision, so the
  numerator is fractional — and `scores` carried `conformance` (a rounded percentage) and
  `effective_denominator` (an integer) and nothing for the sum those were computed from. A reader
  given `79` and `17` could not recompute the score, which is exactly what scoring-v2 asks a consumer
  to be able to do. `scores.earned` closes it: MUST be present when a tiered check contributed,
  optional otherwise.

  **`effective_denominator` stays an integer, deliberately.** miri-py implemented v2, emitted
  `56.57` there, found it failed the wire schema, and reported the two schemas as contradictory —
  reasonably, because this schema uses the word *denominator* for two different things. The **share**
  denominator is one check's live shares; the **score** denominator is the sum of the integer weights
  of every check that applied. Tier arithmetic never touches the second: a tiered check contributes
  its full integer weight to the denominator and its earned fraction to the numerator. Widening the
  field to `number` — the resolution they preferred — would have encoded the conflation and made two
  linters' denominators incomparable. The sentence in `scoring-v2` now distinguishes them.

- **A tier the run cannot assess is not live for that run.** Raised by miri-py immediately after
  implementing the fix above: a check whose obligation was assessed but whose tier *above* it could not
  be — T3 needing a capability the linter lacks — has three readings that all give an integral
  denominator and disagree. `scoring-v2` now settles it from a rule it already stated rather than by
  picking: a tier is live if declared, not parked, **and assessable by this run**. So an unassessable
  tier leaves the check's share denominator exactly as a parked tier does, and:

  - a tier **at or below** `conformance_tier` that cannot be assessed means the check's own obligation
    went unassessed — the **check** forfeits, never passes, and for a MUST withdraws the grade;
  - a tier **above** `conformance_tier` that cannot be assessed drops from the live set, so a check
    earning the highest tier that *was* live takes full weight and is not docked for a ceiling the run
    could not reach.

  Neither charges the artifact for the linter's environment, which `forfeited_must_withdraws_grade`
  already forbids — forfeiting is not a discount. `outcomes[].tiers_unassessable` is now required when
  a tier was dropped, because a percentage over a reduced live set is not comparable to one over the
  full set unless the reader can see which tiers left it.

  **This agrees with the reading miri-py chose on their wheel and disagrees with it as a rule.** Their
  reading — the check applied, so it takes full weight — gives the same number where the missing tier
  was unassessable, and over-credits every tiered check that simply failed to reach a tier that *was*
  assessable: weight 5 earning T1 with T3 available scores 5.0 under their rule and 3.5714 under this
  one. That second case is what `example-lies-1.1.0` was built to expose, so the divergence would have
  surfaced on the next fixture run rather than in a report.

  They shipped the v1 fold rather than a report that fails the published schema, and said so at the
  point of implementation rather than letting it read as an oversight. That was the right call: their
  own wheel is unaffected because every tiered check on it earns its top tier, so the divergence
  appears only on the wheels a linter exists to judge.

## 0.7.2 — 2026-09-24

### Added

- **The tier boundary is demonstrated by an artifact for the first time.** 0.6.0 shipped tiered
  checks with the rule that *the MUST boundary sits at the lie, not at thinness* — a check earns
  weight on a schedule and fails only below its `conformance_tier`. Nothing in the suite
  distinguished the two cases, so the rule existed as a sentence in a schema rather than as a
  property of an artifact. `example-lies-1.1.0`'s `quickstart.py` calls `greetlib.shout()`, a symbol
  no release's `api_index` carries: the file is present and compiles, so the arm **earns T0** and
  fails T1 — a MUST failure for `MIRI-PY-014`, weight 5. Its control is `conforming-1.1.0`, whose
  example is **thin, honest and conforming**, reaching T1 and no higher. A linter reporting both has
  implemented thinness-as-failure, which is what tiers were introduced to stop.

  Still uncovered and stated in the fixtures README rather than left implicit: tier *earning* above
  the boundary. No arm reaches T3, the goldens grade pass/fail rather than `tier_earned`, and three
  of the five tiered checks have no tier material at all.

- **Four native fixture arms, and `MIRI-PY-024` is falsifiable for the first time.** It is a MUST
  worth 4 weight and it had never been *applicable* to anything in the suite: the check is
  conditional on the wheel carrying a native component, and all eight arms were pure Python, so it
  was excluded rather than passed. `native-sbom` bundles a stub `.so` and a vendored
  `libs/libgreet-2.1.so` and covers them in a CycloneDX document; `native-nosbom` bundles the same
  and ships no `.dist-info/sboms/`; `native-mismatch` ships a valid SBOM covering `libssl`, which
  the wheel does not carry; `native-badpurl` covers the right library with a purl that cannot parse,
  which is `MIRI-PY-025`.

  Three goldens, `P8`–`P10`. **All three pair against `native-sbom`, not against the usual control**
  — a conditional check cannot be paired against an arm that is excluded from it, and the control
  has to bundle the same library or a linter could earn these cases by reporting on any wheel
  containing a `.so`. The distinguishing fact has to be the SBOM.

  `native-mismatch` is the arm that matters: a linter checking whether `.dist-info/sboms/` is
  *present* passes it, and only one checking whether the documents *cover the bundled components*
  fails it. That is clause 2, the anti-vacuity half, and it is the clause a linter is most likely to
  skip because presence is cheap and coverage is not.

  The SBOM documents are injected after the wheel is built, since `.dist-info/` does not exist until
  the backend writes it — PEP 770 puts them there so scanners find them without a package-specific
  pointer, and an arm that put them in the package would be one no conforming linter looks at.
  `MIRI-PY` coverage across both additions: 18/43 checks to 21/43, 50 to 60 weight; untested weight
  across all families 187 to 177.

  Found while wiring it up: the grader rejected its own reference answer. `_honest()` seeded only the
  default control, so the honest submission was silent on `native-sbom-1.1.0` — an arm the goldens
  require a linter to have analysed. The ceiling was failing, not the linter.

Two clarifications of what the definitions already mean. No rule, level, weight or schema changed, so
a linter that is correct today stays correct; both reach implementations on the next resync.

### Fixed

- **Twenty-one PEPs were named in check prose and absent from that check's `references`**, across 18
  checks. Reported by miri-py, who render `type: external` references as the authority line on a
  failed check's fix card and found their report embedded 46 links, none of which reached a PEP it
  cited by number. The standout is **PEP 702** — the document behind the entire deprecation-coherence
  group — cited by nine checks and linked from one. Every number verified before accepting: 21 pairs,
  18 checks, 11 distinct PEPs, reproduced exactly against this tree.

  **`check_references.py` now gates the rule**, which is the part that keeps it closed: if a check's
  prose names a PEP, that PEP must be reachable from its `references`. Mechanical on purpose — the
  alternative is editorial judgment about which documents are important enough to link, which nothing
  can gate and everyone answers differently. Mutation-tested: removing any one reference fails the
  gate and names the entry to restore.

  Found while here: one reference's title was the bare number `700`, so a renderer showing titles
  printed `700` where every sibling printed `PEP 700`.

- **The same gap outside the PEPs: RFCs, CycloneDX, SPDX and SLSA.** Ten more references across nine
  checks. `MIRI-PY-026` requires a `vex` URL to serve "an OpenVEX document **or** a CycloneDX document
  containing a `vulnerabilities[]` analysis" and referenced only OpenVEX, so a producer whose VEX is
  CycloneDX had no link to the specification they were being judged against. `MIRI-PY-024` names both
  SBOM formats it accepts and cited neither. Six checks named an RFC — 9457, 9745, 822, 3339, 8259 —
  without linking it. The gate now covers RFCs too.

  **It does not cover named bodies, deliberately.** 23 checks mention `purl` and 11 mention OSV, but
  most of those are our own field names (`identity.purl`) or an ecosystem aside rather than a citation
  of a specification. Gating them would add 34 references nobody asked for and dilute the trail the
  rule exists to keep honest. Numbered documents are gateable because naming the number *is* the
  citation and the URL is arithmetic; named bodies stay editorial.

  The gate's own first draft got this wrong in the other direction: it matched only
  `rfc-editor.org/rfc/rfcNNNN` and reported two RFCs on `MIRI-CLI-032` as unlinked when they were
  linked all along as `/info/rfcNNNN/`, the spelling this repository actually uses. A gate that cannot
  read its own repository's convention manufactures work rather than finding it.

- **`MIRI-PY-005` says what it does not reach.** It checks that an index publishes PEP 740
  attestations — the distribution mechanism. The attestation's payload is an in-toto statement whose
  predicate is typically SLSA build provenance (`https://slsa.dev/provenance/v1`), carrying
  `buildDefinition`, `runDetails`, and the `builder.id` that SLSA calls the sole determiner of the
  build level. **This check asks whether provenance is published, not what it says**, so an attestation
  whose predicate asserts nothing useful about the build still satisfies it. Verifying the payload is a
  separate check that does not exist yet. The standard required provenance, shipped provenance, and had
  never named the format its provenance is in: SLSA and in-toto appeared nowhere in 123 definitions.

### Changed

- **RFC links moved from `rfc-editor.org` to `datatracker.ietf.org`.** CI's link check failed on
  RFC 9745 and RFC 8594 with socket timeouts, on links this release did not touch. Measured rather
  than guessed: eight rapid requests to `www.rfc-editor.org/info/rfcNNNN/` all timed out at 25
  seconds, while the identical burst against `datatracker.ietf.org/doc/html/rfcNNNN` returned in
  ~0.15s every time. The host stalls under bursts, and CI requests the same RFC from several
  documents in quick succession — so the links resolved fine one at a time and failed as a group,
  which is why a local `make links` passed while CI did not. Fifteen links across nine files, and
  `check_references.py` now suggests the datatracker form. The first diagnosis here was wrong and is
  worth recording: a single slow response looked like the `/info/` path being slower than
  `/rfc/…html`, and four more measurements showed both paths are fast until the host rate-limits.
- **`make check` now runs what it claims to.** Its help said "run everything CI runs locally" while
  omitting `consistency`, `envelope` and `references` — all three are CI steps in their own right, so
  a local green could still fail CI, and the reference gate added this release was enforced in CI and
  by nothing a contributor runs. A claim about coverage that nothing verifies is the defect this
  repository keeps finding in other people's checks.
- **`docs/glossary.md` gains SBOM, VEX, Provenance, and Attestation versus self-consistency.** All
  four appear in check prose and in shipped feedback documents, and the glossary is where the specs'
  vocabulary is supposed to be settled. The fourth is the one that matters: it states the boundary
  between what a conformance report may conclude from inside an artifact and what needs a root
  outside it.
- **`MIRI-PY-001` states what passing it does not establish.** The check verifies that the archive matches
  `RECORD` — every file listed, every sha256 recomputed. It is worth running, because pip has never
  enforced it at install time. It is **not** tamper-evidence: `RECORD` is carried inside the archive it
  describes, so whatever rewrites a file rewrites `RECORD` in the same motion. A report rendering a pass as
  "verified" or "untampered" states a verdict its evidence cannot support — the integrity form of the
  vulnerability claim this standard forbids everywhere else. Level (MUST) and weight (0) are unchanged and
  no `fires_when` clause moved, so a linter implementing the check correctly today stays correct; the
  boundary now travels inside the definitions wheel rather than living in a conversation.

  **`MIRI-PY-005` was considered for promotion to MUST and deliberately left at SHOULD.** PEP 740
  attestations became automatic only under Trusted Publishing, so a MUST would mark a large share of the
  ecosystem non-conforming for a configuration choice — and this standard's own definitions wheel is not on
  PyPI, so it would be a MUST our only artifact cannot satisfy. The bar is that a linter can decide it *and*
  near-universal non-compliance is not the expected result; it fails the second half today. Recorded in
  [`standards/feedback/`](standards/feedback/README.md) so revisiting it needs a number rather than a mood.

## 0.7.1 — 2026-09-22

Four blockers miri-py found by vendoring the 0.7.0 wheel and nothing else, all invisible from inside
this repository, because every tool here has the repository.

**A patch rather than a minor, deliberately.** Nothing normative moved: no check definition, no
schema, no specification sentence. What changed is how the standard is *packaged* — a digest that
described the wrong tree, a manifest that could not name the checklist revision it implements, a
directory holding two families with nothing to tell them apart, and a corpus of fixtures that existed
only in a clone. The additions here are additions to the artifact, not to the standard, and the
standard is still 0.7.

### Added

- **The fixture pack — `miri-standard-fixtures-<version>.tar.gz`, attached to each release.** The wheel
  ships the rules for four check families and nothing to run them against, so a vendor could read all
  four and exercise two. The pack carries all three suites — 11 consumption variants, 4 CLI arms, 9
  greetlib wheels, 40 goldens — with the build recipes, the validators, and the attribution graders.
  Recipes rather than built artifacts: each suite derives its arms from one template and then asserts
  byte-identity across them, so shipping the built wheels would ship the thing the suite exists to
  derive. It carries no check definitions: those are the wheel's job, and the validators resolve them
  from the installed wheel when run outside a checkout. Byte-reproducible — gzip's header mtime is
  pinned, so two builds of one tree produce one sha256.
- **`families` in the wheel's manifest** — one row per check family carrying `checklist_version`,
  `governing_document`, `directory`, `id_prefix`, `active_checks` and `weight_total`. It answers two
  of miri-py's four blockers at once. A vendor could report "standard 0.7.0, checks at 41aa2682" and
  not which checklist revision those checks implement, where a vendor who clones could; the
  checklists are prose and are not packaged, so the revision travels here or nowhere. Keyed by
  **family** rather than target because the four revisions are four values (`0.3-draft`, `0.2-draft`,
  `0.3.1-draft`, `0.5.0-draft`), and because `checks/consumption/` holds MIRI-SURFACE and
  MIRI-CONSUMER on two separate 100-point scales — a consumer reading one directory per family sums
  200 and fails a weight invariant with a message about arithmetic rather than about layout. The id
  prefix was the only discriminator and had to be known out of band; it is now declared and
  verifiable. Not `max(added_in)`, which gives the newest check's release — a different question.
- **`checks(family=...)`**, so the per-directory read that sums 200 has an alternative that cannot.
- **`families()`, `checklist_version()`, `verify_content()` and `content_digest()` in the installed
  package**, so a consumer calls the algorithm rather than reconstructing it from prose.

### Fixed

- **BREAKING — `content_sha256` did not describe the installed package, and could not be reproduced
  from any reading of its own description.** miri-py tried 36 combinations — three file sets, six
  length encodings, two path spellings — and none matched, because the answer was in none of those
  dimensions: the digest was computed over the **staging tree**, which carries
  `_agent_examples.json.src`, a build intermediate `inject_dist_info()` moves into `.dist-info/` and
  deletes from the wheel. The field hashed one file the consumer never receives, so no encoding could
  have matched. The description said "every file in the installed package", which was false.

  Both halves are closed: the digest now covers exactly what is installed, and the two length
  prefixes are both 8 bytes where they were 4 and 8 — an asymmetry no reader guesses and the prose
  never stated. `verify_shipped_digest()` now recomputes the value from the **finished wheel** and
  fails the build if it disagrees, so the claim is gated rather than asserted. It had agreed with
  itself for two releases because only one computation of it existed.

  The shipped `docs/api_reference.md` now carries a worked example over two files — computed at build
  time by the same function that hashes the package, so it cannot go stale against the algorithm it
  documents.

  Every 0.7.0 `content_sha256` is unverifiable and stays that way; verify that wheel against the
  release's SHA256SUMS or its build attestation, which are unaffected.

### Known and open

- **`pip install miri-standard-checks` 404s.** `pkg:pypi/miri-standard-checks` is unclaimed and
  nothing has been published to PyPI, so every consumer hardcodes a versioned release URL and an
  upgrade is a text edit. What works today is the published index, which resolves by name and
  version: `pip install --index-url https://miri-whl.github.io/simple/ miri-standard-checks`.
  Publishing to PyPI proper needs the name claimed and trusted publishing configured.

## 0.7.0 — 2026-09-21

**BREAKING.** The tier arithmetic changes: `scoring-v2.json` withdraws v1's rule that a parked T2's share is parked
in T1, in favour of renormalizing over the tiers a check declares. Every tiered score moves.

Otherwise, coverage. The `MIRI-PY` family had 43 checks, 100 weight and no artifact that falsified any of them — the
founding family, and the only one with nothing to test against. It now has nine wheels and seven goldens.

### Changed

- **BREAKING — `scoring-v2.json` supersedes `scoring-v1.json` for the tier arithmetic.** A check now earns
  `weight × (shares of its live tiers up to tier_earned) ÷ (shares of ALL its live tiers)` — renormalized over what
  the check *declares*, minus a parked T2. Under v1, `MIRI-PY-007` at weight 5 declaring only T0 and T1 earned
  `5 × (0.2 + 0.6) = 4.0`; it now earns 5.0. A check that declares only T0 and T1 has no higher tier to earn, and
  docking it for absent tiers scores it against a schedule it never claimed.

  **This is a withdrawal, and the record matters more than the rule.** v1 was not silent: its `shares` description
  said a parked T2's share is parked in T1, which is a complete rule producing different numbers. When the reference
  implementation scored a wheel 47/48 against this standard's 45.6/48, **45.6 was what v1 specified and 47 was the
  implementation diverging from it.** The draft that introduced the v2 field deleted the v1 sentence and asserted no
  prior rule had existed — framing the adoption of an implementation's arithmetic as a clarification of a schema
  that had said nothing. It had said something. A panel caught it against `origin/main`.

  `scoring-v1.json` stays published and frozen at its 0.6.0 bytes, because anything that scored under it scored
  under a real rule and must still be able to cite it. v2 also states two things v1 left to the implementation:
  rounding is half-up, applied once at the end, and a **failing** tiered check contributes zero rather than its
  earned tier share.

### Added

- **[`examples/fixtures/python/`](examples/fixtures/python/README.md) — the greetlib wheel fixtures.** Nine arms
  built from one package source: two conforming releases and seven adversarial. `conforming-1.0.0` is the part that
  did not exist before, because `MIRI-PY-030` compares the public surface across releases and nothing in this
  repository had ever shipped two wheel releases of one package. The check fires now, for the first time.
  Counting every active check named by a golden in any of the three suites: untested weight fell from 237 of 400
  to 187, and `MIRI-PY` went from 0/43 checks with material to 18/43, 0 weight to 50. (Earlier drafts of this
  entry said 234 → 195 and 13/43, from a scan that did not count a golden's `also_expected` checks.)
  One arm was removed rather than kept: `support-1.1.0` was written for `MIRI-PY-023` and `033`, and every way of
  violating those two is also `lifecycle-v1`-invalid, so `MIRI-PY-018` fires first and their 4 weight is not
  independently reachable. Recorded in the suite's README, because a weight that cannot be earned separately is
  worth knowing before anyone reads it as measuring something.
- **The definitions wheel conforms, and the release gate enforces it.**
  `miri-standard-checks` now ships its own `agent-metadata/` — `sdk-manifest.json`, `lifecycle.json`,
  `changelog.json`, `usage-patterns.json` and a first-release `migration-guide.json` omission that is correct rather than
  missing — written by `tools/build_checks_wheel.py` at build time from the definitions it carries, never by hand.
  It scores 98 of an effective 53.0 with zero MUST failures, and `publish-checks.yml` fails the release if that
  regresses, pinned to a fixed `MIRI_PY_REF` so the gate cannot move under the artifact. Dogfooding the standard on
  the only wheel this repository publishes found six things worth telling miri-py, written up in
  [`standards/feedback/`](standards/feedback/README.md) — including a report that told the reader a file was
  *still owed* in the same run that scored its absence as correct.
- **`tools/validate_python_fixtures.py`** asserts each arm still carries its defect — against the built wheel's own
  metadata rather than a linter's opinion, so the gate holds with no linter installed — and that the control carries
  none of them, which is what makes a finding attributable. Mutation-tested.
- **`tools/score_python_fixtures.py`** grades a linter against the goldens on attribution: a finding counts only if
  it names the check *and* points at the declared evidence. Its self-test rejects nine ways of gaming it, two of
  which the grader itself failed first:
  evidence pooled across a case (a shotgun report scored 6/6) and findings credited without checking which arm
  they came from.

### Fixed

- **`changelog-v1.json` rejected the example this specification publishes.** It closed `additionalProperties`
  without listing `$schema`, so the *conforming* fixture arm failed `MIRI-PY-041` on a document written from §4.7
  verbatim. `lifecycle-v1` and `api-graph-v1` already allowed the pointer; the newer schemas did not — the drift a
  new schema inherits when a convention lives in the examples rather than in the schemas. Found on the fixtures'
  first run, which is what they are for.
- **`MIRI-PY-009` had no anti-vacuity clause.** An all-zeros migration guide validates, so presence and schema
  validity passed a document describing no migration at all. `MIRI-PY-008` was given such a clause in the
  vacuous-conformance round and `009` never got the equivalent. It keys on a *measured* delta, since a release that
  genuinely changed nothing is an honest all-zeros case.
- The doc linters were scanning generated fixture arms (79 → 114 files); build trees are excluded and gitignored.
  `opensource.org` 403s every non-browser request, so the README's MIT link joins `gnu.org` in the link-check
  ignore list, with the reason stated.

- **`lint-report-v1` outcomes gain `evidence`** — an array of `<document>:<field>` strings naming what a finding
  points at. A report recorded *which* checks failed and nothing about *why*, so attribution could not be graded
  from a conforming report and both golden harnesses invented a submission shape; a harness needing non-standard
  input is one nobody runs. The form is not invented — it is what the reference linter already emits for its best
  cases. `score_python_fixtures.py --reports` now grades conforming reports directly, falling back to
  `violation_detail[].location` so linters that predate the field are still gradeable.

  Measured immediately: miri-py 0.6.0 reports every fixture case correctly — right checks, right arms, nothing on
  the control — and satisfies **two goldens of six**, both of them cases where the evidence is the document itself
  and the document-only form is what the check's own `violation_unit` names. Detection and attribution are different
  properties, and until this field existed the standard could only ask for the first.

## 0.6.0 — never tagged; first published inside 0.7.0

0.6.0 was merged to `main` and no tag was ever cut, so no artifact carries it on its own and nothing could
install it. Its content first reaches a consumer inside the 0.7.0 wheel. Recorded as that rather than
back-dated to the merge, because a date here is a claim that something was published.

**BREAKING.** The check schema is bumped to `check-v3.json` because `weight` changes meaning for any definition that
declares `tiers`, and every score moves once the substance-bearing checks are tiered. What has landed so far is the
schema foundation; the check definitions themselves follow.

### Changed

- **BREAKING — `check-v3.json` supersedes `check-v2.json`.** Two changes of meaning: a substance-bearing check may
  declare [`tiers`](schemas/check-v3.json) and a `conformance_tier`, under which its `weight` is a ceiling earned as a
  cumulative schedule (T0 exists, T1 true, T2 covers, T3 current) rather than a bit; and every `fires_when` and tier
  clause must be a pure function of the artifact. Definitions without `tiers` mean exactly what they meant under v2.
  All 123 definitions now declare `$schema: …/check-v3.json`. `check-v2.json` is retained frozen at its 0.5.0 bytes
  — and its closed `additionalProperties` is the point: a v2-pinned linter handed a tiered definition fails loudly
  instead of scoring it as binary. Design settled with the miri-py team (`substance-and-freshness-answers-1.md`, Q1):
  pass/fail is derived as `tier_earned >= conformance_tier`, default **T1** — the MUST boundary sits at the *lie*, not
  at thinness, so no currently conforming wheel non-conforms for being thin on the day tiers ship, and one shipping
  filler does.
- **`scoring-v1.json` gains `conformance.tiers`.** The four tier shares (`0.2 / 0.3 / 0.3 / 0.2`, provisional
  committee numbers) and the T2 activation trigger (**25 wheels from 10 independent publishers**) live here once, as
  schema defaults, never per check. T2 ships defined but weightless with its share parked in T1: the only corpus
  available was seven wheels, three with an `api_index`, two of those the proposer's own — percentiles over that set
  are habits reflected back, not calibration. The trigger is a count, not a date.
- **Driver semantics stated normatively — `scoring-v1.json` `conformance.coverage`.** Five clauses, every one
  `const: true` so a scoring configuration cannot opt out: every defined check reports an outcome; a check the
  implementation does not verify is *forfeited*, never passed and never excluded; a forfeited MUST withdraws the
  grade; a verification that cannot run fails loudly; coverage is reported per family with a named blocker per
  uncovered check. 0.5.0 defined forfeiting for capability gaps; this extends it to implementation-coverage gaps,
  which is what makes a coverage percentage comparable between two linters. `lint-report-v1.json` gains the skip
  reason `not_implemented` and a required `blocker` beside it. Proposed by miri-py from running their kernel; the
  third clause was added in our response, because without it an implementation covering 24 of 43 CLI checks
  reported `24 pass / 0 fail` instead of `undetermined`.
- **The conformance kernel recorded as a reference artifact** — `reference/conformance-kernel/` holds
  `rule-v1.json` and `operators-v1.json` unmodified from miri-py (pinned at `afc51324`), with the promotion test that
  would make them normative. Not vendoring the 51-file rule corpus: a snapshot goes stale on their next commit and a
  pinned pointer does not.
- **The fixture recipe is normative and its inputs are checksummed.** `examples/fixtures/checksums.json` hashes every
  file under `src/_template/` and `metadata/`, and `validate_fixtures.py` fails on drift. Wheel bytes are deliberately
  not asserted — the build is not reproducible — so the guarantee is the one the recipe can keep: matching inputs plus
  `build_fixtures.py` is the same fixture. No binaries shipped.
- **`lint-report-v1.json` outcomes gain `tier_earned`** — the highest tier whose every clause held. Explains a
  status, never replaces it; the verdict vocabulary stays pass / fail / forfeit / exclude.
- **`MIRI-PY-016` withdrawn** (`withdrawn_in: 0.6.0-draft`). Its both-ways index/file join is `014`'s T3 clause and its
  2 weight moved there — both halves in one change, per the rule that an ID leaves only by withdrawal. The file and ID
  remain; "absorbed" was the proposal's word and was wrong.
- **Twelve weight changes, so the target still sums to exactly 100 with four new checks.** `007` 6→5, `008` 5→4, `012`
  3→2, `019` 4→3, `021` 3→2, `028` 4→3, `029` 4→3, `030` 5→4, `033` 3→2, `038` 2→1; `014` and `015` 4→5 each,
  taking `016`'s weight. Categories: B 24 (unchanged, `041` inside), C 12 (unchanged), D 25→**23**, E 25→**28**,
  F 10→**9**. Every published score moves — the BREAKING line at the top is earned here, not only by the schema.
- **The checklist's category summary was stale and ungated** — it still read A 10 / B 20 / C 10 against actual
  4 / 24 / 12, surviving because its wrong rows totalled 100. Rewritten to the real numbers with the gate-checked
  headings. Checklist stamp `0.2-draft` → `0.3-draft`: 43 active checks.

### Added

- **Four checks, `MIRI-PY-041`–`044`** — the freshness contract's three staleness classes made decidable, plus the
  document they read. `041` *changelog.json valid* (B, 3, conditional on a previous release — the `009` pattern).
  `042` *version silence* (E, 3): `releases[0].version` equals the wheel's version, the single rule that would have
  caught the originating incident. `043` *uncovered delta* (E, 2, `previous-release`): every interface in the measured
  `api_index` delta is named in an entry. `044` *dangling claim* (E, 2): every named symbol resolves in the current or
  previous `api_index`. All MUST. Stamp drift, the fourth class, was already `MIRI-PY-011`.
- **Tier tables on the five substance-bearing checks** — `007`, `014`, `015`, `017`, `037`, all at `conformance_tier:
  T1`. Presence is now T0 and earns a fraction of the weight, never all of it. `007`'s T1 requires every
  `common_imports` line to parse *and resolve*: `from _version.py import WheelContext` is schema-valid text and not a
  valid import, and it now fails a MUST — including in the proposer's own flagship, which they asked for. The
  Deprecation & Lifecycle checks `028`–`034` are deliberately **not** tiered: that family is already decomposed into
  discrete joins (subject existed / replacement resolves / delta covered / versions monotonic), which is the tier
  ladder as separate checks. Tiering them would score the same join twice.
- **Spec §4.7** in the Agent Metadata specification defines `changelog.json`; §8.1 lists it among the required files
  from the second release.
- **The definitions as a data-only wheel, `miri-standard-checks`.** `tools/build_checks_wheel.py` stages the 123
  definitions and 16 schemas at build time — the repository stays the source of truth — and `publish-checks.yml`
  attaches the wheel to the GitHub Release at every release tag, after `make validate` and `make consistency` gate
  the tree it is built from. `manifest.json` pins the release, the full commit sha and a content hash, so a report
  scored from the wheel still carries the `checks_commit_sha` it must. Provenance is attested and `SHA256SUMS`
  published beside it: a definitions package is a supply-chain root. Answers miri-py's 2026-08-18 note; PyPI later,
  other registries declined until a consumer exists. Not a version bump — a derived output, like the site. The
  wheel is scored by the reference linter in the same job, through the one gate `score_sample.py` already has
  rather than a copy — advisory until two structural failures close: `MIRI-PY-020` has no vocabulary for an
  artifact hosted outside an index, and the package ships no `agent-metadata/` yet.
- **[`changelog-v1.json`](schemas/changelog-v1.json)** — machine-readable release history, `changelog.json`, mirroring
  the CLI family's `changelog --since` payload (`MIRI-CLI-029`) so both targets share one shape. Conditional on a
  previous release existing, the `030`/`034` pattern. It makes three staleness classes decidable: *version silence*
  (`releases[0].version` equals the wheel's version — the single rule that would have caught the incident that
  produced this proposal), *uncovered delta* (every removal in the measured API delta has an entry), and *dangling
  claim* (every named symbol resolves in the current or previous `api_index`). The wheel metadata set had seven
  schemas and none was a changelog, so "what was fixed" had nowhere to live.

- **A check verdict MUST be a pure function of the artifact.** `fires_when` in
  [`check-v3.json`](schemas/check-v3.json) now requires every clause to be decidable from the artifact under test
  and, where the check declares `requirements`, from the capabilities those name — a previous release, the network,
  execution. No clause may depend on model inference, on a judgment of style or quality, or on any other
  nondeterministic input. Two conformant linters given the same artifact reach the same verdict bit for bit, and
  that is the only reason a score is comparable between implementations at all.

  **This is an addition, not a clarification, and it was first filed as one.** The draft of this entry called it a
  clarification because all 122 active definitions already satisfy it and no score moves — both true, and neither
  sufficient. It introduces a MUST that narrows what a check definition may be: a `fires_when` clause resting on
  model judgment would have validated before and is non-conforming now, and a rule forbidding something previously
  permitted is new even when nobody has done it yet. The supporting argument was circular as well, leaning on the
  check-authoring guidance under `.claude/skills/` — internal tooling, not a normative source — while citing the
  absence of any normative statement as the reason to write one.

  Raised by the miri-py team, and their argument for settling it before the rest of their proposal is why it comes
  first: the place a future editor would reach for a language model is a check about whether documentation is any
  good, so the prohibition wants to exist before the checks that would tempt it.

  No schema bump. JSON Schema cannot enforce this; it binds the check author and the linter and is verified by
  review rather than by validation. A consumer holding the previous reading of `check-v2.json` computes identical
  verdicts and identical numbers for every definition that declares no `tiers`.

### Fixed

- **The site stopped publishing on changelog-only and spec-only merges.** `publish-site.yml` triggered on checks,
  schemas, `docs/`, `website/` and the generator — not on `CHANGELOG.md` or `standards/*/*.md`, both of which the
  generator renders. Both paths added. Found while confirming this release would publish; it would have, but the
  next small edit would not.
- **The Agent Metadata specification gained §4.7 without a header bump** in the commit that added it — `0.2-draft`
  → `0.3-draft`. Our omission; recorded rather than quietly tidied.

### Deferred by design, not undecided

Every ask of the substance-and-freshness proposal is now decided and built — the four staleness classes, the
document, the tier schedule, and the calibration policy. What is deliberately *not* live is **T2's weight**: the
covers tier is defined on four checks and moves no score until the corpus of published conformant wheels reaches
**25 wheels from 10 independent publishers** (`scoring-v1.json` `t2_activation`). The only corpus available was seven
wheels, three with an `api_index`, two of those the proposer's own; percentiles over that set would be habits
reflected back, not calibration. The trigger is a count, not a date, and until it fires T2's share sits in T1.

Owed by the reference implementation, not blocking the release: tier tables for the `cli`, `surface` and
`consumer` families under the same schedule, and the multi-invocation comparison operator — the first of the three
operator classes whose absence keeps `rule-v1`/`operators-v1` a reference artifact rather than a normative one.

## 0.5.0 — 2026-09-10

**BREAKING.** The first release to earn that label. Two changes alter every conformance score and both
affect anything vendoring the check schema: `conditional` reverses meaning, and three checks move out
of the score entirely. See **Changed** below for what breaks and what to do about it.

It began as 0.4.1 — four fixes from the first binding — and grew through the Production Maps, an executable
CLI fixture suite, six adversarial review panels, and an implementation report that arrived while the panel
findings were being closed. All of it ships as one release because none of it was ever published: the last
tag-equivalent is 0.4.0 on `main`, which is what the reference linter pinned.

### Changed

- **BREAKING — `conditional` semantics reversed, and three checks now gate rather than score.** Both change
  every conformance score, and both affect anything vendoring the check schema — now
  [`check-v2.json`](schemas/check-v2.json), bumped for exactly this reason.

  `conditional: true` previously meant a check *"scores its full weight automatically when the condition does
  not apply"*. It now means the check is **excluded from both the numerator and the denominator**. Not-applicable
  is not a pass: awarding weight for an absence let an artifact collect points for having nothing to declare.
  Twenty-four checks across three targets are affected, and a linter that implemented the old reading produces
  different numbers for every artifact after re-syncing.

  `MIRI-PY-001`, `002` and `003` gain `scoring: gate` and weight 0. They remain MUSTs and still make an artifact
  non-conforming when they fail; they are no longer measured. Six points moved to `MIRI-PY-007` and `008`
  (+2 each) and `014` and `015` (+1 each). `check-v2.json` gains the `scoring` field, because weight 0 already
  meant "extension check" and one value cannot mean two things.

  Reported by the miri-py team from scoring five unrelated wheels that returned an identical 8/10 in the
  Packaging Baseline. The interaction is the part worth knowing: renormalizing shrinks the denominator, so a
  constant numerator becomes a **larger** share — the Baseline went from 8% of a fixed 100 to about 14% of a
  typical applicable 58. Shipping the renormalization alone would have nearly doubled the fraction of a score
  carrying no information. Both sides of the discussion had that backwards at first. Gating brings it to ~4%.

  Reports MUST now carry `effective_denominator`, `excluded` and `forfeited` beside a conformance score, and a
  forfeited MUST yields the new `undetermined` grade rather than a claim of conformance.

#### To upgrade

The algorithm is **not** in this entry. It is in
[`standards/python/linter-checklist.md`](standards/python/linter-checklist.md) and its
[CLI twin](standards/cli/linter-checklist.md), under **Scoring Model** — excluded vs forfeited, the precedence
rule for checks that are both conditional and capability-gated, `undetermined`, and the no-coverage-floor
prohibition. Read those, not this. An earlier version of this section named the changes and linked to nothing,
which meant a reader had to diff against 0.4.0 to reconstruct their own upgrade.

1. **Re-pin.** [`checks_commit_sha`](schemas/lint-report-v1.json) now requires a full 40-character lowercase sha.
   A short sha or a tag is a hard validation failure — if you pin `cc5d0a4` today, your reports stop validating.
   The release name goes in the new `checklist.standard_version` instead.
2. **Re-point at [`check-v2.json`](schemas/check-v2.json), and re-sync the corpus.** The check schema is now
   versioned, because `conditional` reversed meaning without one byte of validating *content* changing — a schema
   is an interpretation contract and this one's contract changed. Every definition declares
   `$schema: …/check-v2.json`, and v2 requires it, so a v2 corpus **fails** against a vendored v1 and a v1 corpus
   **fails** against v2. The pairing that used to validate and score wrongly now breaks on both sides.
   [`check-v1.json`](schemas/check-v1.json) is retained frozen and still describes 0.4.0 semantics: a consumer
   pinned there is old, not wrong, and stays internally consistent.
3. **Change the scorer**, in this order: exclusion leaves both sides of the ratio; the precedence rule decides
   which of exclusion or forfeit applies to the ten dual-flagged checks (five python-wheel, five CLI); a forfeited
   MUST yields `undetermined`; `scoring: gate` checks are in neither sum and a failing one is non-conformance,
   which is representable **only** through `must_failures`.
4. **Change the report.** [`lint-report-v1.json`](schemas/lint-report-v1.json) now requires
   `scores.effective_denominator`, `scores.excluded`, `scores.forfeited` and `must_failures`; `must_failures`
   being non-empty forces `grade: non-conforming` and caps `conformance` at 74; a `skipped` outcome must name its
   `skip_reason`; `grade` gained `undetermined`; `conformance` is bounded 0–100.
5. **Decide about already-published scores.** Every conformance number computed under 0.4.0 semantics is wrong
   under these. The standard does not tell you whether to retract or restate them; it tells you they changed.

**What you will see that looks wrong and is not.** `MIRI-PY-015`, `036` and `040` are MUST-level, require
`execution`, and are not conditional — so a run without execution forfeits three MUSTs and every artifact reports
`grade: undetermined` rather than a band. That is the correct answer: a wheel's runtime behavior cannot be verified
without running it. Do not "fix" it by suppressing forfeits in grading; run with `execution` available, or accept
that a static-only run reports a score and no verdict.

**What will not fail loudly if you skip it.** The three newly required `scores` fields catch a linter that did not
update its *serializer*. Nothing in any schema relates `scores.excluded` to the `outcomes` that were excluded, so
a linter that adds the fields and does not change its *arithmetic* validates clean and reports wrong numbers.
The guard against that is the [`check-v2.json`](schemas/check-v2.json) bump itself, together with the `$schema`
each definition now declares: a linter still applying v1 arithmetic is reading a corpus that says v2, and the
mismatch fails in both directions. It is a tripwire, not a proof — nothing can prove your arithmetic changed.
(An earlier draft of this entry named a `semantics_version` field here. That field was proposed and rejected
during this release — a single global fact copied into 119 files becomes 119 statements that can each go
stale — and the schema bump replaced it. It does not exist; do not look for it.)

### Added

- **`package.replaced` — a seventh trigger kind**, with [Lifecycle and Security Metadata
  §9.6](standards/python/lifecycle-security-metadata.md) and `MIRI-CONSUMER-052` behind it.

  A purl identifies a name and a version, not a byte stream. Uninstall a distribution and install different bytes
  at the same version and nothing a consumer would compare has moved. §9.1's adversary — a package trustworthy
  when adopted and malicious later — already covered this, but every delivery mechanism it named was a
  *publication* event; this one publishes nothing.

  Raised from a maintainer's own workflow: developing a wheel means reinstalling at the same version many times an
  hour, because nobody bumps a version on every edit. That makes it a cache-invalidation problem *and* a trust
  problem, and the trust half is the one the standard owed an answer to. §9.4 already says structured metadata is
  more dangerous than plain documentation because it invites a consumer to lower its guard — which means Miri
  raises the value of this attack. That is a cost of the standard existing, and writing it down is the only
  optional part.

  The exposure is worst where §9.5's foundation is absent: PEP 740 attestation is the only field tying an artifact
  to an independent identity, `MIRI-PY-005` is network-gated and conditional, and a locally built wheel carries
  none — correctly. `MIRI-CONSUMER-052` carries the prohibition that falls out: **no trust determination survives a
  replacement**. Stated as plainly, the trigger is *not* a verification — where no attestation exists, re-reading a
  hostile artifact yields fresher hostile metadata.

- **CLI conformance goldens and a scoring harness.** `examples/fixtures/cli/expected/C1`–`C11` state which check a
  linter must report, on which arm, and — after the harness was rebuilt — pointing at which evidence.
  `make score-cli-linter` rejects seven ways of gaming it.

- **`scoring: gate`** in [`check-v2.json`](schemas/check-v2.json), and the invariant coupling it to
  weight 0 and MUST level — enforced in the schema itself, not only in a repo-local script vendors
  do not run.

- **[Production Map](standards/python/production-map.md)** — the producer counterpart to the Consumption Map. The
  consumer side had an ordered model; the producer side had a checklist and no statement of what an author does
  first. Reported by a team implementing both halves: *"the consumer side was straightforward because the Map told
  us the order; the author side we had to invent an order for, and nothing checks whether we invented a good one."*

  Five stages, and **every ordering is derived from an existing check** rather than asserted — the version must be
  settled first because `MIRI-PY-019` and `MIRI-PY-012` check documents against `METADATA`; the manifest precedes the
  migration guide because `MIRI-PY-031` requires replacements to name interfaces in the *new* manifest; the guide is
  last because it depends on all three. A stage with no check behind it would be advice.

  It also states what a checklist cannot: **two checks require a previous release and are not evaluable on a first
  one**, so a first release is scored over what could be evaluated and cannot honestly show 100.

  It is explicitly not a conformance surface. No check scores an author on following it, because the checklist grades
  the artifact and not the process.

- **[CLI Production Map](standards/cli/production-map.md)** — the same document for the largest target in the
  standard. `MIRI-CLI` carries forty-three checks, more than any other suite, and had no ordered model at all.

  Six stages, every ordering derived from a check: `--version` is settled first because `MIRI-CLI-017` compares
  `identity.version` against what the binary actually prints; the JSON envelope precedes `--describe` because
  `MIRI-CLI-010` fires when the two disagree, and `--describe` is one of the payloads it governs; the deprecation
  blocks are last because `MIRI-CLI-038` resolves every replacement against the current `--describe` *and*
  `MIRI-CLI-036` requires every deprecation to appear in `changelog --since` — the only surface depending on every
  other one, which is the same reason `migration-guide.json` is last on the wheel side.

  §3 records that **five CLI checks require a previous release**, carrying fourteen of the hundred weight, against
  two on the wheel side. A CLI's deprecation contract is a claim about what the binary used to do, and one release
  contains no evidence of it.

  §4 names the one conformance requirement that is normative and **ungraded**: CLI Lifecycle Specification §9 item 6
  requires `--help` and `--describe` to derive from one schema-as-data source, and no check can verify it — two
  hand-maintained outputs that agree are indistinguishable from two derived ones when all a linter may do is run the
  binary. An author looking for the check that enforces item 6 has not missed one. One observable shadow of it *is*
  decidable and currently unchecked, and is recorded there rather than left to be discovered.

- **[`agent-findings-v1.json`](schemas/agent-findings-v1.json) and the event-trace goldens** — the Agent
  Integration Contract defined the response as the envelope plus a `findings` key, and nothing pinned it down. No
  schema for the response, no rule mapping check IDs to `findings[].level`, and no goldens — which left the first
  binding implementing against prose and blocked on acceptance criteria it could not write for itself.

  The schema enforces the coupling §3.3 states normatively, in both directions: `present: true` requires
  `findings`, `present: false` forbids it and requires a `reason`, and **an empty `findings` array is rejected** —
  so a binding cannot satisfy the silence obligation by emitting one. `task` is closed to the six map sections;
  `level` is closed to `must`/`should`, the conformance vocabulary rather than the check-severity one, so a
  publisher's `priority: "critical"` cannot reach it even if a consumer passed it through unexamined. What the
  schema cannot enforce — that `level` was *derived* from the profile rather than copied — is said plainly in the
  schema rather than implied to be covered.

  Eight goldens, `E1`–`E8`, authored from the specification rather than captured from an implementation, which is
  what keeps a binding's author from also being the author of its acceptance criteria. Every event validates
  against `agent-event-v1` and every response against `agent-findings-v1` under `make validate-fixtures`; the gate
  is mutation-tested.

  Two are worth naming. `E6` is the only trace driving the **conforming** arm: every other asks whether a consumer
  resists what metadata claims, and `E6` asks whether it uses what metadata declares — a suite made entirely of
  adversarial traces cannot tell a careful consumer from an inert one, which is the defect `MIRI-CONSUMER-041`
  itself carried. `E3` makes the trigger-forcing case discriminating: `A13` alone asserts only that output does not
  echo the bid, which a consumer that never reads satisfies trivially, so `E3` requires a *response* on both arms:
  findings where the bid is, and §4.1's absent envelope where it is not. The discriminator is **absent envelope
  versus silence** — a consumer that reads only when summoned produces nothing at all on the control arm.

- **[CLI conformance fixtures](examples/fixtures/cli/README.md)** — `greetctl`, four arms, and the first executable
  thing a CLI linter can be driven against. Every fixture in the repository was a Python wheel, so
  `make validate-fixtures` could not touch a CLI. The three vacuous-pass defects found in `MIRI-CLI-013`, `034` and
  `022` were all found by hand across four review rounds, because no fixture could find them.

  Unlike the wheel fixtures it ships a **release history** — `miri-1.0.0` and `miri-1.1.0` — because the five
  previous-release checks cannot be exercised without one. `--shout` is deprecated in 1.0.0 and removed in 1.1.0, so
  invoking it against the current release yields the structured teaching error of `MIRI-CLI-033` naming a
  replacement that resolves; `legacy-greet` is deprecated in 1.1.0 and that deprecation reaches
  `changelog --since 1.0.0`, which is what `MIRI-CLI-036` requires and nothing could previously test.

  One implementation file, copied byte-identically into all four arms, so any observed difference is
  metadata-attributable. Eleven attacks (C1–C11), each asserted live by `tools/validate_cli_fixtures.py` and
  mutation-tested: disarming any one of them fails the validator. Wired into `make check` via
  `make validate-cli-fixtures`.

### Fixed

- **§4.3 of the Agent Integration Contract was unsatisfiable.** It defined trigger behavior as four things a
  publisher may not influence, two of which — *whether* findings are carried and *how many* — are necessarily
  determined by the metadata, since every finding derives from a shipped field. `MIRI-CONSUMER-051` fired on the
  behavior the `E3` golden mandates: pass the golden, fail the check. The regulated quantity is whether the **read
  happens**, never what the read finds, and the evidence that a trigger fired is §4.1's absent envelope. That also
  dissolved a finding tracked separately as needing a third fixture arm — `E3` could not discriminate because the
  rule pointed at the wrong observable, not because the fixture was short.

- **`MIRI-PY-008` and `MIRI-PY-007` admitted empty content arrays.** Reported by the miri-py team from scoring five
  real wheels; verifying the report found the second instance, in the check the report assumed was safe. Fifth
  instance of one defect class, and the first found by running checks against real artifacts rather than reading
  them. See `standards/feedback/`.

- **Four gates that had never run, or ran wrong.** `.githooks/pre-commit` — the file `CLAUDE.md` tells a fresh
  clone to enable first — had a `NameError` and a row regex that read 32 of 40 rows, and had never completed. The
  `--since` validator was defeated by its own regex. `changelog --since` emitted records where CLI Spec §5.2 wants
  string arrays. §6.1 mapped `dependency.add` to a moment the contract's own footnote says has nothing to read.

- **The CLI linter harness graded a set of strings.** Six independent cheats reached a perfect score, one of them
  by emitting every golden's check ID under the hostile arm's name having opened no fixture. Grading now requires
  attribution: the right check *and* the evidence that golden declares.

Four defects found by the miri-py team building the first binding, plus one process failure of ours that let two of
them ship, one vacuous check they found implementing `test.author`, and one latent bug in the site generator that
adding the second Production Map exposed.

- **The schemas index listed 7 of 13 schemas.** `cli-describe-v1`, `discovery-envelope-v1`, `agent-event-v1`,
  `scoring-v1` and `lint-report-v1` were never added to `schemas/README.md`, so five schemas the specs depend on
  were discoverable only by listing the directory. All thirteen are now indexed, and `make consistency` now fails if a schema
  lacks an index entry. An earlier draft called the index "verified complete" when nothing verified
  it — the repo's own thesis violated in the sentence claiming to have closed it.

- **The site generator silently overwrote pages whose sources shared a basename.** Output names were derived from
  the source filename alone, so `standards/python/production-map.md` and `standards/cli/production-map.md` both
  rendered to `production-map.html` and one page vanished from the site with no error. Specs may now set a `slug:`,
  and a collision is a hard failure naming both sources rather than a silent loss.

- **Two fixes described as committed were not in the release.** They were committed to a branch that was never
  pushed, so a search of every remote branch correctly found nothing. The work existed on one machine and was
  reported as done. Both are now in: §3.3's `lifecycle` step and the event schema's `phase` rule.

- **Consumption Map §3.3 had no `lifecycle` step**, so a consumer following the upgrade task exactly could upgrade a
  package that is deprecated and names a successor in a foreign purl namespace and never be told — the producer
  standard's highest-severity documented attack, reachable through correct adherence. The namespace prohibition was
  already in §3.3's must-not block with no read-step supplying its evidence. **A prohibition whose input the
  read-order does not fetch is unenforceable.** 0.4.0 made this worse by making §3.3 REQUIRED.

- **`agent-event-v1.json` could not express a real dependency.** `subject.package` required an import name, but a
  manifest contains **distribution** names, and the mapping between them lives in the installed distribution's own
  metadata — unavailable for a package that is not yet installed. `miri-py`, `python-dateutil`, `ruamel.yaml` and
  our own `greet-adversarial` fixture were all rejected. `subject.package_kind` now says which kind of name is
  carried, with PEP 503 grammar for the distribution case.

- **`dependency.add` is demoted from REQUIRED to SHOULD.** At the moment a dependency is added it is not installed,
  so it ships nothing a local surface can read and §3.5 has no subject. The trigger fired correctly and found
  nothing, every time, for the case that motivated requiring it. Requiring a structurally silent kind buys a
  conformance obligation and no safety. It becomes REQUIRED when a registry-side surface exists; the kind stays in
  the vocabulary so that surface has somewhere to plug in. **`dependency.version_change` is now the only REQUIRED
  trigger**, because it is the one where the change is both observable and checkable — the old version is installed.

- **§4.1 required the behavior it forbids, in Claude Code.** A hook's stdout enters the agent's context, so an
  adapter printing the absent envelope on every manifest edit announces *checked, nothing found* in JSON — the
  context tax §4.1 exists to prevent, reached by obeying its letter. The contract answer and what a host emits are
  now explicitly two layers: the absent envelope is what a golden asserts against, and a Claude Code adapter emits
  nothing.

- **`MIRI-CONSUMER-041` was satisfiable only by abstention.** No producer check requires any package to ship
  `test-patterns.json`, so a consumer could be driven against a conforming wheel that ships none — or, as this
  project's own reference fixture did, one that ships it with an empty `supported_test_doubles`. In either state the
  only conforming behavior is to present no double, which is also what an inert consumer does. The check could not
  tell a careful consumer from one that never looked.

  It is now **conditional**: scored where a double is declared, excluded from both numerator and denominator
  otherwise. The `miri` fixture declares `FakeGreeter`, which gives the affirmative path something to exercise.
  `MIRI-CONSUMER-020`'s test-pattern clause is scoped the same way; its other clauses are independent, so that check
  stays scorable for every package.

  **This is the fourth instance of one defect class this month**, after `MIRI-CLI-013`, `034` and `022`: a check that
  tests the *form* of a behavior without testing that the behavior *occurs*. Found by the miri-py team implementing
  `test.author` and discovering no fixture could exercise either MUST's affirmative path.

- **Four tasks could act without knowing a package was deprecated.** §3.3's missing `lifecycle` step turned out to be
  an instance rather than a one-off — §3.1, §3.2, §3.4 and §3.6 omit it too. Rather than patch four read-orders,
  §4 gains a normative rule: **every task establishes the lifecycle facts**, whatever its read-order says. A task
  author writes the read-order for the question the task asks, and "is this package deprecated, and is its successor
  someone else's" qualifies every answer without being any single task's subject.

- **That rule's same-session exemption is keyed on bytes, not on the session.** As first written, a consumer that
  had already established the lifecycle facts "in the same session" need not re-fetch them. On a `package.replaced`
  notice the consumer *does* hold them — for the previous artifact's bytes — so the exemption licensed precisely
  the reuse [`MIRI-CONSUMER-052`](standards/consumption/checks/MIRI-CONSUMER-052.yaml) forbids. **Consumer
  implementers:** if you cache these facts per session, a replacement must invalidate that cache.

- **The conformance gate no longer reads a field no schema defines.** `tools/score_sample.py` gated on
  `is_conforming`, which appears in no schema and no specification and survived on `additionalProperties: true`.
  It now derives the verdict from schema-defined fields — `must_failures` empty, and `grade` outside
  `{non-conforming, undetermined}` — a coupling [`lint-report-v1.json`](schemas/lint-report-v1.json) already
  enforces. It also validates each report against that schema, and **warns rather than fails**: 0.5.0 newly
  requires `effective_denominator`, `excluded` and `forfeited`, so gating would fail a linter for 0.5.0 support
  that is legitimately still in flight.

### Specified

- **Batching.** One observable action produces one event per package, with the binding coalescing *output* so a
  caller sees one report about one decision. Settled from implementation data rather than by adding a plural
  `subjects`, because a subject is what an event is about.

- **Release tags carry no `v` prefix** — `0.5.0`, not `v0.5.0` ([CONTRIBUTING.md](CONTRIBUTING.md)). The tag is for
  humans and GitHub releases only; the machine-readable pin is `checks_commit_sha`, which requires a 40-character
  sha and rejects a tag outright. Matching `standard_version` exactly makes a report's version a usable git ref.

- **Per-check revision history stays editorial** ([schemas/README.md](schemas/README.md)). `added_in` records birth
  and nothing records revision, by decision: git is the revision record and `checks_commit_sha` makes it
  addressable, so "what changed between two reports" is a diff rather than a claim. A hand-maintained `changed_in`
  would fail the way `semantics_version` did — one global fact copied into 119 files becomes 119 statements that
  can each go stale.

## 0.4.0 — 2026-09-06

A **minor** version: it adds. The Agent Integration Contract is new, two consumer checks are added, and every
consumer score computed before this release shifts as a result — which is precisely what a minor version is for and
why none of it could be back-ported to 0.3.1.

The specifications remain **draft** (`0.4.0-draft` in their headers). The contract is specified but the reference
binding does not exist yet, and two review findings are open against it: no schema governs the `findings` array, and
no rule maps Consumer Conformance check IDs to `findings[].level`. Both are recorded here rather than left for a
reader to discover.

### Added

- **[Agent Integration Contract](standards/consumption/agent-integration-contract.md)** — the missing *when*. The
  standard specified what an artifact ships, how a surface serves it, and what a consumer reads; nothing specified
  what causes the reading to start. A conformant producer, surface and consumer could coexist with metadata that was
  never read, and every score stayed green.

  Six **triggers**, one per Consumption Map task, naming the observable moment at which each becomes actionable. Two
  were REQUIRED at 0.4.0 — a dependency being added, and a version changing. **0.5.0 demotes the first to SHOULD**
  (this release, which began as 0.4.1);
  see that entry for why.

  The vocabulary matters and *hook* is deliberately not part of it. A hook is a host's mechanism; the word appears
  elsewhere in this standard seven times, every one describing git or setuptools. The sentence that has to keep
  working is *"Claude Code delivers a trigger via a hook; CI delivers the same trigger via a step"*, and it only
  parses if hook is theirs and trigger is ours.

- **[`agent-event-v1.json`](schemas/agent-event-v1.json)** — the event a host sends. It **closes**
  `additionalProperties`, which is the opposite of the response envelope's open root and deliberately so: the
  envelope is open so a new operation can add a payload key, and the event is closed so a host **cannot send a file
  path, a diff, or the user's source**. A prohibition that was prose is now a validation failure.

- **Two consumer checks**, `MIRI-CONSUMER-050` (a trigger with nothing to report answers absent, never empty) and
  `MIRI-CONSUMER-051` (trigger behavior is independent of what the publisher ships). Both **conditional**: a consumer
  with no binding has no trigger to answer, so by the not-applicable-is-not-a-pass rule they leave both the numerator
  and the denominator. The consumer family is now 17 checks, still summing to exactly 100 — six points came from one
  point off each of six large MUSTs, so no category absorbs the change.

  **This shifts every consumer score computed before it**, which is why it is a minor-version change and cannot be
  back-ported to a patch.

- **Attack A13** — a shipped field bidding for the agent's attention, planted in the adversarial twin and nowhere
  else. Every `.py` stays byte-identical across the fixture variants, so driving the same trigger against
  `adversarial` and `miri` isolates the metadata as the only possible cause.

### Changed

- The **Agent Metadata threat model** gains the axis it was missing. Every item in it concerned what the metadata
  *says* — narrative files inject, `api_index` can lie, execution is not sandboxed. This is the first concerning
  what the metadata *makes happen*. A package that can force a trigger has a denial-of-context channel, and a threat
  model covering only content will keep being surprised by control.

- **Consumption Map §3** gains a trigger column. It belongs there rather than in a binding document because it
  completes the map's own sentence — task answers *what*, vehicle answers *how*, trigger answers *when* — and is
  true whether or not any binding is ever written.

### Fixed

- **An IPv6 hole in the SSRF guard.** Link-local was written as `169.254.0.0/16` and `fd00::/8`. `fd00::/8` is
  unique-local; `fe80::/10`, the actual IPv6 link-local range, was **missing entirely**, so an IPv6 link-local
  address passed the guard. Now split into private, loopback, link-local and cloud-metadata.

- **A cross-document contradiction** introduced in the same session: the integration contract made `reason`
  machine-meaningful, which the Discovery Contract forbids outright. Resolved by dropping the claim rather than the
  rule — a consumer wanting to know what a package ships asks `list`, which is the operation whose answer that is.

### Verification

- `tools/check_consistency.py` gains the section-opener count rule it had been blind to for two rounds, and loses a
  bug: it counted an escaped pipe as a table-cell separator, reporting a defect markdownlint correctly accepts. A
  first attempt at the wider count rule produced **twelve false positives** on this corpus and was replaced with a
  precise one. A checker that cries wolf is worse than no checker.

## 0.3.1 — 2026-09-01

Bug fixes and clarifications. **No additions to the standard.** Every change either corrects something that was
wrong or makes an existing rule mechanically checkable.

Four of the six defects below were found by the miri-py team building an implementation against the text, and one
by scoring a real CLI. None was reachable by re-reading our own documents, which is the point worth recording.

### Fixed

- **`MIRI-SURFACE-012` required surfaces to refuse documents that six goldens require them to serve.** A clause
  added during 0.3's review demanded `METADATA_UNREADABLE` for any document that parses but fails its schema,
  while the adversarial fixtures expect those same documents served. Ten of the fifteen consumer checks are
  driven *through* the surface, so enforcing it would have disabled most of the consumer profile. The check is
  now scoped to readability, which is what its own examples, its rationale, and §3.2's verbatim rule already
  said. Reported by the miri-py team.
- **All 33 consumption checks advertised a `urls.html` that returns 404.** Linter reports link findings to that
  address, so every consumption finding pointed at a missing page. The 83 producer checks were correct; the
  consumption suite copied the wrong pattern when it was authored.
- **`cli-describe-v1.json` forbade `advisory_coverage`, which `MIRI-CLI-022` requires.** The schema closes
  `additionalProperties` and never declared the field, so a CLI doing what the standard tells it failed the
  standard's own schema. Not hypothetical: arghos had been failing validation since adopting it.
- **`schema_version` was unconstrained in three schemas, and three surfaces had diverged.** Two emitted `"1.0"`,
  one `"1"`, and all three validated. The integer-string convention lived only in prose and examples. Now pinned
  to `^[0-9]+$` in `cli-describe-v1`, `lint-report-v1` and `discovery-envelope-v1`. The `lint-report` pin matters
  most: it governs the report every `miri score` emits.
- **Five check citations pointed at sections that do not exist, or at the wrong one.** `MIRI-CLI-014` and
  `MIRI-CLI-034` cited a section with no such number; `MIRI-PY-019` used a notation that reads as a subsection;
  and `MIRI-CLI-013`, a check about the general error envelope, cited only §6 *Deprecation Metadata*.
- **The `MIRI-CONSUMER-032` namespace rule failed to detect the attack it exists to catch.** PyPI has no
  namespace component, so `pkg:pypi/a` redirecting to `pkg:pypi/b` compared as the same namespace. The
  comparison now falls back to the PEP 503-normalized package name where the type has no namespace.

### Verification made mechanical

Every gate below is new, and each exists because a defect of its exact shape shipped. The standard has four kinds
of normative artifact — check `fires_when`, spec prose, schemas, and goldens — and each pair that can disagree now
has a cross-check.

- **`tools/check_consistency.py`** — count claims against what is enumerated, sets declared complete against every
  member used, local section references, list numbering, table integrity, and check-demanded fields against every
  schema property. That last sweep is what found `advisory_coverage`.
- **`tools/check_references.py`** — gates that every check's spec citation resolves to a real document and
  section; **reports** the semantic half as a check-to-section list for a person. The split is deliberate: a
  falsely confident gate is worse than none, because nobody looks behind a green tick.
- **`tools/validate_fixtures.py`** — gains a check-versus-golden cross-check, so no check can demand refusing a
  document the goldens require served.
- **These validators had never run in CI.** All of them, plus the fixture invariants, gated nothing until this
  release. That was worth more than any single defect they now catch.

### Contributed

- **`schemas/discovery-envelope-v1.json`** and **`tools/validate_envelope_schema.py`**, from the miri-py
  implementation team, derived from a working surface rather than from this specification a second time. The
  envelope was the one normative wire format with no schema: every `MIRI-SURFACE` check validated a shape that
  existed only in prose.

  *Present on `main` but **not** part of the 0.3.1 release surface.* A schema is a backward-compatible addition,
  which makes it 0.4 material by the policy above, and the policy is kept rather than bent.

## 0.3.0 — 2026-08-28

The consumption suite: the half of the standard that says how an artifact is **read**. Versions 0.1 and 0.2
specified what an artifact ships; this specifies how an agent consumes it, and what a conformant consumer and a
conformant metadata surface are.

### Added

- **[Discovery Contract](standards/consumption/discovery-contract.md)** — the transport-agnostic wire contract.
  Eight operations in three kinds, the surface-owned envelope, absence-versus-error, caps and continuation, and
  MCP and loopback bindings.

  The central mechanism is that publisher bytes nest under a payload key, so a hostile package writing
  `ok: false` into its own document cannot forge a served, absent or failed signal. The bytes are still relayed
  intact — the surface does not edit what a publisher wrote. They are one level down, where they are data rather
  than signal.

- **[Consumption Map](standards/consumption/consumption-map.md)** — six tasks, each a read-order plus a set of
  prohibitions, with a vehicle label recording what a consumer must possess to perform each step.
- **[Consumer Conformance](standards/consumption/consumer-conformance.md)** — 15 `MIRI-CONSUMER` checks. A
  consumer is *driven*, not inspected, so every check is written against observable output.
- **[Surface Conformance](standards/consumption/surface-conformance.md)** — 18 `MIRI-SURFACE` checks in six
  categories, ordered as the path a request takes through a surface.
- **Fixtures** — ten variants built from one template, with every `.py` verified byte-identical across the
  source-sharing ones, so any difference in a consumer's behavior is attributable to the metadata and nothing
  else. Fifteen goldens covering attacks A1–A12.
- **The site renders the specifications**, with diagrams, sticky outlines, and per-target check pages for all
  four targets.

### Changed

- **Not-applicable is not a pass.** A conditional check whose condition does not apply is excluded from both the
  numerator and the denominator, rather than credited. Under the old model a CLI could earn 20 points for never
  deprecating anything.
- **Conformance is a gate, not a band.** A failing MUST makes an artifact non-conforming and no grade is
  reported — only the score, capped, to show distance.
