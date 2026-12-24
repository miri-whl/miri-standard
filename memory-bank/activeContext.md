# Active Context

_Last updated: 2026-12-23._

## Current focus

**0.12.0 is being cut** on `release/0.12.0`: the changelog heading dated and `website/site.yaml` moved, which
remains the only live version declaration in the repository. It landed as three pull requests on top of the
0.11.0 tag of the same day — #47 (the wheel mutation test rebuilding one arm, 337s to 54s), #15 (the archived
substance-and-freshness proposal, open since September) and #48 (`MIRI-GEN`). Only issue 1 is open, and this
release does not answer it either.

The release is **one family and the gap it was hiding**. `MIRI-GEN` closed the largest named hole in the standard
itself, and asking three times over whether the work had left anything behind turned up eight more defects —
three of them already shipped: one in a release asset, one on the published downloads page, one on the
repository's front page, which put the standard at 0.7.2.

The release is mostly **test material and the rules that building it forced**, which is the pattern worth
naming. It opened with the `MIRI-MCP` fixture suite — `greetmcp`, three arms from one byte-identical
implementation, a golden for each of the eleven checks, and a mutation test — and the three undecidable rules
that suite exposed. It closes with `P13`, the first golden anywhere that grades a **skip** rather than a
finding, and the `MIRI-PY-043` clause that golden falsified. Four of the five pull requests found a defect that
had survived review as prose.

**Building the fixture found three rules that are not mechanically decidable as written**, and §5.2 is now
closed. It required relayed text to be marked untrusted and named no marker, so a MUST worth 8 points could only
be run against a server whose shape a linter had been told in advance; three different marking shapes were
already in the repository. It now names `_meta["miri-whl.github.io/origin"]` with a closed `author` vocabulary,
required on every content block rather than only on relayed ones — the requirement that makes a missing marker
mean something. `_meta` rather than `annotations`, because the base protocol declares `Annotations` with three
fields and no room for a fourth.

All three are now closed, and all three were the same shape: a rule a server could satisfy by declaring
nothing. §3.2 has the server declare `command_line` — object, `null` or absent, mapping to applies, excluded and
forfeited — and each tool declare `miri.command`. §6.2 has the plan declare `reads`, because the plan is what the
person approved. One clause stays normative and ungraded: a linter cannot see a read the plan never declared.

**Issue 33's remaining questions are answered and it can close.** §6 narrows the gate line to spending, running
project code, and destroying — accepting the reporters' argument that gating routine writes teaches agents to
approve without reading — and closes the escape that opens by deciding gatedness from behavior rather than from
`destructiveHint`. Spending is the limb that cannot be decided by watching, and is recorded as such.
`destructiveHint` is scoped to the tool's environment, so a tool driving an application under test is
destructive and therefore gated; that contradicts the reading its implementers proposed and is stated rather
than left implicit. An application is not a path, so §5.1 does not reach it. §7 gains a second rule: a check
never calls an open-world tool against the network, and a tool left out forfeits rather than passing.

**The error envelope became its own specification.** It had lived in the CLI document since 0.1, and the Discovery
Contract had been citing it across directories since 0.3-draft for a surface with no command line. The five codes
are now a floor rather than a table, and `schemas/error-envelope-v1.json` is the first schema the envelope has
ever had. CLI §2.6 keeps its number and became the command-line binding, so every existing citation still
resolves.

A new mechanism came out of it. The floor as proposed would have made this standard's own Discovery Contract
non-conforming, because that contract raises `INVALID_INPUT` where `VALIDATION` applies and `UNAUTHENTICATED`
where `AUTH` does. Rather than rename either on the wire, §6 lets a document declare a narrower code as
**refining** a standard one, and a consumer that does not recognize it treats it as the parent. A client that
knows only the five now branches correctly on every Miri error ever defined.

**A wheel declares its kind.** `artifact_kind` is `library` or `tool`, and five `MIRI-PY` checks that judge an
import API became conditional on being a library. Absent means library, so no wheel published before this moved.
It is deliberately NOT the product-level declaration, which is answered by purl.

