# Miri Standard: The Error Envelope

*Specification Version: 0.1-draft*
*Status: Draft*
*Created: 2026*

## Abstract

Every Miri artifact that answers a machine reports its failures the same way: a JSON object carrying `ok: false`
and an `error` object whose `code` is a machine name from a closed set. This document defines that envelope, the
five standard codes every artifact shares, and the two ways a code set grows: a tool adding a code for a situation
none of the five covers, and a specification refining a standard code into a narrower one.

The envelope was defined in the CLI specification and has been reused outside it since 0.3-draft, when the
Discovery Contract adopted it for a surface that has no command line. This document is where it lives now, so that
a specification citing it is not citing a document about command lines. The CLI specification
([§2.6](cli/cli-lifecycle-specification.md)) and the Discovery Contract
([§4.3](consumption/discovery-contract.md)) both cite this one.

## Table of Contents

1. [Scope](#1-scope)
2. [The Envelope](#2-the-envelope)
3. [`retryable`](#3-retryable)
4. [The Standard Codes](#4-the-standard-codes)
5. [Codes a Tool Adds](#5-codes-a-tool-adds)
6. [Codes a Specification Refines](#6-codes-a-specification-refines)
7. [Renaming a Code](#7-renaming-a-code)

---

## 1. Scope

This document governs the failure response of any Miri artifact with a machine channel: a command-line program
emitting JSON on stdout, a metadata surface answering over a transport, or any other artifact a Miri specification
defines as answering a machine.

It does not govern retry policy, which belongs to the caller, and it does not govern the shape of a *successful*
response, which each specification defines for itself. The Discovery Contract's success envelope
([§4.1](consumption/discovery-contract.md)) is one such shape and is not generalized here.

## 2. The Envelope

A failure MUST be a single JSON object carrying a top-level `schema_version`, `ok: false`, and an `error` object:

```json
{
  "schema_version": "1",
  "ok": false,
  "error": {
    "code": "CONFIRMATION_REQUIRED",
    "retryable": false,
    "suggestions": ["re-run with --force"]
  }
}
```

`schema_version` is the wire-schema version of the envelope, and it is an **integer string**: `"1"`, `"2"`,
compared numerically. The format is pinned rather than left to prose because three surfaces had already diverged
on it, one emitting the integer `1` and one the string `"1.0"`. `schema_version` is the ecosystem convention for
the wire version of *any* machine-readable JSON document a Miri artifact emits, linter reports included, so no
document substitutes a per-format alias such as `report_version`.

`error.code` is an UPPER_SNAKE machine name. It is the whole of what a caller branches on: prose wording is free
to change between releases, and a caller that matched on message text breaks silently when it does.

`error` carries `code`, `retryable`, an optional `legacy_code` (§7), and whatever code-specific fields the document
defining the code names, such as `flag` and `removed_in` for `FLAG_REMOVED`. Beyond those the key set is closed.

**An artifact may describe its own failure. It MUST NOT pass through content derived from something it reports
on.** A command-line program writing `suggestions` about its own invocation is describing itself, and a caller
that trusts the tool it invoked already trusts that text. A surface serving metadata about a third-party package
is in a different position: text taken from that package and placed in an error object reaches a consumer in the
one response class it scrutinizes least. The Discovery Contract therefore forbids free text in its errors
outright ([§4.3](consumption/discovery-contract.md)), and any specification whose artifact answers *about*
something else MUST do the same. Diagnostics belong in the artifact's own logs, which no consumer parses.

## 3. `retryable`

`error.retryable` states whether re-running the **identical** invocation may later succeed. It is `true` only for
transient failures: a network error, a timeout, a rate limit. It is never `true` for a failure that requires the
caller to change the command, the input, or the environment first.

Callers branch on this field, so a wrong value produces one of two failures. A `true` on a permanent error gives a
blind retry loop. A `false` on a transient one gives a caller that abandons work it would have completed a second
later. The field exists so that a caller routes on the flag rather than on a code list it has to keep current.

## 4. The Standard Codes

| `code` | `retryable` | Meaning |
| --- | --- | --- |
| `TRANSIENT` | `true` | Network error, timeout, or rate limit; the same call may succeed later |
| `VALIDATION` | `false` | Malformed or invalid arguments; the caller must fix the input |
| `AUTH` | `false` | Missing or rejected credentials; the caller must authenticate |
| `CONFIRMATION_REQUIRED` | `false` | A destructive action needs explicit confirmation the caller did not supply |
| `FLAG_REMOVED` | `false` | The flag, subcommand, or operation was removed; the caller must use its replacement |

**These five are a floor, not a vocabulary.** An artifact raises each one wherever its meaning applies, unless a
specification has refined it (§6). An artifact MUST NOT give a standard name another meaning: a caller that
recognizes `AUTH` has to be right about what it has been told, and a tool that raises `AUTH` for a missing file
makes every caller's handling of it wrong.

`CONFIRMATION_REQUIRED` covers any destructive action invoked without the confirmation its contract requires. On a
command line that is a missing `--force` or `--yes`. On an MCP tool it is a call made without the confirm token the
tool's plan returned. The two are the same situation reached by different transports, so they carry the same code,
and a caller holding either knows the same thing: the action is permitted, and it needs an explicit second step.

**A defined code carries an obligation to raise it.** An artifact MUST answer a malformed or invalid argument with
this envelope and `VALIDATION`, never by accepting the value and reporting success. The rule is stated because a
code table alone does not create one: a tool that silently coerces an unparseable `--since` into "everything"
satisfies every clause about the *shape* of its errors by never producing one, and its caller receives a complete
history it believes to be a delta. Where an input has a documented type, a version, a path, an enumerated value, a
value outside that type is invalid input and the machine channel must say so rather than guess. A tool that
deliberately accepts a lenient form MUST document it as valid, which converts the silence into a contract.

The table is deliberately short. A code earns a place in it by being a situation every artifact with a machine
channel reaches and every caller must branch on. Codes that two or three tools happen to share, such as a
not-found or a catch-all internal failure, are a tool's own under §5 or a specification's refinement under §6:
promoting one here would oblige every conforming artifact to raise it, on the evidence that some artifacts
already do.

## 5. Codes a Tool Adds

A tool MAY define codes of its own for situations no standard code covers. They are UPPER_SNAKE, they appear in
the tool's documented wire contract, and where the tool serves a describe document they are listed there.

The set is an API. Codes are added, never repurposed and never renumbered, for the same reason a function is not
given a new meaning under its old name: a caller branching on `QUOTA_EXHAUSTED` has written code against what that
name meant when it read the contract.

A tool's own code MUST NOT shadow a standard one. Where the situation is covered by a standard code the tool
raises the standard code, and where it is not, the tool's code is new ground rather than a rename.

## 6. Codes a Specification Refines

A Miri specification MAY define a narrower code for a situation a standard code already covers, and MUST declare
which standard code it refines. The Discovery Contract does this twice. A discovery surface raises `INVALID_INPUT`
where `VALIDATION` applies, because an input that violated a grammar and an argument that failed to parse are
different things to a consumer debugging the call. It raises `UNAUTHENTICATED` where `AUTH` applies, because the
surface MUST NOT say whether the token was missing or wrong.

Four rules make a refinement safe:

1. **The parent is declared.** The table defining the code names the standard code it refines. A specification
   that cannot name one has not refined a code; it has added one under §5.
2. **The parent is the fallback.** A consumer that does not recognize a refined code MUST treat it as its declared
   parent. This is what the mechanism buys: a client that knows only the five branches correctly on every Miri
   error ever defined, and a client that knows more branches more precisely.
3. **`retryable` is inherited.** A refining code carries the same `retryable` as its parent. A refinement narrows
   what happened, never whether trying again can help.
4. **The parent is not also raised.** Where a specification has refined a code, its artifacts raise the refinement
   and not the parent, so a consumer sees one name for one situation.

Refinement is open to a tool as well, declared the same way in whatever the tool publishes as its code list.

## 7. Renaming a Code

A tool that renames a code to match this document SHOULD carry the old name in a `legacy_code` field on the error
object for one minor release:

```json
{
  "schema_version": "1",
  "ok": false,
  "error": {
    "code": "CONFIRMATION_REQUIRED",
    "legacy_code": "EXECUTE_NOT_CONFIRMED",
    "retryable": false
  }
}
```

A caller still branching on the old name finds it, a caller already on the new one ignores a field it does not
read, and the tool has a release in which both are true at once. After that release the field is dropped. It is a
SHOULD rather than a MUST because a tool with no callers outside its own repository has nobody to carry.

`legacy_code` is for a rename. It is not a second code, and a tool MUST NOT use it to report a different situation
from the one `code` reports.

---

## References

- [Miri Standard: CLI Lifecycle and Vulnerability Signaling](cli/cli-lifecycle-specification.md), §2.6
- [Miri Discovery Contract](consumption/discovery-contract.md), §4.1 and §4.3
- [RFC 7807](https://www.rfc-editor.org/rfc/rfc7807), Problem Details for HTTP APIs, which separates a stable
  machine `type` from human `title` and `detail` for the reason §2 closes the key set
- [gRPC status codes](https://grpc.github.io/grpc/core/md_doc_statuscodes.html), prior art for a small closed set
  every implementation shares, with service-specific detail carried alongside rather than in the code
