# Miri Standard: Check Families

*Specification Version: 0.1-draft*  
*Status: Draft. Sections 3, 4 and 5 describe behavior that is proposed and not yet normative.*  
*Created: 2026*

The Miri Standard groups its checks into **families**. A family judges one kind of thing a project ships. The
families do not depend on each other: a project runs the ones that match what it ships, and no family requires
another.

This page says what each family judges, which families apply to a project, how their results are read together, and
when in a project's life each one runs. It is the map; each family's own checklist is the authority for its checks.

Much of what follows is settled. Section 2's MIRI-MCP is a proposal, and sections 3 and 5 state rules the standard
does not yet carry. Each is marked where it appears, and section 8 lists the open proposals.

## Contents

1. [The families at a glance](#1-the-families-at-a-glance)
2. [What each family judges](#2-what-each-family-judges)
3. [Which families apply to a project](#3-which-families-apply-to-a-project)
4. [Four kinds of project](#4-four-kinds-of-project)
5. [One verdict for a product that ships several artifacts](#5-one-verdict-for-a-product-that-ships-several-artifacts)
6. [When each family runs](#6-when-each-family-runs)
7. [Languages and implementations](#7-languages-and-implementations)
8. [Open proposals](#8-open-proposals)

## 1. The families at a glance

| Family | Subject | Active checks | Status |
|---|---|---|---|
| `MIRI-PY` | A built Python wheel | 43, of which 31 are MUST and 15 conditional | Developed |
| `MIRI-CLI` | A command-line program's argv, in any language | 43, of which 36 are MUST | Developed |
| `MIRI-MCP` | An MCP server's launch command or URL, in any language | 11 proposed | **Proposed** |
| `MIRI-SURFACE` | A discovery server that answers the Discovery Contract | 18, all MUST | Developed |
| `MIRI-CONSUMER` | A program that reads Miri metadata for an agent | 18, of which 17 are MUST | Developed |

Only `MIRI-PY` is tied to one language. The other four take a running program as their subject and probe it from
outside, so the language it is written in does not change what they ask.

## 2. What each family judges

### MIRI-PY: the wheel

`MIRI-PY` asks whether a wheel carries what an agent needs in order to use the package: the `agent-metadata/`
documents, runnable examples, identity, security metadata and deprecation records. Its subject is a file, which is
what separates it from the rest: the other families start a program and talk to it.

The family was written for a library that agents import. A tool that people and agents drive through a command line
or a server has no import API, and five of its MUST checks cannot be satisfied by one: `MIRI-PY-007` and `008` (the
SDK manifest and usage patterns), `014` (a quickstart), and `015` and `036` (runnable examples, and discovery
checked against the manifest). Proposal 31 would let a wheel declare `"artifact_kind": "tool"` and make those five
conditional on a library. Until it is accepted, a tool wheel fails them.

See the [Python Linter Checklist](python/linter-checklist.md).

### MIRI-CLI: any command-line program

`MIRI-CLI` asks whether an agent can drive a command line safely and keep it current. Its checks cover baseline
conventions, machine-readable output, identity and introspection, updates and changelog, deprecation coherence and
safety. Most of them run the program with flags the standard names, such as `--help`, `--version`, `--describe` and
`--json`, and read what comes back.

**The family is not Python-specific.** `MIRI-CLI-016` asks for the purl type of the real distribution channel, and
names `pkg:npm`, `pkg:cargo` and `pkg:golang` alongside `pkg:pypi`, with `pkg:generic` for a direct binary
download. The [CLI Lifecycle Specification](cli/cli-lifecycle-specification.md) covers private and internal CLIs in
the same structure as public ones. The Rust and Go folders plan *CLI conformance profiles*, which say how a
Rust-built or Go-built CLI meets this same specification; a profile helps a CLI pass `MIRI-CLI` and adds no family
of its own.

See the [CLI Linter Checklist](cli/linter-checklist.md).

### MIRI-MCP: any MCP server (proposed)

No family judges how an MCP server behaves. Proposal 33 would add `MIRI-MCP` for what an agent relies on when it
drives a server: honest tool labels, gates that hold, results that match their schemas, and a server that stays
inside its workspace. It would leave base protocol conformance to the MCP SDKs and to the MCP Inspector.

Its 11 proposed checks come in two levels. Level 1 applies to every server: annotations on every tool, a read-only
tool that changes nothing, an `outputSchema` that each structured result validates against, confinement of paths
and symlinks, untrusted text marked as untrusted, errors carrying the standard's codes, and, over HTTP, `Host` and
`Origin` checks with a token required off loopback. Level 2 applies to servers with gated tools, and is conditional:
a read-only server leaves those checks out of its score.

A server written in any language and shipping no command line would be judged on every check that applies to it.
One proposed check compares each tool's annotations against its command-line twin's `--describe` marks; that one is
conditional on the product also shipping a CLI.

### MIRI-SURFACE: what a discovery server answers

The [Discovery Contract](consumption/discovery-contract.md) defines the read-only operations an agent uses to read
the Miri metadata of installed packages. A **surface** is any program that answers those operations.
`MIRI-SURFACE`'s checks cover the envelope, absence and errors, boundaries, bounded answers, provenance and the
binding. Most of them check that the surface does *not* do something: execute the package it describes, fetch what
the metadata points at, or repair a document it could not parse.

`MIRI-SURFACE` judges **content**: what each operation must answer. `MIRI-MCP` would judge **behavior**: the
labels, gates, schemas and confinement of any server. A discovery server is an MCP server, so both would judge it,
and their checks do not overlap.

See [Surface Conformance](consumption/surface-conformance.md).

### MIRI-CONSUMER: the program that reads for an agent

`MIRI-CONSUMER` judges a program that reads Miri metadata on an agent's behalf. It is verified by **driving** that
program against the fixture set rather than by inspecting an artifact, because a consumer ships no document whose
shape could be checked.

See [Consumer Conformance](consumption/consumer-conformance.md).

## 3. Which families apply to a project

*Proposed in 35. The rule below is how the standard intends applicability to work; it is not yet normative.*

One rule covers every project. Look at what it ships, and run the family for each thing:

| If the project ships | Run | As |
|---|---|---|
| A Python wheel that agents import | `MIRI-PY` | a library, the default |
| A Python wheel that installs a command line or a server | `MIRI-PY` | a tool, once proposal 31 is accepted |
| A command-line program, in any language | `MIRI-CLI` | the program's argv |
| An MCP server, in any language | `MIRI-MCP` (proposed) | its launch command or URL |
| A server that answers the Discovery Contract | `MIRI-SURFACE`, as well as `MIRI-MCP` | its launch command |
| A program that reads Miri metadata for an agent | `MIRI-CONSUMER` | its launch command |

A family never runs because another one did.

**The open question is who decides.** A linter can be told which artifacts a product ships, it can be passed a flag
per run, or it can look for them. Each has a cost: a declaration can be missing or wrong, a flag makes the result
depend on who ran it, and discovery has to know where to look. The standard's position elsewhere is that an
artifact declares and a consumer computes, which argues for a declaration, and would make proposal 31's
`artifact_kind` and this declaration one mechanism rather than two. Proposal 35 asks for the ruling.

## 4. Four kinds of project

Each kind lists what the project ships and the subject each family takes. The families are the same ones; only the
subjects change.

### A wheel only

A Python library, with no command line and no server. `MIRI-PY` alone applies, and it judges the wheel as a
library. The subject is the built `.whl` file.

### A command line only

A command-line program with no MCP server, such as a Go or Rust binary or an npm package. `MIRI-CLI` alone applies,
and the subject is the program's argv: the linter starts the program, reads its `--describe`, its machine-readable
output and its error envelope, none of which depends on the program's language. If the command line happens to ship
as a Python wheel, that wheel also gets `MIRI-PY`, as a tool.

For the few details `--describe` cannot give, a subject may name a small standalone file. That file is never
`pyproject.toml`, which only Python projects have.

### An MCP server only

A server in any language with no command line. `MIRI-MCP` alone would apply, and would judge the server fully. The
cross-check against `--describe` leaves the score, because there is no command line to compare against; so do the
level 2 checks, if the server has no gated tools. The subject is the command that starts the server over stdio, or
its URL over HTTP.

### A command line and a server together

A command line and an MCP server over one core, installed from a Python wheel. People and agents drive such a
product rather than importing it.

| Family | Subject | Notes |
|---|---|---|
| `MIRI-PY` | The `.whl` file | As a tool: the five library MUSTs leave the score, once proposal 31 is accepted |
| `MIRI-CLI` | The console script's argv | The same checks as a command line on its own |
| `MIRI-MCP` | The server's launch command | Level 1 for every server, level 2 where tools are gated, plus the cross-check |
| `MIRI-SURFACE` | The server's launch command | Only when that server answers the Discovery Contract |

A product may ship more than one server. A producer server whose tools write into a project is gated, and would
take `MIRI-MCP` level 2. A read-only discovery server takes level 1 and all of `MIRI-SURFACE`.

## 5. One verdict for a product that ships several artifacts

*Proposed in 35. Not yet normative.*

A product of the last kind is judged by up to four families. The proposal is that **each family keeps its own score
and grade, and no blended number is ever reported**. The consumption profiles already argue this way for their own
two scales: a single score "would not say which one is broken"
([Consumption README](consumption/README.md)). When a wheel reaches Gold beside a server with a broken gate, the
report shows both, and the maintainer knows which artifact to fix.

From separate grades, a gate follows. The proposal is that **a build fails when any applicable family reports a
MUST failure**. A family that reports `undetermined`, because a MUST could not be assessed in that run, does not
fail the gate: the [CLI Linter Checklist](cli/linter-checklist.md) already states that `undetermined` is not
non-conformance. The grade is still printed, so that nobody reads it as a pass.

## 6. When each family runs

A family runs at three stages, and what it can decide depends on what the run is given. The standard names the
capabilities a check may require beyond static inspection: `network`, `previous-release` and `execution`. A check
that needs one it was not given is **forfeited and reported**, never silently skipped, and a forfeited MUST leaves
conformance `undetermined`.

| Stage | What the run has | What it settles |
|---|---|---|
| The development loop | Baseline inspection only | The checks that read the artifact as built |
| The CI gate | Baseline, and the build's own artifacts | The same, failing the job on a MUST failure |
| The release | `previous-release`, `network`, and `execution` where a container makes it safe | Deprecation coherence against the last release, declared URLs and advisories, and examples that actually run |

For `MIRI-PY` there is a fourth distinction, because the standard describes a producer as well as a judge. The
`agent-metadata/` documents are generated at build time from the package's own sources, and the family then reads
them. For `MIRI-CLI`, `MIRI-MCP` and `MIRI-SURFACE` nothing is generated: a command line's `--describe` and a
server's annotations are the product's own work, and the family only reads them.

## 7. Languages and implementations

Four of the five families probe a running program: they start it, send it arguments or MCP requests, and read what
comes back. That probing works the same in every language, so one linter can judge a Go command line or a
TypeScript server as readily as a Python one. Only `MIRI-PY` reads a language-specific artifact.

This gives a rule for where linters live. A new language needs a linter for **its own artifacts**, such as a crate
linter for Rust agent metadata or a module linter for Go. It does not need its own implementation of `MIRI-CLI`,
`MIRI-MCP` or `MIRI-SURFACE`, because those families already work from outside the program, and a second
implementation would add nothing a Rust or Go product needs while drifting from the first. The standard's own
experience is that implementations drift from the specification when nothing holds them together: the error codes
of one implementation have already diverged from the table in the CLI specification (proposal 30).

## 8. Open proposals

The standard owns the families: the IDs, definitions, levels and conditions. Six proposals are open, filed by the
maintainers of the reference linter after an audit of how fairly it can judge other projects.

| Proposal | What it would settle |
|---|---|
| [30](https://github.com/miri-whl/miri-standard/issues/30) | The five error codes are a floor, and how a tool adds documented codes of its own |
| [31](https://github.com/miri-whl/miri-standard/issues/31) | A declared `artifact_kind`, and five `MIRI-PY` checks conditional on a library |
| [32](https://github.com/miri-whl/miri-standard/issues/32) | `cli-describe-v2`, with `uses_model`, `open_world` and `error_codes` |
| [33](https://github.com/miri-whl/miri-standard/issues/33) | `MIRI-MCP`, a family for any MCP server |
| [34](https://github.com/miri-whl/miri-standard/issues/34) | The umbrella: the order the five are needed in |
| [35](https://github.com/miri-whl/miri-standard/issues/35) | Which families apply to a product, one grade per family, and the gate |

Two smaller points travel with them. A lint report SHOULD record the SHA-256 and filename of the artifact it
judged, so that two reports can be tied to the same bytes; `lint-report-v1`'s `artifact` object is open and
declares no properties at all today. And the error code table lives in the CLI specification, where a server that
ships no command line would still be bound by it; proposal 33 asks whether to cite it from there or to move it to
a section both families can share.