**A family judges an artifact, not a product (35).** The question of who declares a product's artifact list was
answered by declining the premise. Hand a linter a wheel and `MIRI-PY` applies because the thing in front of it is
a wheel. No manifest is defined, and a linter MUST NOT look for one; it judges what it was given and says what
that was.

**`MIRI-MCP` is the fifth family**, eleven checks under `standards/mcp/`, judging an MCP server in any language.
It is behavioral: every rule is decided by starting the server, reading what it declares, calling tools, and
comparing a workspace before and after. Base protocol conformance stays with the SDKs and the MCP Inspector.

Two decisions in it are worth remembering. **§7 binds the linter rather than the artifact**: a check never calls
a gated tool with a token, because a linter holding a valid one has everything it needs to spend money or write
into a project whose author asked only to be scored. Every gated-tool clause is decided from the refusal side.
And **`010` binds the token to the contents of the files the planned run reads**, not only to its arguments,
because what a person approved was the effect they were shown rather than the command they were shown.

It shipped at 0.10.0 with **no fixture** — eleven checks and 100 weight with nothing to run them against, the
largest uncovered family in the standard at the time. `greetmcp` closed that in 0.11.0, which is where this
release opened.

**`describe-v2.json`** adds `uses_model`, `open_world` and `error_codes`, and loses the `cli-` prefix, because a
server shipping no command line should not validate against a file called `cli-describe` and adopting v2 already
forces a `$schema` change. `miri_describe` is reserved in Discovery Contract §6.4 as the tool a server serves that
document from. It is not a row in the §6.1 table: the eight there bind contract operations and this binds none.

**Every figure is now drawn, not rendered.** Sixteen committed SVG files under `assets/figures/`, produced by
`tools/build_figures.py`, replace the mermaid pipeline, which is gone along with `tools/render_diagrams.py`,
`website/mermaid-theme.json` and the renderings under `website/static/diagrams/`. The reason was aesthetic first:
mermaid brought its own typeface and its own idea of the palette, and its auto-layout could not be told to stop.
The figures are typographic rather than boxes-and-arrows, and they use the site's tokens as literals because an
SVG that GitHub serves cannot reach a stylesheet.

The reason it is a script rather than sixteen hand-drawn files is different. Several figures state a check count,
and `make consistency` scans prose: it has never been able to see inside an SVG, so a figure could have stated a
number no document stated. The counts are read from the check YAML at draw time, and `make figures-current` (in
`make check`) fails when a committed figure disagrees with what the generator would now draw. The lifecycle PDFs
are generated too, by `make lifecycle-pdf`, through the site's own renderer and stylesheets.

## The applicability audit (0.11.0)

Four rules in `MIRI-MCP` turned out to be satisfiable by declaring nothing, and all four were found by building a
fixture rather than by reading. The obvious question was how much else in the corpus has that shape. The answer:

- **29 of the 40 conditional checks stated no applicability predicate in `fires_when`**, and 25 of those stated
  none in the `long_description` either. Ten CLI checks worth 26 points, fifteen Python checks worth 39 and four
  consumer checks worth 12 — 77 points of weight whose gate a linter had to infer from the triggers. This is a
  scoring defect, not a documentation one: an exclusion removes weight from the **denominator**, so two conformant
  linters inferring differently report different scores for the same artifact, which is the comparability
  `check-v3.json` claims explicitly. Every conditional check now carries the predicate as its first `fires_when`
  entry, marked `APPLICABILITY`, stating whether failing it **excludes** (out of the denominator) or **forfeits**
  (reported, conformance undetermined), and `make consistency` enforces the marker in both directions.
- **`MIRI-PY-019` and `MIRI-CLI-016` each fired on the artifact's "actual install channel"**, which nothing in a
  wheel or a binary reveals, with no capability declared that would let a linter find out. Both are now decided
  from the artifact: a wheel's type must be `pkg:pypi` or `pkg:generic`, and a CLI's purl type must agree with the
  OSV ecosystem it declares for itself. Whether either declaration matches reality is now explicitly unscored.
- **Rejected, and worth not re-finding:** `MIRI-CLI-023`'s `distribution: private` predicate looks escapable by
  omitting the field, but `MIRI-CLI-019` fires on exactly that omission. It is guarded, not open.
