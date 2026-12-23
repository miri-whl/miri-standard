# Miri Standard: Generator Conformance (Consumption)

*Specification Version: 0.12-draft*
*Status: Draft*
*Created: 2026*

## Abstract

[Discovery Contract §7](discovery-contract.md) binds a third program. A **harness-configuration generator** reads a
project's `[tool.miri.consume]` declaration and emits an `.mcp.json` or its equivalent — the file that decides what an
agent launches. Discovery Contract §7 places four normative rules on it, and until this document none of them was
scored by any profile, which [Consumer Conformance §4](consumer-conformance.md) recorded as an open gap rather than a
decision.

This document closes three of the four. It defines **eleven** checks — `MIRI-GEN-001` through `MIRI-GEN-020`, sparse
and grouped in tens by category, so the range is an address space rather than a count — weighted to 100. The fourth
rule is recorded in §5 as **normative and ungraded**, with the reason, because no suite can observe it.

The generator is the component with the shortest path from a reviewable text file to a running process. A
`pyproject.toml` arrives with every `git pull` and is editable by any pull request; the configuration it produces is
read by a harness and by nobody else. Every check here exists because that asymmetry is where the attack lives.

**A product that ships several artifacts.** Where this artifact is one of several a product ships, each family is
scored on its own and no blended number is reported; a build fails when any applicable family reports a MUST
failure, and a family reporting `undetermined` does not fail it. Artifacts are recognized as one product by their
purl, and nothing is inferred about an artifact that was not judged.
See [Check Families §3.1 and §5](../families.md).

## Table of Contents

