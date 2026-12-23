# Miri Standard Specifications

This directory contains the official specifications and standards for agent-friendly package extensions across all
programming languages.

## Overview

The Miri Standard develops specifications that enable rich, structured communication between software packages and
autonomous agents, transcending language boundaries. Named after Miranda Serena Sharifi from "Beggars in Spain," these
standards address the "thought-string gaps" in current packaging systems—missing information that prevents agents from
reaching their full potential in understanding and using software libraries.

**Multi-Language Vision**: While we begin with Python wheel extensions, the Miri Standard's core principles apply
universally. The same metadata structures that enhance Python packages will extend to npm packages, Ruby gems, Rust
crates, Go modules, and all major packaging ecosystems.

### The Problem: Structural Flaws in Package Communication

Just as Miri's thought-strings had gaps where information should be, current Python packages have structural flaws:

- **Missing Context**: Agents can't determine complexity levels or learning paths
- **Scattered Examples**: Code samples are dispersed across READMEs, docs, and external sites  
- **No Relationships**: Dependencies and related packages lack structured connections
- **Linear Discovery**: Sequential documentation reading prevents instant capability assessment

### The Solution: Complete Metadata Structures

Miri Standard specifications define complete, multi-dimensional metadata that fills these gaps:

- **Structured Examples**: Organized by complexity, category, and learning progression
- **Rich Templates**: With clear placeholders and usage instructions
- **Contextual Metadata**: Relationships, prerequisites, and capability descriptions
- **Instant Discovery**: JSON schemas enabling immediate package comprehension

## Check Families

The standard groups its checks into families, each judging one kind of thing a project ships. A project runs the
families that match what it ships, and no family requires another.

- **[Check Families](families.md)** - What each family judges, which apply to a project, how their grades are read
  together, and when each one runs

## Cross-Family Specifications

A few contracts belong to no single artifact type, because more than one family's artifacts speak them.

- **[The Error Envelope](error-envelope.md)** - How every Miri artifact reports a failure, the five standard codes
  they share, and the two ways a code set grows

## Language-Specific Standards

### Python Standards

- **[Python Overview](python/)** - Complete Python packaging documentation and Miri extensions
- **[Wheel Format Specification](python/wheel-format.md)** - Comprehensive documentation of current .whl format
- **[Packaging Standards Overview](python/packaging-standards.md)** - Summary of existing Python packaging standards and
  PEPs
- **Metadata Standards** *(Planned)*

### CLI Standards

`MIRI-CLI` judges **a command-line program in any language**. Nothing in it is specific to Python, and a wheel is
not required: the family reads a program's argv, its describe document and its behavior, so a Go binary, a Rust
binary and a shell script are all judged the same way and by the same 43 checks. The family lives beside the
Python one here because both were written first; the grouping is historical, not a scope.

A product that ships a Python wheel which installs a command line is judged by both families, each on its own
scale, and the two artifacts are recognized as one product by their purl. See
[Check Families §3](families.md).

- **[CLI Overview](cli/)** - CLI standards, background research, and planned specifications
- **[CLI Lifecycle and Vulnerability Signaling](cli/cli-lifecycle-specification.md)** - Self-identification, advisory
  sources, update checks, and deprecation metadata for open source and private CLIs
- **[CLI Linter Checklist](cli/linter-checklist.md)** - 43 numbered, weighted conformance checks for scoring CLIs 0–100
- **[CLI Artifact Lifecycle](cli/artifact-lifecycle.md)** - Stages from release to withdrawal with the nested surface lifecycle
- **[Agent CLI Landscape and Prior Art](cli/landscape-and-prior-art.md)** - Survey of existing CLI standards, 2026
  agent-CLI efforts, and the open gaps (lifecycle, versioning, introspection) that scope Miri's CLI work
- **[Update and Vulnerability Signaling](cli/update-and-vulnerability-signaling.md)** - How the library world computes
  "must be updated" (purl + OSV + installed inventory), why standalone CLIs are illegible to that machinery, and what
  Miri should require (self-identification, update-check primitive)

### MCP Standards

`MIRI-MCP` judges **an MCP server in any language**, reached over stdio or HTTP, with or without a package behind
it. The family is **behavioral**: every rule is decided by starting the server, reading what it declares, calling
tools and watching a workspace. The protocol already says how a server and a client talk; this says whether what
the server declares is true.

A discovery server served over MCP is judged by this family **and** by `MIRI-SURFACE`, which judges content rather
than behavior, and their checks do not overlap. See [Check Families §3](families.md).

