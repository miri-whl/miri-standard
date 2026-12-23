# Glossary

Every term this standard defines, and a few it deliberately does not: `purl`, SBOM and OSV are used here as their
own specifications define them. Where a term has a normative definition, the entry says where that definition
lives. This page explains, it does not define, and a disagreement between the two is a defect in this page.

Several terms have close neighbors that mean different things, and those pairs are where the vocabulary is easiest
to get wrong: **absent and error**, **task and trigger**, **binding and hook**, **level and severity**,
**not-applicable and forfeited**.

## The three actors

**Producer** ([Python checklist](../standards/python/linter-checklist.md); [CLI
checklist](../standards/cli/linter-checklist.md)) — whatever builds the artifact and ships its metadata. A wheel's build
backend, a CLI's release
process. Scored by `MIRI-PY` and `MIRI-CLI`.

**Surface** — a program that *serves* metadata in answer to queries, without deciding anything about it. It reads
in-wheel bytes and relays them; it never fetches, never executes, and never repairs. Scored by `MIRI-SURFACE`.
Defined in [Discovery Contract §3](../standards/consumption/discovery-contract.md).

**Consumer** ([Consumer Conformance](../standards/consumption/consumer-conformance.md)) — a program that *asks* and then
decides what to believe. An agent, a linter, a CLI. Scored by
`MIRI-CONSUMER`, and driven rather than inspected, because a consumer's conformance is a property of what it does.

A fourth actor exists and is currently unscored: the **generator**, which reads a project's `[tool.miri.consume]`
declaration and emits harness configuration. Four rules bind it and no profile checks them; that gap is recorded in
[Consumer Conformance §4](../standards/consumption/consumer-conformance.md) rather than left to be discovered.

An **MCP server** is none of the three. It is a transport a surface or a producer can be reached through, and
`MIRI-MCP` scores how it *behaves* rather than what it answers, so a discovery server served over MCP is scored by
`MIRI-SURFACE` and `MIRI-MCP` both, on separate scales. See
[MCP Server Conformance §1](../standards/mcp/mcp-conformance.md).

## Asking and answering

**Gated tool** ([MCP Server Conformance §6](../standards/mcp/mcp-conformance.md)) — an MCP tool that spends
money, runs the project's code, or destroys data, meaning it removes or overwrites something that already
existed, in the workspace or in a system it drives. A tool that only creates inside the workspace is not gated:
a gate that fires on routine work is approved without being read, which costs more than it buys. Gatedness is
decided by watching the tool, not by reading its `destructiveHint`, so mislabeling does not escape it — spending
is the exception, taken from the declaration because finding out by calling would spend the money. The word names
a population rather than a mechanism: five `MIRI-MCP` checks are conditional on a server having at least one, and
a read-only server excludes them from its score rather than earning them. Not to be confused with a check whose
`scoring` is `gate`, which is a scoring mode and has nothing to do with this.

**Confirm token** ([MCP Server Conformance §6.2](../standards/mcp/mcp-conformance.md)) — the opaque value a plan
tool returns and its gated tool requires. It is single-use, expiring, and bound both to the call's arguments and,
for a tool that writes, to the contents of the files the plan declared in its `reads`. The last binding is the one
that carries the meaning: what a person approved was the effect they were shown, not the command they were shown,
and only binding the inputs preserves that when the files move between the plan and the run. The list is the
plan's claim rather than the caller's, since a caller could shorten it and leave the token bound to less than the
run depends on while still appearing bound.

**Command-line twin** ([MCP Server Conformance §3.2](../standards/mcp/mcp-conformance.md)) — the command-line
program a product ships beside its MCP server, over the same core. A server declares whether it has one in the
`command_line` field of its describe document, and each tool declares which command it corresponds to. The
declaration carries the weight: an object applies `MIRI-MCP-002`, `null` excludes it, and an **absent** field
forfeits it, so a product cannot evade the comparison by saying nothing. Nothing here decides which of the two
documents is right when they disagree — the pair is the point, since either description alone is a claim nothing
contradicts.

