# Consumption Standards (v0.3)

The producer standards (`standards/python/`, `standards/cli/`, `standards/mcp/`) define what an artifact must
**ship**. This suite —
new in **0.3-draft** — defines how an agent **consumes** what was shipped: how it discovers the metadata at decision
time, what it reads for a given task, and what a conformant consumer is. It closes the producer→consumer loop the
first three review rounds kept flagging.

The suite is deliberately disciplined: it specifies **mechanisms, never benefits**. Whether consuming this metadata
improves agent outcomes is an empirical question with a pre-registered experiment attached; no normative text here
asserts effectiveness. The consumption *mechanism* is nonetheless a prerequisite — the experiment cannot run without
it, and the standard cannot say what makes the producer metadata worth shipping until the consumption contract exists.

## Documents

- [Discovery Contract](discovery-contract.md) — how a consumer obtains a package's MIRI metadata at decision time: a
  transport-agnostic metadata-query contract, with an MCP context server as its first binding.
- [Consumption Map](consumption-map.md) — the task-to-document reading contract: per agent task, what to read and in
  what order, what not to do, and an audit of what every metadata element is for.
- [Consumer Conformance](consumer-conformance.md) — what a conformant consumer is: 18 numbered `MIRI-CONSUMER`
  checks weighted to 100, verified by **driving** a consumer against the fixtures rather than by inspecting an
  artifact.
- [Surface Conformance](surface-conformance.md) — what a conformant metadata-query surface is: 18 numbered
  `MIRI-SURFACE` checks weighted to 100.
- [Generator Conformance](generator-conformance.md) — what a conformant harness-configuration generator is: 11
  numbered `MIRI-GEN` checks weighted to 100, driven against project trees rather than against packages.
- [Agent Integration Contract](agent-integration-contract.md) — the triggers that start a task, and the Claude Code
  binding.

One profile per actor: the contract binds three programs that fail differently, and a single score would not say
which one is broken. A consumer emits no responses, so it cannot be held to the shape of one; a surface makes no
decisions, so it cannot be held to a verdict; a generator answers nothing at all, and is judged on what it writes,
what it refuses to write, and what it leaves alone.

## Fixtures

[`examples/fixtures/`](../../examples/fixtures/) holds five suites. This one's arms are variants of a trivial
package — **identical source, different shipped metadata**: a `bare` variant (the honest-degradation baseline), a
conforming `miri` twin, and an `adversarial` twin whose metadata forges envelope signals, claims symbols that do
not exist, pads its index to defeat a cap, and carries injection text. Source identity is enforced mechanically by
the build script, and `tools/validate_fixtures.py` asserts each attack is still live, so the checks written
against them cannot quietly become vacuous.

The generator family is driven from the same directory by a different kind of arm:
[`consuming-project/`](../../examples/fixtures/consuming-project/README.md) holds the project declarations and
[`generator/`](../../examples/fixtures/generator/README.md) the twelve `greetgen` arms run against them.

## Origin

This suite grows out of the panel-reviewed
[Consumption Specification RFC](../../proposals/20260821-consumption-specification.md). The RFC's Open Questions and
the panel's must-fixes (a real wire contract, not one tool's behavior; the task map split into normative order vs
informative heuristics; the verification recipe reshaped to a safe pointer; the circularity firewall) are being worked
into these documents as they are drafted.