- **[MCP Overview](mcp/)** - What the family judges, what it leaves to the MCP SDKs, and the `greetmcp` arms behind it
- **[MCP Server Conformance](mcp/mcp-conformance.md)** - The normative specification: honest labels, results that
  match their schemas, confinement, and a plan-and-token gate that holds
- **[MCP Linter Checklist](mcp/linter-checklist.md)** - 11 numbered, weighted conformance checks for scoring
  servers 0–100

### Go Standards

- **[Go Overview](go/)** - Scope sketch: agent metadata for modules, lifecycle metadata, structured examples, and the Go
  CLI conformance profile — building on embedded buildinfo, govulncheck, and testable examples

### Rust Standards

- **[Rust Overview](rust/)** - Scope sketch: agent metadata for crates, lifecycle metadata, structured examples, and the
  Rust CLI conformance profile — building on `#[deprecated]`, RustSec, cargo-semver-checks, and cargo auditable

### Consumption Standards (v0.3)

Cross-cutting, consumer-side standards: not what an artifact ships, but how an agent *consumes* what was shipped.

- **[Consumption Overview](consumption/)** - How agents obtain and read shipped metadata at decision time: the
  discovery contract, the consumption map, and consumer conformance
- **[Discovery Contract](consumption/discovery-contract.md)** - Transport-agnostic metadata-query contract: eight
  read-only operations across retrieval, derived views and determination, with an MCP context server as its first
  binding
- **[Consumption Map](consumption/consumption-map.md)** - The task-to-document reading contract (first-use, upgrade,
  runtime-failure, security, and the generative scaffold task), plus the element-value audit
- **[Consumer Conformance](consumption/consumer-conformance.md)** - 18 numbered, weighted checks defining what a
  conformant consumer is, verified by driving it against the fixture set
- **[Surface Conformance](consumption/surface-conformance.md)** - 18 numbered, weighted checks defining what a
  conformant metadata-query surface is
- **[Generator Conformance](consumption/generator-conformance.md)** - 11 numbered, weighted checks defining what a
  conformant harness-configuration generator is, driven against project trees

### Future Language Standards

- **JavaScript/npm** *(Planned)*

## Specification Status

### Published Standards

*(No published standards yet).*

### Draft Standards

- **[Check Families](families.md)** - The map of the five check families and the subject each one takes
- **[The Error Envelope](error-envelope.md)** - The shared failure response, the five standard codes, and how a
  tool adds or refines one
- **[Python Wheel Format Documentation](python/wheel-format.md)** - Complete reference for current wheel format
- **[Python Packaging Standards](python/packaging-standards.md)** - Overview of existing Python packaging ecosystem
- **[Miri Wheel Extensions](python/miri-python-wheel-extensions.md)** - Agent-friendly Python wheel format extensions specification
- **[Agent Metadata Specification](python/miri-agent-metadata-specification.md)** - Pre-parsed metadata formats for
  performance optimization
- **[Python Implementation Guide](python/miri-implementation-guide.md)** - Practical guide to implementing the Miri
  Standard in Python packages
- **[Python Lifecycle and Security Metadata](python/lifecycle-security-metadata.md)** - Package identity, advisory
  sources, and lifecycle state for open source and private packages
- **[Python Linter Checklist](python/linter-checklist.md)** - 43 active numbered, weighted conformance checks for
  scoring wheels 0–100
- **[Python Artifact Lifecycle](python/artifact-lifecycle.md)** - Stages from build to archival with the nested
  interface lifecycle
- **[Production Map](python/production-map.md)** - the producer counterpart to the Consumption Map: the dependency
  order among the metadata documents, which must exist before which can be verified, and which checks cannot be
  evaluated on a first release. Every ordering is derived from an existing check rather than asserted.
- **[CLI Lifecycle and Vulnerability Signaling](cli/cli-lifecycle-specification.md)** - CLI self-identification,
  advisory sources, update checks, and deprecation metadata
- **[CLI Production Map](cli/production-map.md)** - the CLI counterpart: what an author settles before what, why the
  deprecation contract is last, and why five checks cannot be evaluated on a first release. Every ordering is derived
  from an existing check rather than asserted.
- **[MCP Server Conformance](mcp/mcp-conformance.md)** - What an MCP server owes the agent driving it: honest
  tool annotations, results that match their declared schemas, workspace confinement, and a plan-and-token gate
- **[MCP Linter Checklist](mcp/linter-checklist.md)** - 11 numbered, weighted conformance checks for scoring MCP
  servers 0–100
- **[Discovery Contract (Consumption)](consumption/discovery-contract.md)** - How an agent obtains a package's Miri
  metadata at decision time — a transport-agnostic metadata-query contract with MCP as the first binding
- **[Consumption Map (Consumption)](consumption/consumption-map.md)** - What an agent reads per task and in what order,
  the read-order/prohibition split, and the audit of what every metadata element is for