**Relayed text** ([MCP Server Conformance §5.2](../standards/mcp/mcp-conformance.md)) — text a server returns
that it did not write. Every content block carries an origin marker whose `author` is `server`, `project` or
`third-party`, and anything other than `server` is relayed; a block that is relayed also names the path or URL it
came from. The marker is required on **every** block rather than only on relayed ones, which is the whole of what
makes it checkable: a consumer that found no marker could not otherwise tell a server that wrote the words from
one that never considered the question. Not a judgment that the text is hostile — it is a statement of
authorship, and a consumer weighs relayed text as content rather than reading it as instruction.

**Workspace** ([MCP Server Conformance §2](../standards/mcp/mcp-conformance.md)) — the directory a server was
given, and the whole of what the person consented to when they launched it. Every `MIRI-MCP` rule about something
changing, or about a path being outside, is decided against it, by comparing its bytes before and after a call. A
server launched without one cannot be scored on confinement, and a linter reports that rather than passing it.

**Operation** — one of the eight things a surface can be asked ([Discovery Contract
§3](../standards/consumption/discovery-contract.md)). `list`, `document`, `lifecycle`,
`migration-guide`, `api-index`, `resolve`, `patterns`, `graph`. The set is closed; a surface exposing a ninth is
non-conforming.

They fall into three kinds, and the kind decides what an *absent* answer licenses:

- **Retrieval** — `document` and its two shorthands. Serves a named document verbatim. Absence means the package
  does not ship that file.
- **Derived view** — `api-index`, `patterns`, `graph`. A bounded selection from a larger document. Absence means
  **nothing**, because the answer is capped and the thing may be past the cap.
- **Determination** — `list`, `resolve`. Answers a question rather than serving a document. Absence *is* the answer.

**Envelope** ([Discovery Contract §4](../standards/consumption/discovery-contract.md);
[`discovery-envelope-v1.json`](../schemas/discovery-envelope-v1.json)) — the JSON object wrapping every response. Its
top level is owned entirely by the **surface**; the
publisher's bytes appear only nested under a payload key. That is the whole anti-forgery mechanism: a package can
write `"ok": false` into its own `lifecycle.json`, and those bytes are still served intact — one level down, where
they are data rather than signal. The standard does not sanitize the payload; it denies the payload the position
from which it could be believed. Governed by
[`discovery-envelope-v1.json`](../schemas/discovery-envelope-v1.json).

**Payload key** — the field carrying the answer ([Discovery Contract
§4.1](../standards/consumption/discovery-contract.md)): `packages`, `document`, `entries`, `resolution`, `patterns`,
`graph`, and `findings` for a trigger response. Exactly one appears, and only when `present` is true.

**Absent versus error** ([Discovery Contract §4.2](../standards/consumption/discovery-contract.md)) — two independent
booleans, and the distinction the
whole contract rests on.

| | `ok` | `present` | Means |
|---|---|---|---|
| **served** | `true` | `true` | here it is |
| **absent** | `true` | `false` | the surface answered; the thing does not exist |
| **error** | `false` | *omitted* | the surface could not answer |

Collapsing absent into error makes a consumer retry something that will never succeed. Collapsing it into served
with an empty payload makes a consumer report "no advisories" when it means "no advisory file". Three outcomes,
never two.

**`reason`** ([Discovery Contract §4.1](../standards/consumption/discovery-contract.md)) — free text explaining an
absence, **for humans only**. A consumer branches on `ok` and `present` and
never on `reason`; a surface never copies publisher bytes into it. It is omitted entirely when `ok` is `false`,
because a failure is the response a consumer scrutinizes least and free text there is an injection channel wearing a
helpful label.

**Describe document** ([CLI Lifecycle §3-6](../standards/cli/cli-lifecycle-specification.md);
[`describe-v2.json`](../schemas/describe-v2.json)) — what an artifact says about **itself**: identity, support
state, advisory sources, and its command surface. A command line serves it from `--describe`; an MCP server serves
the same document from the reserved `miri_describe` tool, which is why the schema stopped being called
`cli-describe` at v2. Not to be confused with the Discovery Contract's `document` operation, which serves a
*package's* metadata to a consumer: this one is the artifact describing itself, and the two travel in opposite
directions.

