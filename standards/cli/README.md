# CLI Standards

This directory contains specifications and background research for making command-line tools legible to autonomous
agents — the CLI counterpart to the [Python packaging standards](../python/).

## Overview

Where the Python standards extend the wheel format so agents can understand a *library*, the CLI standards define what a
*command-line tool* must expose so agents can discover its capabilities, trust its identity, and track its lifecycle:
introspection, versioning, deprecation, update checks, and vulnerability signaling — for both open source and
private/internal CLIs.

## Platform Scope

These specifications currently target **POSIX environments**. Several checks assume POSIX semantics — signal handling
(SIGINT/SIGTERM/SIGPIPE), exit-code conventions (including 130 for interrupt), `/dev/null`, and standard stream
behavior. A CLI is evaluated against these expectations on a POSIX platform.

Windows is not yet in scope. A future appendix will map the POSIX-specific checks to their Windows equivalents
(console control events, atomic-replace APIs, exit-code conventions); until then, the Windows behavior of those checks
is unspecified.

## Current Specifications

- **[CLI Lifecycle and Vulnerability Signaling](cli-lifecycle-specification.md)** *(Draft)* - Self-identification
  (purl), advisory sources, `check-update`, machine-readable changelog, and deprecation metadata; covers open source and
  private CLIs
- **[Linter Checklist](linter-checklist.md)** *(Draft)* - The 43 numbered checks (MIRI-CLI-001…043) with standards
  references and scoring weights summing to 100
- **[Check Definitions](checks/)** *(Draft)* - One YAML file per check: canonical severity, violation unit,
  example, fix, and references — the machine-readable source of truth for linters
- **[Production Map](production-map.md)** *(Draft)* - The dependency order among the surfaces: what a CLI author
  settles first, what depends on what, and which obligations a first release cannot be scored on. Every ordering is
  derived from an existing check
- **[Artifact Lifecycle](artifact-lifecycle.md)** *(Draft)* - Every stage from release to withdrawal, the nested surface
  lifecycle, and the three-clocks model (diagrammed PDF available)
- **[Introspection Schema](../../schemas/describe-v2.json)** *(Draft)* - Normative JSON Schema for the describe
  document (`describe-v2.json`), served by a command line from `--describe` and by an MCP server from the reserved
  `miri_describe` tool. `cli-describe-v1.json` is frozen
- **[MCP Server Conformance](../mcp/mcp-conformance.md)** *(Draft)* - The sibling family, for a product that
  drives the same core through an MCP server as well as a command line. `MIRI-MCP-002` is the one check that
  compares the two, and it fires when a tool's annotations contradict its command's describe marks.
- **[The Error Envelope](../error-envelope.md)** *(Draft)* - The failure response this family shares with every
  other Miri artifact, and the five standard codes a command line raises

### Planned Specifications

- **Stability Contract** *(Planned)* - Required artifact defining what SemVer covers for a CLI (landscape doc §3.4)
- **Skill-File Regeneration** *(Planned)* - Specified command for regenerating `SKILL.md` from the installed binary
  (landscape doc §4.5)

## Background Research

- **[Agent CLI Landscape and Prior Art](landscape-and-prior-art.md)** - Survey of existing CLI standards (POSIX, GNU,
  clig.dev), the 2026 agent-CLI efforts, and the open gaps that scope Miri's CLI work
- **[Update and Vulnerability Signaling](update-and-vulnerability-signaling.md)** - How the library world computes "must
  be updated" (purl + OSV + installed inventory), why standalone CLIs are illegible to that machinery, and the options
  for private libraries and CLIs
