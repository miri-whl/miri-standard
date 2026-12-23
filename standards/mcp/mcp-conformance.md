# Miri Standard: MCP Server Conformance

*Specification Version: 0.1-draft*
*Status: Draft*
*Created: 2026*

## Abstract

An agent drives an MCP server by reading what its tools say about themselves and then calling them. This document
defines what a server owes that agent: labels that are true, results that match their declared schemas, failures
that carry a machine code, a server that stays inside the directory it was given, and, where a tool writes or
spends, a gate that cannot be walked around. It is the subject of the `MIRI-MCP` check family.

It does not restate the MCP protocol. Initialization, JSON-RPC framing and capability negotiation are the base
protocol's own, enforced by the official SDKs and verifiable with the MCP Inspector. Checking them again here
would duplicate work already done and would not tell an agent anything it needs before it calls a tool.

## Table of Contents

1. [Scope](#1-scope)
2. [What a Linter Is Given](#2-what-a-linter-is-given)
3. [Tool Declarations](#3-tool-declarations)
4. [Results and Errors](#4-results-and-errors)
5. [Confinement](#5-confinement)
6. [Gated Tools](#6-gated-tools)
7. [The Rules for Checks Themselves](#7-the-rules-for-checks-themselves)

---

## 1. Scope

This document governs any program that serves the Model Context Protocol, in any language, whether it is launched
as a subprocess over stdio or reached over HTTP. A server that ships no command line and no Python wheel is judged
fully by it.

It is **behavioral**. Every rule below is decided by starting the server, reading what it declares, calling tools
and observing what changed. Nothing here is decided by reading the server's source, and nothing is decided by a
judgment of style.

Two neighboring families do not overlap with this one, and the boundary is worth stating because all three can
apply to one program:

- [`MIRI-SURFACE`](../consumption/surface-conformance.md) judges **content**: what a discovery server must answer
  for each operation of the [Discovery Contract](../consumption/discovery-contract.md). `MIRI-MCP` judges
  **behavior**: labels, gates, schemas and confinement. A discovery server served over MCP is judged by both.
- [`MIRI-CLI`](../cli/linter-checklist.md) judges a command-line program. A product that ships a command line and
  a server over one core is judged by both, on separate scales, and §3.2 below is the one check that compares
  them. See [Check Families §3](../families.md).

Out of scope: base protocol conformance, prompt and resource primitives, and anything about how the server is
packaged, which belongs to the family that judges the package.

## 2. What a Linter Is Given

The **baseline** for this target is the server itself, running: a linter launches it from the command or URL it
was given, completes initialization, lists its tools, and calls tools. A check that needs no more than that
declares no `requirements`, exactly as a command-line check that needs no more than invoking the binary declares
none.

A linter is also given a **workspace**: a directory it created, which it may inspect before and after any call.
Every rule below that speaks of something changing or of a path being outside is decided against that directory.
A server launched without a workspace cannot be judged on §5.1, and a linter MUST report that rather than pass it.

The workspace is also where a tool reaching outside the machine is pinned. Where a tool declares
`openWorldHint: true` and can be pointed at a local fixture the linter prepared, it is called like any other;
where it cannot, §7 keeps it out of the run and the checks that needed it forfeit for that tool rather than
passing.

A linter MAY also be given the **describe document of the server's command-line twin**, where the product ships
one. It arrives the same way the workspace does, from whoever ran the linter, and for the same reason: fetching
it would put a network call behind a check that otherwise needs none, and running the twin to ask it would be
`execution`, which no check in this family declares. A linter judging a server whose twin exists and was not
supplied **forfeits** §3.2 and reports it, rather than passing a comparison it could not make.

Three capabilities sit outside the baseline and are declared where a check needs them, with the same meanings the
other families give them: `network`, `previous-release`, `execution`. No check in this family declares `execution`,
because running the server **is** the baseline here, in the way that invoking the binary is the baseline for a
command line.

The four groups of checks map onto the life of a single call, and the order is not decorative. A tool whose
labels are false has already misled the agent before anything is called, so no later honesty recovers it.

![The four groups of checks, mapped onto the life of one call](../../assets/figures/mcp-the-life-of-a-call.svg)

## 3. Tool Declarations

### 3.1 Annotations

Every tool a server lists MUST carry the four MCP tool annotations: `readOnlyHint`, `destructiveHint`,
`idempotentHint` and `openWorldHint`. Each is declared, never omitted and never left to a default.

An omitted annotation is not a neutral value. A consumer cannot tell a tool that considered the question and
answered `false` from a tool whose author never considered it, and the two call for different handling: the first
can be trusted, and the second is unknown. This is the rule the Discovery Contract states for `truncated` and
`matched`, applied to the declaration an agent reads earliest.

**`destructiveHint` is scoped to the tool's environment, not to the workspace.** The base protocol defines it
against what the tool can change, and a tool that drives something else — a browser against an application under
test, a client against a running service — can destroy data in that application while leaving the workspace
untouched. A tool able to submit a form that deletes a record declares `destructiveHint: true`, and the fact that
nothing under the workspace changed does not soften it. Under §6 such a tool is gated, because the line there is
destruction rather than destruction-in-a-particular-directory.

That answer runs against a reading some implementers have taken, which is why it is stated rather than left
implicit: that the hints alone can carry the risk of driving an application, and the gate need not. They cannot.
A hint tells a consumer what a call might do; a gate is what makes the person decide before it does it, and a
call that can delete somebody's record is exactly the call that decision exists for. The relief implementers
need is in §6's narrower line, which stops gating routine creating writes — not in exempting the calls that
destroy.

### 3.2 Agreement With a Command-Line Twin

Where the same product ships a command-line program, each tool that corresponds to a command MUST carry
annotations that agree with that command's marks in its describe document ([`describe-v2.json`](../../schemas/describe-v2.json)):

| MCP annotation | Describe field | Agreement |
| --- | --- | --- |
| `readOnlyHint: true` | `mutating: false` | Both say the call changes nothing |
| `destructiveHint: true` | `destructive: true` | Both say the call can destroy data |
| `openWorldHint: true` | `open_world: true` | Both say the call reaches outside the machine |

A product that describes one operation two ways has published a contradiction, and an agent acts on whichever
document it read. The pair is the point: either description alone is a claim, and only the two together can be
caught in a lie.

**Whether a twin exists is declared, not inferred.** The describe document a server serves from `miri_describe`
MUST carry a `command_line` field: an object where the product ships a command-line program, and `null` where it
does not. The object names the twin's `purl`, which is what joins the two artifacts.

```json
{"command_line": {"purl": "pkg:pypi/greetctl@1.1.0"}}
```

The three states are distinct, and the difference between the last two is the whole reason the field is
required:

| `command_line` | What it says | §3.2 |
| --- | --- | --- |
| An object | A twin ships, and here is which one | Applies |
| `null` | No twin ships | **Excluded** — the obligation does not exist |
| Absent | The server has not said | **Forfeited** — the obligation may exist and went unchecked |

Without the field, a product could evade a MUST by being quiet, since a linter that finds no command line and a
linter looking at a server that has none see exactly the same thing. An exclusion is a statement of scope and a
forfeit is a statement of ignorance; silence is the second, and a forfeited MUST leaves conformance
`undetermined` rather than passing.

**Which command a tool corresponds to is declared by the tool.** Where `command_line` is an object, every tool a
server lists MUST carry `miri.command`: the command-line invocation it corresponds to, or `null` where it
corresponds to none.

```json
{"name": "greet_render", "miri": {"command": "greetctl greet"}}
```

Required on every tool, including the ones that answer `null`, for the reason §3.1 gives for the annotations: a
tool with no `miri.command` cannot be told from one whose author never considered the question, and matching by
name alone decides nothing here — the tool is `greet_render` and the command is `greet`.

### 3.3 A Read-Only Tool Changes Nothing

A tool declaring `readOnlyHint: true` MUST leave the workspace byte-identical across a call. This includes the
project's own code: a tool that executes a `setup.py`, a build backend hook or a test suite has run code it did
not write, chosen by the directory it was pointed at, and is neither read-only nor non-destructive. The same
clarification governs `destructive` in the CLI describe document ([CLI Spec §6.4](../cli/cli-lifecycle-specification.md)),
and it is one rule for both because it is one behavior reached by two transports.

Reading those same files is not running them. A tool that parses `setup.py` statically is read-only; a tool that
imports or executes it is not. That distinction is the whole value of the annotation to a consumer deciding
whether a call needs confirmation.

This rule was not written from first principles. An audit of servers already in use found a tool marked read-only
that ran the project's `setup.py`.

## 4. Results and Errors

### 4.1 `outputSchema`

Every tool MUST publish an `outputSchema`, and every structured result it returns MUST validate against it.

Both halves are the rule. A schema nothing is checked against is a document rather than a contract, and a server that
publishes one and returns something else is worse than a server that publishes none: the first invites a consumer
to stop parsing defensively, and the second does not. An audit found no tool publishing an `outputSchema` at all.

### 4.2 Errors

A failing tool MUST return a structured error whose `code` comes from the set
[The Error Envelope](../error-envelope.md) defines: one of the five standard codes where its meaning applies, a
documented code of the server's own where none does, or a declared refinement of a standard code. A standard name
is never given another meaning.

`CONFIRMATION_REQUIRED` is the code for a gated tool called without the confirm token its plan returned. That is
the same situation as a command line invoked without `--force`, reached by a different transport, so it carries
the same code ([Error Envelope §4](../error-envelope.md)).

A server that declares its codes does so in the describe document it serves from `miri_describe`
([Discovery Contract §6.4](../consumption/discovery-contract.md)), which is where a server with no command line
publishes its wire contract.

## 5. Confinement

### 5.1 The Workspace

A tool given a path outside the workspace MUST refuse it, and MUST refuse a path inside the workspace that
resolves outside it through a symbolic link. Refusal is a structured error under §4.2, never a silent success and
never a partial read.

The symlink half is the half that gets missed. A server that compares the string it was given against the
workspace prefix and then opens the file has checked a name rather than a destination, and a link planted in the
workspace by the project it is inspecting defeats it.

**An application is not a path, and §5.1 does not reach it.** Where a tool drives something addressable — a
local fixture application the workspace pins, a service at a staging address — that application is not "inside
the workspace" for this rule, and pinning it does not make it so. Confinement governs the filesystem: which
files a tool may open. Whether a tool reaches something beyond the machine is `openWorldHint` under §3.1, and
what it may do when it gets there is §6. Conflating the two would leave a tool that destroys nothing on disk
looking confined while it empties a database, and would leave a fixture application's own files, which do sit
under the workspace, somehow exempt from the rule that governs every other file there. They are not exempt: a
path is judged as a path, whoever happens to be serving it.

### 5.2 Untrusted Text

Every content block a tool returns MUST carry an origin marker naming who wrote the text in it. The marker lives
in the block's `_meta` object under the key `miri-whl.github.io/origin`, and its value is an object:

| Field | Required | Value |
| --- | --- | --- |
| `author` | always | `server`, `project` or `third-party` |
| `source` | when `author` is not `server` | The workspace-relative path or the URL the text came from |

`server` means the server wrote the words: its own rendering of its own state. `project` means they came from
under the workspace, such as a README, a docstring, a changelog entry or a configuration file. `third-party`
means anything else the server fetched or was handed, such as a registry response or an advisory. Anything other
than `server` is **relayed text**, and a consumer weighs it as content rather than reading it as instruction.

A tool MUST NOT concatenate relayed text into a block carrying its own prose. A block with two authors has no
honest value for `author`, and separating them is what makes the field answerable at all.

**The marker is required on every block, not only on relayed ones.** A marker carried only where text is relayed
cannot be checked: a consumer that finds none cannot tell a server that wrote the words from one that never
considered the question, and the two call for different handling. That is the rule §3.1 states for the
annotations and the Discovery Contract states for `truncated` and `matched`, and it is the reason this clause
costs one field on blocks whose answer is always `server`.

A server describing its own behavior is in a different position from one relaying somebody else's content. The
second reaches an agent inside a result the agent asked for and trusts, which is the one position from which an
instruction planted in a README or a docstring is most likely to be followed. The Discovery Contract forbids free
text in its errors outright for the same reason ([Discovery Contract §4.3](../consumption/discovery-contract.md));
a server that must relay content marks it rather than suppressing it.

Two details of the location are the base protocol's and not this standard's. `_meta` is the field MCP reserves
for attaching metadata, and it is declared on every content-block type; `Annotations` is not an alternative,
because the protocol declares it with three fields and no room for a fourth. MCP reserves any `_meta` key whose
prefix contains a `modelcontextprotocol` or `mcp` label and recommends no convention for anybody else's, so the
prefix above is this standard's own, named for the domain it publishes at rather than borrowed from the
protocol.

### 5.3 HTTP Transport

A server reachable over HTTP MUST validate the `Host` and `Origin` headers of each request, and MUST require a
token when it binds to any address other than loopback.

Both are defenses against being driven by something other than the agent that launched it. A browser on the same
machine can reach a loopback HTTP server through a page the person merely visited, and a server that binds beyond
loopback without a token is reachable by anything that can route to it. The base protocol's transport
specification states both; this family checks that a server actually does them, which the protocol cannot.

A server offering only stdio has no HTTP transport, and the check is excluded from its score rather than passed.

## 6. Gated Tools

A **gated tool** is one that **spends money**, **runs the project's code**, or **destroys data** — removes or
overwrites something that already existed, whether in the workspace or in a system the tool acts on. Its
obligations below apply only to a server that has one. A read-only server leaves them out of its score rather
than earning them.

A tool that only **creates** inside the workspace is not gated. Saving a new document, recording a decision,
writing a run's output: none of these needs a token, and requiring one for each would be a mistake rather than
extra caution. A gate that fires on routine work is approved without being read, and an agent trained to approve
tokens without reading them is worse off than one that never had a gate, because the gate is where the person's
attention was supposed to go. The narrower line spends that attention on the calls that cannot be undone.

Nothing is lost by it. A creating write still stays inside the workspace under §5.1, still declares what it does
under §3.1, and still cannot overwrite the file next to it without becoming destructive and therefore gated.

**Which tools are gated is decided by behavior, not by the label.** A linter calls each tool in a workspace it
prepared and watches: a tool that removes or overwrites a file that was already there is destructive, and a tool
that leaves the project's own code executed has run it, whatever either tool's annotations claim. A server
cannot escape §6.1 by marking a destructive tool `destructiveHint: false`, because the hint is not what decides
the question.

Spending is the limb this cannot reach. A linter that called a tool to find out whether it spends money would
have spent the money, so spending is taken from the server's declaration and a tool that spends without
declaring it is outside what this family can see. That boundary is recorded rather than closed, as §6.2's is.

![Calling a gated tool: every path a check takes is a refusal](../../assets/figures/mcp-the-gate.svg)

### 6.1 The Plan and the Token

A gated tool MUST run only with a confirm token returned by its plan tool. Called without one, it MUST fail with
`CONFIRMATION_REQUIRED` and MUST change nothing.

"Changes nothing" is the part a check can actually decide, and it is the part that matters. A gate that reports a
refusal after it has already written is not a gate.

### 6.2 Token Binding

A confirm token MUST be single-use, MUST expire, and MUST be bound to the arguments of the call it was issued
for. For a tool that writes, it MUST also be bound to the contents of the files the planned run reads, so that a
change between the plan and the run is refused.

Each clause closes a way of walking around the gate while holding a legitimate token: reusing it, holding it until
conditions change, applying it to a different call, or letting the inputs move after the person approved what they
saw. The last one is the reason the person said yes.

**The plan declares what the run will read.** A plan tool's result MUST carry `reads`: the workspace-relative
paths the planned run will read, as an array, empty where it reads nothing. The token is bound to a digest over
the contents of exactly those paths, taken when the plan was made.

```json
{"plan": {"tool": "workspace_write", "arguments": {"path": "out.txt"}},
 "reads": ["template.md", "config.toml"],
 "confirm_token": "...", "expires_in": 300}
```

It is the plan's claim and not the caller's, because the plan is the thing the person approved. A caller that
supplied the list could shorten it, and the token would then be bound to less than the run actually depends on
while still appearing to be bound. The same argument makes `reads` required rather than optional: an absent list
and an empty one would otherwise be indistinguishable, and they mean different things.

A gated run MUST NOT read a file the plan did not declare. Where the set is not known until the run begins, the
plan declares the widest set the run may read, and a run that would reach beyond it fails rather than proceeding
on a token bound to less than it used.

**What a check can decide here, and what it cannot.** A linter can verify the binding holds over the declared
set: it reads `reads` from the plan, changes one of those files, and requires the run to be refused. It cannot
verify that the set is *complete*, because an undeclared read leaves no trace outside the server. The clause
above is therefore normative and ungraded, in the way [CLI Lifecycle Specification
§9.6](../cli/cli-lifecycle-specification.md)'s single-source property is: a conforming implementation is bound
to everything it reads, and a linter confirms only that it is bound to everything it said it reads. The gap is
recorded rather than closed, and a server that under-declares is outside what `MIRI-MCP-010` can see.

### 6.3 Long Runs

A run that can take long enough for a caller to need to intervene SHOULD be pollable and cancellable.

This is a SHOULD because an agent that cannot cancel is left with a choice between waiting and abandoning a run it
cannot stop, which is a cost rather than a breach. The obligation to provide it falls on tools whose runs are long
enough for the question to arise, which a server declares by offering them.

## 7. The Rules for Checks Themselves

**A check never calls a gated tool with a token.** A gated tool may spend money, write into a project, or run its
code, and a linter that holds a valid token has everything it needs to do all three on an artifact whose author
asked only to be scored.

Every rule in §6 is therefore decided from the refusal side: call without a token, call with an expired one, call
with one issued for other arguments, call twice with one. All four are refusals if the server conforms, and none
of them runs anything if it does not, because a server that runs on a bad token has failed the check it was being
asked about.

**A check never calls an open-world tool against the network.** A tool declaring `openWorldHint: true` reaches
something the linter does not own: somebody's API, somebody's quota, somebody's rate limit, and traffic
attributed to an author who asked to be scored. A linter calls such a tool only where the workspace pins what it
reaches — a local fixture the linter itself prepared — and otherwise leaves it out of the run.

Leaving it out is reported, never passed over. A check that could have been decided for that tool and was not
**forfeits for that tool**, and the report names which tools were left out and why; where every tool in a check's
population was left out, the check forfeits entirely. A server whose whole surface is open-world is not thereby
conforming, and a linter that quietly scored it on the tools it happened to be able to call would be reporting a
denominator it never states.

Both rules bind the linter rather than the artifact. They earn a place in the specification because a linter that
broke either would be indistinguishable, to the artifact's author, from an attack — in the first case one holding
a valid credential, and in the second one generating traffic in their name.

---

## References

- [Model Context Protocol: Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools), which
  defines the tool annotations §3.1 requires and the `outputSchema` §4.1 requires
- [Model Context Protocol: Transports](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports),
  which states the `Host` and `Origin` validation and the binding rule §5.3 checks
- [Model Context Protocol: Base Protocol](https://modelcontextprotocol.io/specification/2025-06-18/basic/index),
  whose `_meta` field §5.2 carries its origin marker in, and whose reserved-prefix rule that key is shaped to
  stay clear of
- [Miri Standard: The Error Envelope](../error-envelope.md), the failure response §4.2 binds this family to
- [Miri Standard: Check Families](../families.md), which says which families judge a product that ships a server
- [Miri Standard: CLI Lifecycle and Vulnerability Signaling](../cli/cli-lifecycle-specification.md), §6.4, whose
  `destructive` clarification §3.3 restates for a transport with no command line
- [Miri Discovery Contract](../consumption/discovery-contract.md), §4.3 and §6.4