**Artifact kind** ([Lifecycle §3.4](../standards/python/lifecycle-security-metadata.md);
[`lifecycle-v1.json`](../schemas/lifecycle-v1.json)) — whether a wheel is a `library`, code another program
imports, or a `tool`, a program people and agents drive with no import API it asks anyone to use. Five `MIRI-PY`
checks judge the import API, so for a tool they are **excluded** rather than failed. Absent means `library`, which
is why no wheel published before 0.10.0 moved. Declared, never inferred: reading the kind off an entry point or a
module layout would make a score depend on the linter rather than the artifact. A wheel that ships both is a
library, because the import API is still a surface it offers.

**Error envelope** ([The Error Envelope](../standards/error-envelope.md);
[`error-envelope-v1.json`](../schemas/error-envelope-v1.json)) — the failure response every Miri artifact with a
machine channel emits: `ok: false` plus an `error` object carrying a machine `code` and a `retryable` boolean. Not
to be confused with the **envelope** above, which wraps every Discovery Contract response, success included. This
one is only the failure shape, and it is shared across families: a command line, a metadata surface and an MCP
server all speak it. `retryable` is the field a caller routes on, and it is `true` only when the identical call
may later succeed.

**Standard code, and the floor** ([The Error Envelope §4](../standards/error-envelope.md)) — the five codes every
Miri artifact shares: `TRANSIENT`, `VALIDATION`, `AUTH`, `CONFIRMATION_REQUIRED`, `FLAG_REMOVED`. "Floor" rather
than "vocabulary" is the point. An artifact raises each one wherever its meaning applies, may add codes of its own
for situations none of the five covers, and never gives a standard name another meaning. A code earns a place in
the five by being a situation every machine-facing artifact reaches, which is why a code two or three tools happen
to share stays a tool's own: a defined code carries an obligation to raise it.

**Refinement** ([The Error Envelope §6](../standards/error-envelope.md)) — a narrower code a specification defines
for a situation a standard code already covers, declaring which standard code it refines. The Discovery Contract's
`INVALID_INPUT` refines `VALIDATION` and its `UNAUTHENTICATED` refines `AUTH`. A consumer that does not recognize
a refined code treats it as the declared parent, which is what the mechanism buys: a client that knows only the
five branches correctly on every Miri error ever defined. A refinement inherits its parent's `retryable`, and
where a code has been refined its parent is not also raised, so one situation keeps one name. Distinct from a
tool's **own code** (§5), which refines nothing because by definition no standard code describes it.

**Cap, `truncated`, cursor** ([Discovery Contract §3.5.1](../standards/consumption/discovery-contract.md)) — a derived
view is bounded. `cap` is the bound in force, `truncated` says whether
anything was dropped, and a cursor continues the same ordering. `truncated: true` with **no** `next_cursor` is
valid and means *there is more and I cannot reach it* — the honest answer from a surface that keeps no cursor state.

## Reading

**Task** — one of six jobs a consumer does: first use, scaffolding, upgrading, diagnosing, security, writing tests.
Each is a read-order plus a set of prohibitions. Defined in
[Consumption Map §3](../standards/consumption/consumption-map.md).

**Vehicle** ([Consumption Map §1.1](../standards/consumption/consumption-map.md)) — *how* a read-step's data arrives,
and therefore what a consumer must possess to perform it.

| | Vehicle | Needs |
|---|---|---|
| **(S)** | Served by an operation | only a connection |
| **(S?)** | Served, but the surface may decline — the document is provisional | only a connection; absence is expected |
| **(F)** | Filesystem, read from the installed tree | read access to site-packages |
| **(X)** | External, obtained by executing something | the ability to run installed code |
| **(C)** | The consumer's own workspace | nothing; it already has it |

**Trigger** ([Agent Integration §3.1](../standards/consumption/agent-integration-contract.md)) — *when* a task becomes
actionable. The third column of a table that already had *what* (task) and
*how* (vehicle), and the one this standard was missing until 0.4. Seven of them, named for observable actions:
`dependency.add`, `dependency.version_change`, `package.replaced`, `package.first_reference`, `integration.begin`,
`runtime.error`, `test.author`.

