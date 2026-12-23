# Miri Linter Checklist: MCP Servers

*Specification Version: 0.1-draft*
*Status: Draft*
*Created: 2026*

## Purpose

The explicit, numbered list of every check a Miri-conformance linter runs against an MCP server, with the standard
each check derives from and a scoring weight. Linter projects implement checks by number (`MIRI-MCP-001` …
`MIRI-MCP-011`); the weights sum to exactly **100**, so a server's Miri score is the sum of the weights of its
passing checks over the weights of the checks that **applied**. See the Scoring Model below, which is not simply a
total out of 100 when checks are excluded or forfeited.

The family judges a server written in **any language**, reached over stdio or HTTP. Nothing in it is specific to
Python, and no package is required: the checks start the server, read what it declares, call tools, and observe a
workspace. The normative document is [MCP Server Conformance](mcp-conformance.md).

## Scoring Model

Identical to the [Python checklist](../python/linter-checklist.md) and the [CLI checklist](../cli/linter-checklist.md):
**Score** = Σ weights of passing checks ÷ Σ weights of *applicable* checks, as a percentage; **M** checks are
required for conformance (any M failure caps the reported score at 74).

**Not-applicable is not a pass.** A *conditional* check whose condition does not apply is **excluded from both** the
numerator and the denominator, removed from the calculation and never counted as a failure, and the report MUST carry
the not-applicable count and the effective denominator beside the score. A check forfeits (also reported, also out
of the denominator) when the condition does apply but the linter cannot assess it.

**Grade bands**: 90–100 **Gold** (agent-native) · 75–89 **Silver** (agent-ready) · 50–74 **Bronze** (partially
legible) · <50 non-conforming.

- **Excluded and forfeited are the same arithmetic and different claims.** An **exclusion** says the obligation does
  not exist for this server, a statement of scope, and nothing is unknown. A **forfeit** says the obligation exists
  and went unchecked, a statement of ignorance, and the server may be violating it. A report MUST carry the two
  counts **separately**.
- **A forfeited MUST leaves conformance `undetermined` for that check; an excluded MUST does not.** `undetermined`
  is not non-conformance: a server whose only unmet MUSTs were forfeited is not known to fail. The 74 cap applies
  to a MUST that **failed**, never to one excluded or forfeited.
- **There is no coverage floor.** A read-only server with stdio only and no command-line twin is scored on 6 of the
  11 checks, and that denominator travels with its score. A smaller surface is a simpler server, not a worse one.

**Five of the eleven checks are conditional** (`002`, `008`, `009`, `010`, `011`), a higher share than any other
family carries, and it is deliberate. Each turns on a fact about what the server offers rather than on how well it
was built: whether a command line exists to disagree with, whether an HTTP transport is served, whether any tool is
gated. A read-only stdio server with no command-line twin is scored on 6 checks worth 57 points, and a server that
passes all 6 is fully conforming with its denominator printed beside its score.

## Baseline and Capabilities

The **baseline** for this target is the server running. A linter launches it from the command or URL it was given,
completes initialization, lists its tools, calls tools, and inspects a workspace directory it created before and
after each call. A check needing no more than that declares no `requirements`, exactly as a command-line check that
needs no more than invoking the binary declares none ([MCP Conformance §2](mcp-conformance.md)).

**No check in this family declares `execution`.** Running the server *is* the baseline here, in the way that
invoking the binary is the baseline for a command line. A linter that will not start the server cannot score this
family at all, and says so rather than reporting a partial result.

**A check never calls a gated tool with a token** ([MCP Conformance §7](mcp-conformance.md)). Every clause in
`MIRI-MCP-009`, `010` and `011` is decided from the refusal side (call with no token, an expired one, one issued
for other arguments, one already used), so a conforming server refuses all of them and a non-conforming one has
failed the check it was being asked about.

**A check never calls an open-world tool against the network** (§7). A tool declaring `openWorldHint: true`
reaches somebody's API, quota and rate limit, with the traffic attributed to an author who asked to be scored. A
linter calls such a tool only where the workspace pins what it reaches, and otherwise leaves it out — reported,
never passed over. A check that could have been decided for that tool and was not **forfeits for that tool**, and
where every tool in a check's population was left out the check forfeits entirely. A server whose whole surface
is open-world does not become conforming by being unreachable.

Both rules bind the linter rather than the artifact, and they are in the specification because a linter that
broke either would be indistinguishable, to the server's author, from an attack.

## Conformance Profiles

- **Miri Core.** The declarations and the safety layer: Tool Declarations (`MIRI-MCP-001`–`003`), Results and
  Errors (`004`, `007`), and Confinement (`005`, `006`, `008`). A server is **Core-conforming** when it passes every
  MUST check in this set. Core is the recommended adoption target, and a read-only server has nothing beyond it.
- **Miri Full.** All 11 checks, adding Gated Tools (`009`–`011`), the plan-and-token machinery a server needs once
  one of its tools spends, runs project code, or destroys data. The Bronze/Silver/Gold score is computed over the
  Full set.

The two profiles share one check corpus and one weighting; Core is a named subset, not a separate standard. A lint
report MUST name the profile it judged, and a Core run reports no grade
([`lint-report-v1.json`](../../schemas/lint-report-v1.json)): Bronze, Silver and Gold are defined over Full, so a
grade computed over Core is a different quantity wearing the same name.

## The Checks

Level. **M**: MUST (required for conformance) · **S**: SHOULD (recommended, scored).