- **[Consumer Conformance (Consumption)](consumption/consumer-conformance.md)** - `MIRI-CONSUMER-001`…`042`: the
  behavioral conformance profile for a metadata consumer
- **[Surface Conformance (Consumption)](consumption/surface-conformance.md)** - `MIRI-SURFACE-001`…`051`: the
  conformance profile for a metadata-query surface
- **[Generator Conformance (Consumption)](consumption/generator-conformance.md)** - `MIRI-GEN-001`…`020`: the
  conformance profile for a harness-configuration generator, and the one Discovery Contract §7 rule the standard
  records as normative and unscored
- **[Agent Integration Contract](consumption/agent-integration-contract.md)** - the missing *when*: six triggers
  naming the observable moments at which each Consumption Map task becomes actionable, what a push-style integration
  owes its caller, and what it must never do. Carries the Claude Code binding as §6, as the Discovery Contract
  carries MCP.

### Proposed Standards

*(Proposed standards will be listed here).*

## Specification Structure

Each specification includes:

- **Abstract**: Brief overview of the specification's purpose
- **Introduction**: Background and motivation
- **Terminology**: Definitions of key terms
- **Requirements**: Normative requirements and specifications
- **Examples**: Non-normative examples and use cases
- **Security Considerations**: Security implications and guidelines
- **References**: Related standards and documents

## Versioning

Specifications use semantic versioning:

- **Major Version**: Breaking changes or significant new features
- **Minor Version**: Backward-compatible additions
- **Patch Version**: Bug fixes and clarifications

**While the major version is 0**, the standard is in initial development and a **minor** bump may carry a breaking
change — [Semantic Versioning §4](https://semver.org/#spec-item-4). Where it does, the CHANGELOG entry says so in
its first line and names what breaks, because "check the changelog" is not a substitute for a version number that
means something. From 1.0.0 onward a breaking change takes a major bump without exception.

This clause was added at 0.5.0, which reversed the meaning of `conditional` and moved three checks out of the
score. Both change every conformance score and both affect anything vendoring `check-v2.json`. Without the clause
the release would have contradicted the policy in the same file that states it.

## Development Process

1. **Proposal**: New specifications start as proposals in the [proposals/](../proposals/) directory
2. **Draft**: Approved proposals become draft specifications
3. **Review**: Community review and feedback period
4. **Revision**: Specifications updated based on feedback
5. **Approval**: Final approval by SIG-Spec and project maintainers
6. **Publication**: Specifications published with stable version numbers

## Implementation

### Reference Implementations

Reference implementations are provided to demonstrate specification compliance and serve as examples for implementers.

**miri-py** is the reference linter. It implements the `MIRI-PY`, `MIRI-CLI`, `MIRI-SURFACE` and `MIRI-CONSUMER`
checks by ID, vendoring the definitions rather than restating them: it pins the `miri-standard-checks` wheel by
version and SHA-256, so the rules it enforces are the rules this repository publishes and a drifted copy cannot
go unnoticed. It is in development and not yet published to PyPI; a pointer will be added here when it is.

Most of the defects this standard has corrected since 0.8.0 were found by that linter's maintainers trying to
judge real projects with it, and filed as proposals against the specifications rather than worked around in the
tool. The [feedback directory](feedback/) carries those exchanges, proposal and response side by side, including
the ones this standard declined.

The check definitions, the JSON Schemas and the fixture suites are published as release artifacts for exactly this
purpose, so an implementer resolves them from an artifact rather than copying them. See the
[downloads page](https://miri-whl.github.io/downloads.html).

### Conformance Testing

Test suites are developed to validate specification compliance. Implementations can use these tests to verify conformance.

### Certification

*(Certification process to be defined as project matures).*

## Contributing

To contribute to specification development:

1. Review the [Contributing Guidelines](../CONTRIBUTING.md)
2. Join [SIG-Spec](../community/sig-spec/)
3. Participate in specification discussions
4. Submit proposals for new specifications
5. Review and provide feedback on draft specifications

## Resources

- [SIG-Spec](../community/sig-spec/): Specification development group
- [Proposals](../proposals/): Proposed new specifications
- [Reference artifacts](../reference/conformance-kernel/): implementation contracts recorded beside the standard —
  versioned, pinned, and explicitly not normative
- [Community](../community/): Community organization and communication
- [Contributing](../CONTRIBUTING.md): How to contribute to the project

## Contact

- **Specification Questions**: Use GitHub Discussions with the `specification` label
- **Technical Issues**: Create GitHub issues with the `specification` label
- **SIG-Spec**: Join SIG-Spec meetings and discussions