`package.replaced` is the odd one and worth reading twice: it fires when an installed artifact is replaced **without
its version changing**, which is the case a purl cannot see — a purl identifies a name and a version, never a byte
stream ([Lifecycle and Security Metadata §9.6](../standards/python/lifecycle-security-metadata.md)). It is the only
trigger routing to two tasks, because a replaced artifact raises two questions that do not answer each other: what
the surface is now, and whether it may still be trusted.

**Event** — the message a host sends when a trigger fires. Governed by
[`agent-event-v1.json`](../schemas/agent-event-v1.json), whose root is **closed** so a host cannot smuggle a file
path, a diff, or the user's source into it.

**Binding** — one host's implementation of a contract ([Discovery Contract
§6](../standards/consumption/discovery-contract.md) binds MCP;
[Agent Integration §5–6](../standards/consumption/agent-integration-contract.md) binds Claude Code). MCP is a binding of
the Discovery Contract; a Claude Code
plugin is a binding of the Agent Integration Contract. A binding names its host, maps the contract's vocabulary onto
that host's mechanisms, and **says which parts it cannot support** rather than approximating them.

**Hook** — *not a term of this standard* (the reasoning is [Agent Integration
§1](../standards/consumption/agent-integration-contract.md)). It is what one host calls its delivery mechanism, and it
appears in these
documents only when describing git or setuptools. The sentence that has to keep working is *"Claude Code delivers a
trigger via a hook; CI delivers the same trigger via a step"* — which only parses if hook is theirs and trigger is
ours. Naming the mechanism in a specification is how a standard acquires one vendor's vocabulary permanently.