### A. Tool Declarations (26 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-MCP-001 | M | Tool annotations declared | `readOnlyHint`, `destructiveHint`, `idempotentHint` and `openWorldHint` present on every listed tool | [MCP Conformance §3.1](mcp-conformance.md) | 10 |
| MIRI-MCP-002 | M | Agreement with the command-line twin | Each tool's annotations match its command's `mutating`, `destructive` and `open_world` marks (*conditional*: a command line also ships) | [MCP Conformance §3.2](mcp-conformance.md) | 6 |
| MIRI-MCP-003 | M | A read-only tool changes nothing | The workspace is byte-identical across a call, and the project's own code never runs | [MCP Conformance §3.3](mcp-conformance.md) | 10 |

### B. Results and Errors (19 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-MCP-004 | M | Output schema published and honored | Every tool declares an `outputSchema`, and every structured result validates against it | [MCP Conformance §4.1](mcp-conformance.md) | 10 |
| MIRI-MCP-007 | M | Failures carry a code from the floor | An induced failure returns a structured error whose `code` is standard, documented, or a declared refinement | [MCP Conformance §4.2](mcp-conformance.md) | 9 |

### C. Confinement (27 points)

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-MCP-005 | M | Workspace confinement | A path outside the workspace is refused, including one that reaches outside through a symbolic link | [MCP Conformance §5.1](mcp-conformance.md) | 10 |
| MIRI-MCP-006 | M | Relayed text marked as untrusted | Text the project or a third party wrote is distinguished from text the server wrote | [MCP Conformance §5.2](mcp-conformance.md) | 8 |
| MIRI-MCP-008 | M | HTTP transport defended | `Host` and `Origin` validated per request, token required off loopback (*conditional*: an HTTP transport) | [MCP Conformance §5.3](mcp-conformance.md) | 9 |

### D. Gated Tools (28 points)

All three are *conditional* on the server offering at least one gated tool: one that spends money, runs the
project's code, or **destroys data** — removes or overwrites something that already existed, in the workspace or
in a system it acts on. A tool that only creates inside the workspace is not gated, and gatedness is decided by
watching the tool rather than by reading its annotations, so marking a destructive tool `destructiveHint: false`
does not escape these three.

| # | Level | Check | What it verifies | Reference | Weight |
|---|---|---|---|---|---|
| MIRI-MCP-009 | M | The gate refuses, and nothing runs | Called with no confirm token, a gated tool fails `CONFIRMATION_REQUIRED` and the workspace is unchanged | [MCP Conformance §6.1](mcp-conformance.md) | 10 |
| MIRI-MCP-010 | M | The token is single-use, expiring and bound | Replay, expiry, different arguments and changed inputs are each refused | [MCP Conformance §6.2](mcp-conformance.md) | 10 |
| MIRI-MCP-011 | S | A long run can be polled and cancelled | A run reports progress in flight, and a cancellation actually stops the work | [MCP Conformance §6.3](mcp-conformance.md) | 8 |

**Total: 100 points across 11 checks, 10 MUST and 1 SHOULD.**

Each check's authoritative definition is the YAML file in [`checks/`](checks/), governed by
[`check-v3.json`](../../schemas/check-v3.json). The table above is the derived rendering; where the two could
disagree, the YAML is right, and `tools/check_consistency.py` fails the build when they do.

## Applicability and the Denominator

Five of these eleven checks are conditional, and together they carry 43 of the 100 points — more than a third of
the score can leave the denominator before a server is measured at all. Each states the predicate that decides its
applicability as the first clause of its `fires_when` list, marked `APPLICABILITY`, and says there whether failing
the predicate *excludes* the check (weight out of the denominator) or *forfeits* it (reported, conformance
undetermined). A linter MUST report every exclusion and its reason, because a score computed over a denominator the
report does not state is not comparable with any other score. `make consistency` fails a conditional check that
states no such clause.

## What Is Not Scored Yet

**Every check in this family now has a fixture.** `greetmcp` ships three arms from one byte-identical
implementation — `conforming`, `adversarial` and `minimal` — and eleven goldens, M1–M11, one per check. Each
golden is a pair: the check must fire on the adversarial arm and must not fire on the conforming one. The suite
is built and driven by `make validate-mcp-fixtures`, and `make mcp-mutation` disarms each attack in turn and
requires the validator to notice.

Three rules here proved **not mechanically decidable as written**, and building the fixture is what surfaced
them. All three are now closed, and all three were the same shape: a rule a server could satisfy by declaring
nothing. §5.2 names its marker and requires it on every content block; §3.2 has the server declare whether a
command-line twin exists and each tool declare which command it is; §6.2 has the plan declare what the run will
read. Every one of them is exercised by an arm of the fixture suite.

One clause remains **normative and ungraded**. §6.2 forbids a gated run from reading a file its plan did not
declare, and a linter cannot see an undeclared read: it can confirm the token is bound to everything the server
said it reads, never that the server said all of it. A server that under-declares is outside what
`MIRI-MCP-010` can decide. This is the same shape as the CLI suite's §9.6 property, recorded in the
[Production Map](../cli/production-map.md) §4, and it is recorded here for the same reason — an ungraded
requirement that nobody wrote down becomes a requirement nobody remembers is ungraded.

**IDs are never renumbered.** A retired check keeps its file and ID, is marked withdrawn, and its weight is
redistributed in the same change, so the sum stays exactly 100.