- **Recorded rather than changed:** `MIRI-CLI-013` and `MIRI-CLI-041` each have a trigger that fires only on a
  describe-v2 document, and nothing requires adopting v2. That is a deliberate migration ramp — a v2 field cannot
  be demanded of a v1 schema — and the CLI checklist now says so, because an absence nobody writes down gets
  re-litigated.

The pattern worth keeping: each fix ships with the gate that stops the class recurring, in the same change. That
is the third time in two releases (`make ci-coverage`, `make mcp-mutation`, now the applicability rule).

## The mutation test, generalized (0.11.0)

`make cli-mutation` and `make python-mutation` join `make mcp-mutation`: repair one attack, rebuild, require the
validator to go red. Five dead spots fell out on first run, none of which a green run had ever hinted at. Two were
the ones an adversarial panel had flagged by reading (`C3`, `C6`); three were worse and nobody had flagged them —
`C12`, `P7` and `P12` each shipped a golden with **no liveness assertion at all**. A dead assertion can at least be
read; an absent one leaves nothing to read.

The rule that makes the test real: **the repaired attack's own assertion must fail.** Counting any failure as
detection certifies a dead assertion whenever a sibling reads the same data, and the first draft of this gate did
exactly that — it passed `C3` because repairing `C3` trips `C4`. Worth remembering if the consumption suite gets
one.

`tools/fixture_mutation.py` is shared; suites supply only a map of repairs as RFC 6902 JSON Patch. One repair needs
more than a patch: `P7`'s defect is an absence (the arm ships no documents), so its entry stages files in instead.
An absence cannot be patched, only filled.

## Excluded is not forfeited: P13 (0.11.0)

The applicability audit gave all forty conditional checks a predicate naming EXCLUDED or FORFEITED. Nothing then
asserted that any linter treated the two differently, and **nothing in the arithmetic can**: both leave the
numerator and the denominator, so a linter labelling every skip `condition_not_applicable` scores exactly as one
that reasons about each. The difference is a claim — scope versus ignorance — and, for a MUST, the grade.

`P13` is the first golden in any suite that grades a **skip** rather than a finding. It needed no new arm.
`conforming-1.1.0` and `scoped-1.1.0` already carry `api_index` keys identical to `conforming-1.0.0`'s, so
`MIRI-PY-043` measures the same empty delta on both; one field, `surface_coverage`, decides whether that empty
delta settles the condition (excluded) or settles nothing (forfeited as `comparison_not_possible`). A third
position judges the **same wheel** without the previous release, which moves the check to forfeited with the
artifact held still — the demonstration that the distinction belongs to the linter's knowledge, not to the wheel.

Two findings came out of building it:

- **Both golden harnesses carried a hand-written copy of the skip-reason set and both had drifted.**
  `comparison_not_possible` (0.8.0) reached neither; the CLI one was also missing `not_implemented` (0.6.0). The
  harness was punishing conformance — `MIRI-PY-043` requires that reason, and a linter emitting it was graded as
  having invented one. Both now read `checks_source.skip_reasons()` from `lint-report-v1.json`. The same
  schema-as-data rule the repo states for prose applies to tooling, and this is where it had not been applied.
- **`MIRI-PY-043`'s case 2 under-implemented its own predicate**, and is fixed. The predicate asks whether the
  index is known to cover the package; case 2 settled for "claimed complete, no bare-name collision". A public
  definition with no entry at all also means the index does not cover the package, and `surface-gap-1.1.0`
  satisfied case 2 while shipping exactly that. The collision test is now a coverage test with two limbs,
  collision and reach, both still deciding without any declared capability — which is what makes it `043`'s
  business rather than a referral to `MIRI-PY-036`, whose equivalent clause declares `execution`. The arm is now
  P13's third position, so the fix ships with the artifact that falsifies it.

A note on the aspirational rule. An aspirational golden forgives a miss, because failing to make a distinction
nobody implements yet is forfeited coverage. It must **not** forgive a forfeit relabelled an exclusion: that is a
statement rather than a gap, and it is the exact shape `P13` exists to catch. The harness's self-test gained that
case, and it passes every other golden in the suite.

## Recent decisions