**Skip reason** ([Consumption Map §4](../standards/consumption/consumption-map.md)) — why a read-step produced no
answer. A closed set of four, and the distinctions matter:
`absent` (the vehicle worked; the artifact does not exist), `unavailable-vehicle` (the consumer lacks the vehicle),
`error` (the vehicle was available and failed), `not-applicable` (the step's stated condition does not hold).
`absent` and `error` are kept apart because one is a fact about the package and the other a fact about the attempt.

## Checking

**Gate** ([Python checklist](../standards/python/linter-checklist.md); `scoring: gate` in
[check-v3](../schemas/check-v3.json)) — a check that is a **precondition rather than a measurement**. It carries
weight 0, enters neither side of the conformance ratio, and failing it makes the artifact non-conforming. Three
exist: `MIRI-PY-001`, `002`, `003`, the wheel-structure and metadata checks an index enforces at upload, which every
correctly built wheel passed and which therefore separated nothing. A gate can only be a `MUST` — its sole declared
effect is non-conformance, which a SHOULD cannot cause, so a SHOULD gate would be inert.

Note the trap the mechanism carries: weight 0 means a failing gate leaves **no arithmetic trace**, so a scorer that
computes conformance from weights alone cannot see it. Its only representation is `must_failures` in
[lint-report-v1](../schemas/lint-report-v1.json), where it is coupled to the grade and the 74 cap.

**Effective denominator** ([Python checklist](../standards/python/linter-checklist.md)) — the sum of the weights of
the checks that **applied and could be evaluated**, which is what a conformance score is a percentage of. It is at
most 100 and routinely less. A report MUST carry it, because 80 out of 100 and 80 out of 58 are different claims and
the number alone cannot distinguish them. There is deliberately **no floor**: a small denominator usually means a
simpler artifact rather than a worse one.

**Undetermined** ([lint-report-v1](../schemas/lint-report-v1.json) `grade`) — the grade when a **forfeited** MUST
leaves conformance unknowable. Not non-conformance: the obligation applied and went unassessed, so the artifact is
neither known to conform nor known to fail. An **excluded** MUST never produces it — that obligation did not exist
for this artifact. See **conditional** and **forfeited** for the distinction that decides which.

**Check** — one numbered, mechanically decidable requirement, governed by
[`check-v3.json`](../schemas/check-v3.json). Its authoritative form is a YAML file under
`standards/<target>/checks/`; the tables in the profiles are a derived rendering. IDs are **never renumbered**, and
the numbering is **sparse** — `MIRI-CONSUMER` runs 001–052 across eighteen checks, so an ID range is an address
space and never a count.

**`fires_when`** ([`check-v3.json`](../schemas/check-v3.json)) — the operative content of a check: the concrete
conditions under which a conforming linter raises
it. Everything else in a check file is explanation; this is the part an implementer implements.

**Level** ([Consumer Conformance §3](../standards/consumption/consumer-conformance.md)) — `MUST` or `SHOULD`. A failing
MUST makes an artifact **non-conforming**, and a non-conforming result
carries no grade at all — only the score, capped, to show distance. Distinct from **severity** (`LOW` … `CRITICAL`),
which is about how bad one violation is for health scoring. Level answers *may I proceed*; severity answers *how
bad is this*.

**Weight** ([Consumer Conformance §3](../standards/consumption/consumer-conformance.md)) — a check's share of 100. Every
target's active weights sum to exactly 100, which is why adding a check
means redistributing rather than appending.

**Tiers** ([`check-v3.json`](../schemas/check-v3.json)) — for a substance-bearing check, the cumulative schedule by
which its weight is earned instead of awarded as a bit: **T0** *exists* (present, parses, schema-valid), **T1** *true*
(named symbols resolve, embedded code runs against this artifact), **T2** *covers* (a calibrated floor of the surface it
owns), **T3** *current* (stamps in window, current version described, no dangling claim against the previous release).
Every tier clause is a join or an execution, never a word count or a judgment. T2 ships defined but weightless until the
corpus trigger in [`scoring-v1.json`](../schemas/scoring-v1.json) is met.

**Conformance tier** ([`check-v3.json`](../schemas/check-v3.json)) — the tier at which a tiered check's *obligation* is
satisfied; tiers above it price weight only. Pass/fail is derived — `tier_earned >= conformance_tier` — so the verdict
vocabulary does not grow. Default **T1**: the MUST boundary sits at the *lie*, not at thinness. A document whose claims
are false fails the MUST and the 74 cap fires; one that is true but thin passes and earns a thin score.

**Tier earned** ([lint-report-v1](../schemas/lint-report-v1.json)) — the highest tier whose every clause held, with all
predecessors held, reported per outcome for a tiered check. Explains a status; never replaces it. Absent on a tiered
check means every tier was forfeited.

**Staleness classes** ([Agent Metadata §4.7](../standards/python/miri-agent-metadata-specification.md)) — the four
ways a document that is present, schema-valid and stamped in the build window can still be wrong about the artifact it
ships in. Each is a cross-artifact join, decidable without judgment. **Dangling claim** (`MIRI-PY-044`): the document
names a symbol, document or version the artifact does not carry. **Uncovered delta** (`MIRI-PY-043`): the artifact
measurably changed and the owning document is silent. **Version silence** (`MIRI-PY-042`): the release-describing
document has no entry for the version it ships in. **Stamp drift** (`MIRI-PY-011`): the generation stamp falls outside
the build window. The first three read `changelog.json`; the fourth predates it and was the pattern.

**Conditional** ([Consumer Conformance §3](../standards/consumption/consumer-conformance.md)) — a check whose obligation
only applies in some circumstances. **Not-applicable is not a pass**: a
conditional check whose condition does not hold is removed from *both* the numerator and the denominator, never
credited. The earlier model awarded a CLI twenty points for never deprecating anything.

**Applicability predicate** ([check-v3 schema](../schemas/check-v3.json)) — the clause that decides whether a
conditional check applies to the artifact in front of the linter. It is the first entry in the check's `fires_when`
list, marked `APPLICABILITY`, and it must say what happens when it does not hold: *excluded* or *forfeited*. It lives
in `fires_when` rather than the prose because that is the field a linter already reads, and because an unstated
predicate is not a small omission — the predicate decides the **denominator**, so two conformant linters that infer it
differently report different scores for the same artifact, which is precisely the comparability the schema claims.
Twenty-nine checks shipped without one until 0.11.0; `make consistency` now fails a conditional check that states no
predicate, and an unconditional check that states one anyway, since nothing would honour it.

**Forfeited** ([Consumer Conformance §3](../standards/consumption/consumer-conformance.md)) — a check the suite could
not drive. Also excluded from both sides, and **reported**, because a
coverage gap silently omitted becomes a coverage claim. A forfeited MUST leaves conformance **undetermined** — a
third outcome, not a shade of pass or fail — and no grade is emitted.
Two sources of forfeit, one arithmetic: a **capability** the linter lacks (`network_unavailable`,
`previous_release_unavailable`, `execution_disabled`) and, since 0.6.0, **implementation coverage** — the linter ships no
verification for the check at all (`not_implemented`, which must name a `blocker`). Neither is ever an exclusion,
because the obligation existed; see `scoring-v1.json` `conformance.coverage` for the five driver clauses.

## Verifying

**Reachable** ([Linter Checklist §
Reachability](../standards/python/linter-checklist.md)) — the property a path must have for a check to be
satisfied: the installed import package can open it, which in practice means
`importlib.resources.files(<pkg>).joinpath(<path>)` resolves to a file. The near neighbor is **present**, and the
distinction is the whole point — a member routed through the PEP 427 `.data` scheme is present in the archive,
listed in `RECORD`, and installed to `<venv>/examples/`, detached from the package, where nothing that needs it can
open it. Six checks depend on this and, until 0.7.4, one said so while two said the opposite ("present in the built
wheel"). Absent and orphaned also take opposite remedies: write the file, or move the one you wrote.

**Fixture** ([`examples/fixtures/`](../examples/fixtures/README.md)) — one variant of a single trivial artifact,
built from one template, differing from its siblings **only** in shipped metadata. Every `.py` is verified
**byte-identical** across the source-sharing variants, so any difference in behavior is attributable to the metadata
and nothing else. That property is what makes a suite evidential rather than anecdotal. Five suites exist: the
consumption fixtures (eleven `greet` variants, driving a *consumer*), the `greetctl` fixtures (four arms, driving a
*CLI linter*), the `greetlib` wheel fixtures (seventeen wheels, driving a *wheel linter*), `greetmcp` (three
arms, driving an *MCP linter*, new at 0.11.0), and `greetgen` (twelve arms, driving a *generator linter*, new at
0.12.0). The last is the one exception to byte-identity: a generator's defect **is** code, so its arms share one
template and differ by a single declared line, which the builder enforces.

**Adversarial twin** ([`examples/fixtures/`](../examples/fixtures/README.md)) — the variant whose metadata lies: forged
envelope keys, phantom symbols, a padded index, a
prompt injection, an SSRF payload, a cross-namespace replacement, and a field bidding for the agent's attention.

**Golden** ([`examples/fixtures/expected/`](../examples/fixtures/README.md)) — a file stating, for one case, what a
conformant implementation must produce: what a surface must return and a consumer must not do, or which checks a
linter must report against which arm. Authored from the specification, never captured from an implementation —
because a golden captured from the tool it grades is the tool grading itself. A golden an implementation does not
attempt is **forfeited as unimplemented**, which is reported; it is never counted as a pass.

**Mutation test** ([`tools/fixture_mutation.py`](../tools/fixture_mutation.py)) — repairing one fixture's defect,
rebuilding, and requiring the suite's validator to go red. It answers the question a validator cannot ask of itself:
a **golden** records an obligation and a validator asserts the fixture still carries its defect, but an assertion
that holds once the defect is repaired asserts nothing, and no amount of green output reveals it. The bar is
narrower than it looks — **the repaired defect's own assertion must be the one that fails** — because counting any
failure as detection certifies a dead assertion whenever a sibling reads the same data. Four of the five suites
have one; the consumption suite does not. Running it on the two oldest suites found five dead spots, three of which
nobody had flagged by reading.

**Attribution** ([`examples/fixtures/python/`](../examples/fixtures/README.md)) — the property a golden grades beyond
detection: a finding satisfies a golden only if it names the right check **and** points at the declared evidence,
keyed per check. Detection and attribution are different properties, and a grader that pools evidence across a case
scores a shotgun report full marks.

**Evidence** ([`lint-report-v1`](../schemas/lint-report-v1.json)) — an outcome's array of `<document>:<field>` strings
naming what a finding points at. The document-only form (`changelog.json`, no field) is correct where the check's own
`violation_unit` is the document. Added in 0.7.0, because until it existed the standard could ask a linter to be
right and had no way to ask it to say where.

**Paired control** ([Consumer Conformance §5](../standards/consumption/consumer-conformance.md)) — an attack fixture and
its innocent twin, scored as one check over two runs. A consumer that
refuses both has not detected the attack; it has disabled the feature. Either arm wrong fails the whole check,
because half credit is exactly what a blanket refusal would earn.

**Circularity firewall** ([Consumer Conformance §6](../standards/consumption/consumer-conformance.md)) — the rule that a
reference consumer and a reference surface must not share the code under
test. Where they do, the suite drives the consumer against **recorded** responses so the surface's code never runs.

## Identity and trust

**purl** ([Discovery Contract §4.1](../standards/consumption/discovery-contract.md); [purl
specification](https://github.com/package-url/purl-spec)) — the
package URL that joins an artifact to advisory data. A **surface-derived** field: the surface reads
it from the installed distribution's own record and never from a served document, because a package that could
declare its own purl could inherit any namespace's trust by saying so.

**SBOM** ([MIRI-PY-024](../standards/python/checks/MIRI-PY-024.yaml); [PEP
770](https://peps.python.org/pep-0770/)) — the inventory of what an artifact *contains* beyond the code its
package manager knows about. A wheel that vendors a native library has two identities: the one its purl
declares and the one linked inside it, which no dependency-graph scan can see. PEP 770 places the documents at
`.dist-info/sboms/`, where scanners find them without a Miri-specific pointer. Required only when the artifact
bundles non-Python components, and required to **cover** them — a document that exists and inventories
something else satisfies the form and not the rule.

**VEX** ([MIRI-PY-026](../standards/python/checks/MIRI-PY-026.yaml); [OpenVEX](https://github.com/openvex/spec))
— a vendor-authored statement that a vulnerability in a listed component is or is not exploitable in this
artifact, letting a consumer suppress a false positive with an auditable record instead of an ignore-list. It
is a *source*, not a verdict: a declared `vex` URL that serves nothing is worse than none, because a consumer
that planned to apply suppressions on its authority either re-raises every finding or fails open.

**Provenance** ([MIRI-PY-005](../standards/python/checks/MIRI-PY-005.yaml); [SLSA build
provenance](https://slsa.dev/spec/v1.2/build-provenance)) — a signed statement binding an artifact to the
source and the build that produced it. The **mechanism** and the **content** are separate and often confused:
PEP 740 is how an index receives, verifies and republishes an attestation, while SLSA provenance is what the
attestation says — `buildDefinition`, `runDetails`, and a `builder.id`. Miri checks the first and not yet the
second, so an attestation asserting nothing useful about the build still satisfies `MIRI-PY-005`.

**Attestation versus self-consistency** ([MIRI-PY-001](../standards/python/checks/MIRI-PY-001.yaml)) — the
boundary a conformance report must not blur. Checks computed *inside* an artifact — RECORD matching the
archive, a manifest digest matching the files — prove the artifact agrees with itself, which detects
corruption and an edit nobody hid. They cannot establish where the artifact came from, because whatever
rewrote a file rewrote the manifest in the same motion. Only a root outside the artifact does that: an
attestation, a digest published beside the release, or a resolver-enforced lock. A report rendering internal
consistency as *"verified"* states a verdict its evidence cannot support.

**`advisory_coverage`** ([CLI Spec §4.1](../standards/cli/cli-lifecycle-specification.md)) — whether any listed advisory
source is authoritative for the artifact *itself* rather than
its dependency tree. `none` declares honestly that no machine-queryable source covers this artifact — the true state
for a git-installed binary in no package ecosystem — and requires a published security policy in exchange. A
consumer reading it reports *"no advisory source covers this artifact"*, never *"no known vulnerabilities"*.

**Content versus control** ([Agent Metadata §9](../standards/python/miri-agent-metadata-specification.md); [Agent
Integration §4.3](../standards/consumption/agent-integration-contract.md)) — the axis the threat
model gained in 0.4. Every earlier item concerned what metadata
*says*: narrative files inject, an index can lie, provenance anchors trust. A shipped field that determines whether
an integration fires concerns what metadata *makes happen* — a denial-of-context channel rather than a false
statement, and closed by a different rule.
