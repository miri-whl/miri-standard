# MCP Standards

Specifications for making an MCP server legible and safe to drive, for any agent that reads what its tools say
about themselves and then calls them. The counterpart, for a server, of the [CLI standards](../cli/) and the
[Python packaging standards](../python/).

## Overview

The Model Context Protocol already says how a server and a client talk. It does not say whether a server's
declarations are **true**, and nothing checks that they are. A tool marked read-only can run the project's build
code, a tool can publish an output schema and return something else, a gate can report a refusal after it has
already written, and a conforming MCP implementation underneath all three.

That gap is what `MIRI-MCP` judges. The family is behavioral: every rule is decided by starting the server,
reading what it declares, calling tools, and observing a workspace directory. Nothing is decided by reading the
server's source, so a server written in any language is judged the same way and on the same scale.

## Scope

**In scope**, the four things an agent relies on before and during a call:

- **Honest labels.** The four MCP tool annotations are declared on every tool, they agree with the command-line
  twin's describe marks where one exists, and a tool marked read-only really does change nothing.
- **Results and errors.** Every tool publishes an `outputSchema` and honors it, and a failure carries a machine
  code from [The Error Envelope](../error-envelope.md) rather than a traceback.
- **Confinement.** Paths outside the workspace are refused, symbolic links included; text the server did not
  write is marked as untrusted; an HTTP transport validates `Host` and `Origin` and requires a token off
  loopback.
- **Gated tools.** Where a tool writes, runs the project's code, or spends, the plan-and-token gate holds:
  refusing without a token and changing nothing, and binding the token to one use, an expiry, the call's
  arguments, and the inputs the person was shown.

**Out of scope**, base protocol conformance: initialization, JSON-RPC framing, capability negotiation. Those are
the protocol's own, enforced by the official SDKs and verifiable with the MCP Inspector, and checking them again
here would duplicate work already done without telling an agent anything it needs.

Also out of scope: the content a discovery server answers with, which belongs to
[`MIRI-SURFACE`](../consumption/surface-conformance.md). A discovery server served over MCP is judged by both
families, and their checks do not overlap: one judges behavior, the other judges content.

## Documents

- **[MCP Server Conformance](mcp-conformance.md)** - the normative specification: what a server owes an agent
  that drives it, in seven sections, including the rule that binds the linter rather than the artifact.
- **[Linter Checklist](linter-checklist.md)** - the eleven numbered checks with weights summing to 100, the
  scoring model, the baseline, and the two conformance profiles.
- **[Check definitions](checks/)** - one YAML file per check, governed by
  [`check-v3.json`](../../schemas/check-v3.json). These are the canonical source of truth a linter implements by
  ID; the checklist table is the derived rendering.

## Status

The family is **new at 0.10.0**. Its fixture suite landed immediately afterwards: `greetmcp`, three arms from
one byte-identical implementation, with a golden for every one of the eleven checks. Building it showed that
three rules — §3.2's agreement with a command-line twin, §5.2's marking of relayed text, and §6.2's binding of a
token to the files a plan read — were not mechanically decidable as written, because each could be satisfied by
declaring nothing. All three are now closed, and each is closed the same way: the thing a linter needs is
declared, and silence is distinguished from an answer. The checklist records the one clause that remains
normative and ungraded.

Proposed by the reference linter's maintainers as
[issue 33](https://github.com/miri-whl/miri-standard/issues/33), after an audit of servers already in use found a
tool marked read-only that ran the project's `setup.py`, and no tool anywhere publishing an `outputSchema`.
