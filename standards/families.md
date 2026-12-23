# Miri Standard: Check Families

*Specification Version: 0.3-draft*  
*Status: Draft. Sections 3 and 5 became normative at 0.10.0, and `MIRI-MCP` was defined in the same release.*  
*Created: 2026*

The Miri Standard groups its checks into **families**. A family judges one kind of thing a project ships. The
families do not depend on each other: a project runs the ones that match what it ships, and no family requires
another.

This page says what each family judges, which families apply to a project, how their results are read together, and
when in a project's life each one runs. It is the map; each family's own checklist is the authority for its checks.

All six families below are defined. Sections 3 and 5 state rules the standard
does not yet carry. Each is marked where it appears, and section 8 lists the open proposals.

## Contents

1. [The families at a glance](#1-the-families-at-a-glance)
2. [What each family judges](#2-what-each-family-judges)
3. [Which families apply to a project](#3-which-families-apply-to-a-project)
4. [Four kinds of project](#4-four-kinds-of-project)
5. [One verdict for a product that ships several artifacts](#5-one-verdict-for-a-product-that-ships-several-artifacts)
6. [When each family runs](#6-when-each-family-runs)
7. [Languages and implementations](#7-languages-and-implementations)
8. [Proposals, settled and open](#8-proposals-settled-and-open)

## 1. The families at a glance

| Family | Subject | Active checks | Status |
|---|---|---|---|
| `MIRI-PY` | A built Python wheel | 43, of which 31 are MUST and 15 conditional | Developed |
| `MIRI-CLI` | A command-line program's argv, in any language | 43, of which 36 are MUST | Developed |
| `MIRI-MCP` | An MCP server's launch command or URL, in any language | 11 | Draft |
| `MIRI-SURFACE` | A discovery server that answers the Discovery Contract | 18, all MUST | Developed |
| `MIRI-CONSUMER` | A program that reads Miri metadata for an agent | 18, of which 17 are MUST | Developed |
| `MIRI-GEN` | A tool that writes agent-harness configuration from a project declaration | 11, all MUST | Draft |

![Each artifact a project ships, and the family that judges it](../assets/figures/families-map.svg)

Only `MIRI-PY` is tied to one language. The other five take a running program as their subject and probe it from
outside, so the language it is written in does not change what they ask. `MIRI-PY` is also the only one that reads
a **file**; the rest start something and watch it.

Note the one artifact with two arrows. A discovery server is judged by `MIRI-SURFACE` for what it **answers** and
by `MIRI-MCP` for how it **behaves**, and the two sets of checks do not overlap.

## 2. What each family judges

### MIRI-PY: the wheel

`MIRI-PY` asks whether a wheel carries what an agent needs in order to use the package: the `agent-metadata/`
documents, runnable examples, identity, security metadata and deprecation records. Its subject is a file, which is
what separates it from the rest: the other families start a program and talk to it.

The family was written for a library that agents import. A tool that people and agents drive through a command line
or a server has no import API, and five of its MUST checks cannot be satisfied by one: `MIRI-PY-007` and `008` (the
SDK manifest and usage patterns), `014` (a quickstart), and `015` and `036` (runnable examples, and discovery
checked against the manifest). Since 0.10.0 a wheel declares `"artifact_kind": "tool"`, and those five are
conditional on a library: a tool wheel excludes them from its score rather than failing them.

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

### MIRI-MCP: any MCP server

[`MIRI-MCP`](mcp/linter-checklist.md) judges what an agent relies on when it drives a server: honest tool labels,
gates that hold, results that match their schemas, and a server that stays inside its workspace. It leaves base
protocol conformance to the MCP SDKs and to the MCP Inspector, which already cover it.

Its 11 checks come in two profiles. **Core** applies to every server: all four annotations on every tool, a
read-only tool that changes nothing, an `outputSchema` that each structured result validates against, confinement
of paths and symlinks, relayed text marked as untrusted, failures carrying the standard's codes, and, over HTTP,
`Host` and `Origin` validation with a token required off loopback. **Full** adds the gated-tool checks, which are
conditional: a read-only server leaves them out of its score rather than earning them.

The family is **behavioral**, not static. Every rule is decided by starting the server, reading what it declares,
calling tools, and comparing a workspace before and after, so a server written in any language and shipping no
command line is judged fully and on the same scale as any other. One check compares each tool's annotations
against its command-line twin's describe marks; that one is conditional on the product also shipping a CLI.

Five of the eleven are conditional, more than any other family carries, because what a server offers varies more
than what a wheel or a command line offers. A read-only stdio server with no command-line twin is scored on 6
checks worth 57 points, and its report says so.

**Every check in this family has a fixture** as of 0.11.0. `greetmcp` ships three arms from one byte-identical
implementation, so a claimed detection can be shown rather than asserted — and building it is what found three
rules that were not mechanically decidable as written, each of which a server could have satisfied by declaring
nothing. A family argued rather than demonstrated is a family nobody has tried to run.

See the [MCP Linter Checklist](mcp/linter-checklist.md) and
[MCP Server Conformance](mcp/mcp-conformance.md).

### MIRI-SURFACE: what a discovery server answers

The [Discovery Contract](consumption/discovery-contract.md) defines the read-only operations an agent uses to read
the Miri metadata of installed packages. A **surface** is any program that answers those operations.
`MIRI-SURFACE`'s checks cover the envelope, absence and errors, boundaries, bounded answers, provenance and the
binding. Most of them check that the surface does *not* do something: execute the package it describes, fetch what
the metadata points at, or repair a document it could not parse.

`MIRI-SURFACE` judges **content**: what each operation must answer. `MIRI-MCP` judges **behavior**: the
labels, gates, schemas and confinement of any server. A discovery server is an MCP server, so both judge it, and
their checks do not overlap.

See [Surface Conformance](consumption/surface-conformance.md).

### MIRI-CONSUMER: the program that reads for an agent

`MIRI-CONSUMER` judges a program that reads Miri metadata on an agent's behalf. It is verified by **driving** that
program against the fixture set rather than by inspecting an artifact, because a consumer ships no document whose
shape could be checked.

See [Consumer Conformance](consumption/consumer-conformance.md).

### MIRI-GEN: the tool that writes the harness configuration

`MIRI-GEN` judges a harness-configuration generator: the tool that reads a project's `[tool.miri.consume]`
declaration and emits an `.mcp.json` or its equivalent. It is driven against **project trees** rather than against
packages, and graded on three things — what it writes, what it refuses to write, and what it leaves alone.

It is the shortest path in this standard from a reviewable text file to a running process. A `pyproject.toml`
arrives with every `git pull` and is editable by any pull request; the configuration it produces is read by a
harness and by nobody else. Every check in the family exists because of that asymmetry.

One rule the Discovery Contract places on a generator is deliberately unscored: that generated configuration is
never auto-launched. It is a claim about what the generator does *not* do in response to events no fixture can
raise, and the family says so rather than scoring a proxy for it.

See [Generator Conformance](consumption/generator-conformance.md).

## 3. Which families apply to a project

One rule covers every project. Look at what it ships, and run the family for each thing:

| If the project ships | Run | As |
|---|---|---|
| A Python wheel that agents import | `MIRI-PY` | a library, the default |
| A Python wheel that installs a command line or a server | `MIRI-PY` | a tool, by its declared `artifact_kind` |
| A command-line program, in any language | `MIRI-CLI` | the program's argv |
| A tool that generates agent-harness configuration | `MIRI-GEN` | the generator, run on a project tree |
| An MCP server, in any language | `MIRI-MCP` | its launch command or URL |
| A server that answers the Discovery Contract | `MIRI-SURFACE`, as well as `MIRI-MCP` | its launch command |
| A program that reads Miri metadata for an agent | `MIRI-CONSUMER` | its launch command |

A family never runs because another one did.

### 3.1 Who decides: nobody declares a product's artifact list

The question "which families apply to this product" is posed one level too high. **A family applies to an
artifact, not to a product.** Hand a linter a wheel and `MIRI-PY` applies, because the thing in front of it is a
wheel. Hand it a command-line program and `MIRI-CLI` applies. Nothing has to be declared or discovered to decide
that, because the artifact's own kind decides it.

So there is no product-level manifest listing what a product ships, and a linter MUST NOT go looking for one. The
three options that were weighed all fail in the same way: a declaration can be stale the day an artifact is added,
a per-run flag makes the verdict depend on who ran the linter, and discovery has to guess where to look and is
wrong in private distribution. All three try to answer a question the artifacts already answer one at a time.

**A linter judges the artifacts it was given, and says which those were.** It never claims a product conforms; it
reports that these artifacts were judged and how each scored. A report covering a wheel alone is a true report
about a wheel, even where the product also ships a server, and it is not a claim about the server. This is the
rule the standard applies to advisories: declare what you looked at, and leave the verdict to whoever is counting.

**Artifacts of one product are recognized by their purl.** `lifecycle-v1.json` and `describe-v2.json` both require
`identity.purl` and both describe it as the join key. A wheel and a command line built from one distribution carry
the same purl, so a linter handed both knows they are one product without being told. Two artifacts distributed
through different channels carry different purls and are not joined; no mechanism is defined for that case,
because none exists to serve yet.

One consequence worth stating. `artifact_kind` ([Lifecycle §3.4](python/lifecycle-security-metadata.md)) decides
how `MIRI-PY` judges a wheel, library or tool. It is **not** the product-level declaration, and nothing should be
built on it as though it were: it answers a question about one wheel, and the product-level question is answered
by the purl.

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

A server in any language with no command line. `MIRI-MCP` alone applies, and judges the server fully. The
cross-check against the describe document leaves the score, because there is no command line to compare against;
so do the gated-tool checks, if the server has no gated tools. The subject is the command that starts the server
over stdio, or its URL over HTTP.

### A command line and a server together

A command line and an MCP server over one core, installed from a Python wheel. People and agents drive such a
product rather than importing it.

| Family | Subject | Notes |
|---|---|---|
| `MIRI-PY` | The `.whl` file | As a tool: the five library MUSTs leave the score, by its declared `artifact_kind` |
| `MIRI-CLI` | The console script's argv | The same checks as a command line on its own |
| `MIRI-MCP` | The server's launch command | Core for every server, the gated-tool checks where tools are gated, plus the cross-check |
| `MIRI-SURFACE` | The server's launch command | Only when that server answers the Discovery Contract |

A product may ship more than one server. A producer server whose tools write into a project is gated, and takes
the `MIRI-MCP` gated-tool checks. A read-only discovery server takes Core and all of `MIRI-SURFACE`.

## 5. One verdict for a product that ships several artifacts

![Three artifacts of one product, three separate scores, and the gate](../assets/figures/one-product-several-artifacts.svg)

A product of the last kind is judged by up to four families. **Each family keeps its own score and grade, and no
blended number is ever reported.** The consumption profiles already argue this way for their own
two scales: a single score "would not say which one is broken"
([Consumption README](consumption/README.md)). When a wheel reaches Gold beside a server with a broken gate, the
report shows both, and the maintainer knows which artifact to fix.

From separate grades, a gate follows. **A build fails when any applicable family reports a MUST failure.** A
family that reports `undetermined`, because a MUST could not be assessed in that run, does not fail the gate: the
[CLI Linter Checklist](cli/linter-checklist.md) already states that `undetermined` is not non-conformance. The
grade is still printed, so that nobody reads it as a pass.

Three further rules make a multi-artifact report readable:

1. **The report names every artifact it judged**, by purl and by the digest of the bytes
   ([`lint-report-v1.json`](../schemas/lint-report-v1.json) `artifact`). A reader can then tell a product scored
   whole from a product scored in part, which a blended number would have hidden and a list of grades alone does
   not say.
2. **Every family in the report carries its own profile.** A Core run of one family beside a Full run of another
   is legitimate and common, since the profiles are adoption on-ramps rather than a product-wide setting. A report
   that omitted them would show two grades meaning different things.
3. **Nothing is inferred about an artifact that was not judged.** A family absent from the report is a family that
   did not run, never a family that passed. A gate reading the report MUST treat an absent family as unknown and
   decide for itself whether to require it, because only the person configuring the gate knows what the product
   ships.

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

Five of the six families probe a running program: they start it, send it arguments, MCP requests or a project
tree, and read what comes back. That probing works the same in every language, so one linter can judge a Go command line
or a
TypeScript server as readily as a Python one. Only `MIRI-PY` reads a language-specific artifact.

This gives a rule for where linters live. A new language needs a linter for **its own artifacts**, such as a crate
linter for Rust agent metadata or a module linter for Go. It does not need its own implementation of `MIRI-CLI`,
`MIRI-MCP`, `MIRI-SURFACE` or `MIRI-GEN`, because those families already work from outside the program, and a
second
implementation would add nothing a Rust or Go product needs while drifting from the first. The standard's own
experience is that implementations drift from the specification when nothing holds them together: the error codes
of one implementation have already diverged from the table in the CLI specification (proposal 30).

## 8. Proposals, settled and open

The standard owns the families: the IDs, definitions, levels and conditions. Seven proposals were filed by the
maintainers of the reference linter after an audit of how fairly it can judge other projects. Five are settled in
0.10.0 and two remain open.

| Proposal | What it settled, or still would | Status |
|---|---|---|
| [30](https://github.com/miri-whl/miri-standard/issues/30) | The five error codes are a floor, and how a tool adds documented codes of its own | Settled in 0.10.0 |
| [31](https://github.com/miri-whl/miri-standard/issues/31) | A declared `artifact_kind`, and five `MIRI-PY` checks conditional on a library | Settled in 0.10.0 |
| [32](https://github.com/miri-whl/miri-standard/issues/32) | `describe-v2`, with `uses_model`, `open_world` and `error_codes` | Settled in 0.10.0 |
| [35](https://github.com/miri-whl/miri-standard/issues/35) | Which families apply to a product, one grade per family, and the gate | Settled in 0.10.0, as §3.1 and §5 above |
| [37](https://github.com/miri-whl/miri-standard/issues/37) | A wheel no index distributes can still carry a truthful purl | Settled in 0.10.0 |
| [33](https://github.com/miri-whl/miri-standard/issues/33) | `MIRI-MCP`, a family for any MCP server | Settled in 0.10.0 |
| [34](https://github.com/miri-whl/miri-standard/issues/34) | The umbrella: the order the proposals are needed in | Settled in 0.10.0 |

Two smaller points travelled with them and are also settled. A lint report now names the profile it judged and
SHOULD record the SHA-256 and filename of the bytes, so that two reports can be tied to the same artifact. And the
error code table has moved out of the CLI specification, where a server shipping no command line would still have
been bound by a document about command lines, into [The Error Envelope](error-envelope.md), which both families
cite.

All seven are settled, and the evidence gap that outlived them is closed too. `MIRI-MCP` shipped at 0.10.0 with
eleven checks and nothing to run them against; `greetmcp` arrived at 0.11.0 with a golden for each of them, and
cost the specification three rules that had survived a check family, a checklist and a review round as prose
without being decidable. Four of the five pull requests in that release found a defect the same way, which is the
case for building fixtures rather than reading specifications harder.