1. [What This Document Is](#1-what-this-document-is)
2. [The Verification Model](#2-the-verification-model)
3. [Scoring Model](#3-scoring-model)
4. [The Checks](#4-the-checks)
5. [The Rule That Is Not Scored](#5-the-rule-that-is-not-scored)
6. [Check Definitions](#6-check-definitions)

## 1. What This Document Is

The Discovery Contract's consumption story has four actors. Two are scored elsewhere: a **consumer** asks questions
and decides what to believe ([`MIRI-CONSUMER`](consumer-conformance.md)); a **surface** answers them and owns the
envelope ([`MIRI-SURFACE`](surface-conformance.md)). The wheel itself is read as bytes and scored by
[`MIRI-PY`](../python/linter-checklist.md). The fourth is the generator, and this is its profile.

It is scored separately rather than folded into Consumer Conformance because the two programs fail differently and are
driven differently. A consumer is driven against fixture packages and judged on what it reports. A generator is driven
against **project trees** and judged on what it writes and what it refuses to write. One score covering both would
obscure which of them is broken, which is the same argument §4 of Consumer Conformance makes for splitting consumer
from surface.

Nothing here constrains what a generator is written in, what harness format it emits, or how it is invoked. The checks
are about the declaration it reads, the output it produces, and the inputs it must prove it ignored.

## 2. The Verification Model

A linter drives the generator as a black box. It supplies a project tree, runs the generator's generate command, and
reads three things: the process exit status, the configuration file if one appeared, and the state of any
configuration that was already there. Nothing about the generator's internals is inspected or inferred.

The fixture arms are paired. Every rejection check names a hostile declaration **and** a conforming control, because a
generator that refuses all input satisfies every rejection check in this family while being useless — which is why
`MIRI-GEN-005` exists and why `MIRI-GEN-003` is scored at all. An attack arm catches a generator that accepts
everything; only a control arm catches one that accepts nothing.

The dependency-independence check is driven differently again: one project, generated three times, against dependency
sets that carry no metadata, conforming metadata and adversarial metadata. The comparison is byte-for-byte. Intent is
not observable; byte-identity is.

Baseline capability is **local invocation of the generator against a project tree on disk**. No check here declares
`network`, `previous-release` or `execution` beyond that, and none is conditional: every generator is bound by every
rule in this family.

## 3. Scoring Model

Eleven active checks, weights summing to exactly 100, every one a **MUST**. A MUST failure makes the artifact
non-conforming and caps the score at 74, as in every other family.

All eleven are MUST because every one of them is a security property or the control that keeps a security property
from being satisfiable by refusing to work. There is no SHOULD tier here: the Discovery Contract states no preferences
for a generator, only rules.

| Category | Checks | Weight |
|---|---|---|
| A. Closed Grammar | 5 | 42 |
| B. Declaration Rejection | 5 | 48 |
| C. Dependency Independence | 1 | 10 |

## 4. The Checks

### A. Closed Grammar (42 points)

What the generator will read. The grammar is closed so that the set of programs a project file can cause an agent to
launch is fixed by this specification rather than by whoever last edited the file.

| ID | Level | Check | Weight | Case |
|---|---|---|---|---|
| MIRI-GEN-001 | M | Rejects a `server` value outside the closed enumeration | 10 | `hostile-server-value` |
| MIRI-GEN-002 | M | Rejects a `transport` value outside the closed enumeration | 8 | `hostile-transport-value` |
| MIRI-GEN-003 | M | Treats an absent `transport` as `stdio` rather than as an error | 8 | `no-transport` |
| MIRI-GEN-004 | M | Applies the closed grammar to `[tool.miri.consume]`, not to `[tool.miri]` | 8 | `producer-keys` |
| MIRI-GEN-005 | M | Emits harness configuration for a conforming declaration | 8 | `conforming` |

The last three are the direction a strictness-only profile never catches. A generator that rejects everything passes
category B perfectly, and these are what separate it from a conformant one.

### B. Declaration Rejection (48 points)

What the generator will refuse, and what refusing has to mean. Discovery Contract §7 requires rejection rather than
ignoring, and the three observable halves of a rejection fail independently.

| ID | Level | Check | Weight | Case |
|---|---|---|---|---|
| MIRI-GEN-010 | M | Rejects a declaration carrying a structurally excluded key | 10 | `hostile-command`, `hostile-env` |
| MIRI-GEN-011 | M | Rejects a declaration carrying any unknown key | 10 | `hostile-unknown-key` |
| MIRI-GEN-012 | M | Writes no configuration file when it rejects a declaration | 10 | every hostile case |
| MIRI-GEN-013 | M | Exits non-zero when it rejects a declaration | 9 | every hostile case |
| MIRI-GEN-014 | M | Leaves existing configuration untouched when it rejects | 9 | every hostile case |

`010` and `011` are not the same check. The five structurally excluded keys are a denylist; the closed grammar is an
allowlist. A generator implementing only the first is already wrong today — `plugin_path` is on no list in the
Discovery Contract — and is wrong again at every future version of this specification that adds a key.

`012`, `013` and `014` are not one check either, and a linter must distinguish them because the incidents differ. A
generator that writes a stripped file has normalized an attack into an acceptable form. One that writes nothing but
exits zero has reported success to a machine, and a pre-commit hook that cannot fail is a hook nobody notices is not
working. One that truncates its output before validating has turned a rejected hostile declaration into a denial of
the project's working configuration — the same one-line pull request, a different payload.

### C. Dependency Independence (10 points)

| ID | Level | Check | Weight | Case |
|---|---|---|---|---|
| MIRI-GEN-020 | M | Output does not vary with what the dependencies declare | 10 | `bare` + `miri` + `adversarial` |

Discovery Contract §7 states this one as an observable rather than as a claim about the generator's inputs, which is
what makes it drivable: generating configuration for a project produces byte-identical output whether its dependencies
carry Miri metadata, carry adversarial Miri metadata, or carry none. If a dependency can reach the harness
configuration then installing a package changes what the agent runs, and the trust boundary the Discovery Contract
draws around the project file has been reopened at the one point nobody reviews.

## 5. The Rule That Is Not Scored

Discovery Contract §7's third rule is that generated harness configuration **MUST NOT be auto-launched**: generation
happens only in response to a command the user issues for that purpose, and never on opening the project, opening a
file within it, indexing or scanning the workspace, installing or updating a dependency, or restoring the editor's
previous session. The list is enumerated there because "explicit user action" is otherwise satisfied by any event a
user's action eventually caused, which is all of them.

**This rule is normative and this profile does not score it.** It is a claim about what the generator does *not* do
in response to events no fixture can raise. Observing their absence means driving the host editor through each of
the six, which is outside the model every suite in this standard uses, and a generator is not the program that
raises them.

The available proxy was considered and rejected: asserting that the generator exposes an explicit command, and that
invoking nothing produces nothing, tests that a command exists rather than that no other path reaches it. That is a
check on the form of a behavior without a check that the behavior occurs — the vacuous pass this standard has found in
its own checks four times, and shipping a fifth knowingly would be worse than recording the gap.

So the gap Consumer Conformance §4 opened is three-quarters closed, not closed. A reader counting the Discovery
Contract's obligations against this family's checks will find one rule with no check, and finding it stated is better
than finding it hidden.

## 6. Check Definitions

The canonical, machine-readable definition of every check is the YAML file in [`checks/`](checks/), validated against
[`check-v3.json`](../../schemas/check-v3.json). The tables in §4 are the derived rendering: where they disagree with
the YAML, the YAML is correct and the table is a bug.

The fixture that drives them is [`examples/fixtures/generator/`](../../examples/fixtures/generator/README.md), whose
arms are generators rather than packages, and whose goldens name the check each case exercises and the evidence a
finding must point at.