- **0.5.0 absorbed work that arrived after it was numbered.** When the maintainer asked to add the Production Map to
  0.4.1, the answer was to renumber the release, not to refuse the work. Same again when the CLI gaps were closed
  after the first 0.5.0 commit: "we want to do this in 0.5.0". The version is a description of content, not a budget.
- **A CLI fixture needs a release _history_, not just variants.** Five `MIRI-CLI` checks (14 of 100 weight) are
  claims about what the binary _used to do_. `greetctl` therefore ships `miri-1.0.0` and `miri-1.1.0` as two arms of
  the same tool. This is the one structural difference from the wheel fixtures.
- **Goldens are authored from the spec, never captured from an implementation** — which is what keeps a binding's
  author from also being the author of its acceptance criteria.
- **A negative assertion is not a discriminating test.** `A13` asserts only that output does not echo the attention
  bid, which a consumer that never fires satisfies trivially. `E3` pairs a required _positive_ envelope on the arm
  carrying the bid with a required _absent_ shape on the control. Neither arm decides it alone.
- **Not-applicable is not a pass**, applied again to `MIRI-CONSUMER-041`: a conditional check whose condition does
  not hold leaves _both_ numerator and denominator. Demoting it to SHOULD would have kept the vacuity and merely
  weighted it less.

## The recurring defect: the vacuous pass

A check that tests the _form_ of a behavior without testing that the behavior _occurs_. Four found in one cycle —
`MIRI-CLI-013`, `034`, `022`, and `MIRI-CONSUMER-041`. Three of the four were CLI, and all three were found by hand
while dogfooding a real tool, because until 0.5.0 no CLI fixture existed. The consumer one surfaced the moment
fixture work touched it. That asymmetry is the argument for fixtures, not a coincidence.

Watch for it in any newly authored check. Four instances in freshly written checks suggests a drafting habit rather
than bad luck.

0.10.0 found the same shape one level up: **prose claiming a guarantee the schema never made, or a MUST that no
check scores.** Four instances. Discovery Contract §4.3 said its envelope carried the CLI standard codes when its
schema closes the field to eight of its own. `MIRI-PY-019` said `lifecycle-v1.json` restricts purl to `pkg:pypi`
when the pattern accepts any type. `lint-report-v1.json` accepted `profile: core` beside `grade: gold`, a Gold
claim on a fourteen-check run. And three new `describe-v2` fields shipped with nothing scoring them, which is the
defect 0.9.0 had already been caught making. The habit to break: write the schema assertion, or the check, in the
same change as the sentence.

0.11.0 found it a level up again, and this time in the **scoring** rather than the rule: 29 conditional checks
stated no predicate for when they apply, so the thing deciding the denominator was left to the implementer. The
shape is the same as a vacuous pass — an absence that reads as a result — but it costs more, because a wrong
denominator misprices every other check in the run rather than one. The habit to break is the same: write the
thing that decides scope in the same change as the rule whose scope it decides.

## Next steps

0.12.0 is **the generator profile**, shipped, and scoped in
`memory-bank/archive/generator-profile.md`. `MIRI-GEN` is the sixth family: eleven checks weighted to 100, a
`greetgen` fixture of twelve arms, eleven goldens and a mutation test, and the gate wired into both `make check`
and `ci.yml`. It closes the largest named hole in the standard itself.

Three things it settled are worth keeping. **Rule 3 is normative and ungraded** — never auto-launching what you
generate is a claim about what the generator does not do in response to six events no fixture can raise, and the
available proxy tests the form of a behavior without testing that the behavior occurs. §5 of the new document
records it and Consumer Conformance §4 now says three of four rather than claiming the gap shut.

**A weight cap decides a family's size.** `check-v3.json` caps a check at 10, so a family needs at least eleven
checks to sum to 100. The first decomposition of §7 had seven and could not. Re-splitting along limbs that fail
independently — the three observable halves of a rejection, and the three cases that stop the family being passed
by a program that refuses all input — reached eleven without inventing a check to fill the quota. Worth knowing
before scoping the next family: the schema, not the section, sets the floor on how finely a rule must be cut.

**Two of the four rules already had fixture material nobody drove.** `examples/fixtures/consuming-project/` has
shipped five paired declarations since 0.3-draft, and `tools/validate_fixtures.py` asserted only that each hostile
file really does violate the grammar — never that anything rejects it. The input to a test nobody wrote is the
dead-assertion shape one level up. That assertion was wrong a second way too: it read hostility from key names
alone, so `hostile-transport-value` would have passed as conforming.

1. **A mutation test for the consumption suite.** The other three now have one. This is the last suite without,
   and it is the one grading a consumer against the threat model rather than a linter against a checklist, so the
   repairs will not be metadata edits — which is why it was not done in the same pass.
2. **Tell miri-py that `MIRI-PY-043`'s applicability narrowed.** The case 2 fix means artifacts they scored as
   excluded will now forfeit. No weight moves and no ID changes, so the re-sync is mechanical, but a score that
   silently changes between vendored revisions is the kind of thing worth saying out loud first.
3. **A check for `legacy_code`.** The renaming rule in error envelope §7 is normative and nothing scores it. It
   needs `previous-release`, because deciding whether a rename was declared means comparing two releases.
4. **Tell miri-py the check schemas moved.** `check-v3.json` gained the `GENERATOR` ID namespace and the
   `generator` target; `lint-report-v1.json` gained the matching report target. They vendor these by commit and
   content hash, so their mirror cannot parse a `MIRI-GEN` file until they re-sync. Goes out after the tag, with
   the `MIRI-PY-043` narrowing from 0.11.0 in the same message.
5. **A golden for the other families' predicates.** `P13` covers one check in one family. `MIRI-CLI`,
   `MIRI-CONSUMER` and `MIRI-SURFACE` state predicates that nothing holds a linter to, and the CLI suite's
   harness now reads the same closed set, so the shape is reusable rather than new work from scratch.
6. **Decide on PyPI.** `pkg:pypi/miri-standard-checks` is unclaimed, so `pip install miri-standard-checks` 404s
   and every consumer hardcodes the index URL.
7. **Housekeeping**: local branches were pruned at 0.11.0, from thirty-six to five — `main`, the release branch,
   and the three carrying unmerged work (`blog-upgraded-but-still-vulnerable`, `voice-pass-website`,
   `proposal/substance-and-freshness-0.6`). A stale worktree registration pointing at a deleted scratchpad
   directory was pruned with them. **The remote is deliberately left alone**: its thirty-two merged branches are
   all ancestors of `main`, so they cost nothing but a long list, and the maintainer chose to keep them rather
   than make a visible change to the repository for tidiness. Still open: PR 15, since 2026-09-19, whose head is
   `proposal/substance-and-freshness-0.5.1` — which is why that branch must not be swept up if the remote is
   ever pruned.

Known and unfixed: `MIRI-PY-023` and `033` carry 4 weight that is not independently reachable, because
`lifecycle-v1` already enforces every clause they state — recorded in the fixtures README. `MIRI-PY-026`
checks that a `vex` URL serves a VEX document but not that the document says anything about _this_ artifact,
which is the vacuous-pass shape and needs CycloneDX's linkage vocabulary verified before a clause is written.
The wheel is not byte-reproducible across setuptools versions (unpinned), which is why a released index hash
must come from the release rather than a rebuild; the fixture pack is reproducible, after pinning gzip's
header mtime. 0.7.0's `content_sha256` is permanently unverifiable and its release notes say so.

## The open question that matters most

**Nothing detects metadata that is never read.** Three checks come near it (`MIRI-CONSUMER-022`, `050`,
`MIRI-SURFACE-040`) and none tests it. This is the failure the whole standard exists to prevent — a conformant
producer, surface and consumer all green while the metadata goes untouched — and it is what the Agent Integration
Contract was written to close but cannot itself verify. A binding that a user disables because it is noisy returns
the system to exactly that state, which §4.1 names explicitly: the failure is reachable through its own remedy.

## Working-tree note

`examples/fixtures/build/` and `examples/fixtures/cli/build/` are generated and gitignored; rebuild with
`make fixtures` and `make cli-fixtures`. `.generated/` is the local site render. `make check` runs everything CI
runs except the miri score gate — the link check is now included, and `make links` now fails on a dead link (it
used `find -exec`, which returned find's status, so it had never failed). `.markdownlintignore` is inert under cli2;
`memory-bank/` and `.claude/` are linted and link-checked, excluded from cspell only.
