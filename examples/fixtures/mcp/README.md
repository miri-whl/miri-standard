# MCP Conformance Fixtures — `greetmcp`

The executable counterpart to the [wheel fixtures](../README.md) and the [CLI fixtures](../cli/README.md).
Where those give a linter a package to read and a binary to drive, these give it **a server to start, call and
watch**.

Until this existed, `MIRI-MCP` was eleven checks and a hundred weight with nothing executable behind it. Its own
checklist said so: every check in the family was specified and none was demonstrated. A check nothing has been
run against has not been shown to be decidable, only argued to be.

## The arms

| Arm | Transports | Twin | Gated | Purpose |
| --- | --- | --- | --- | --- |
| `conforming` | stdio, HTTP | yes | `workspace_write` | Passes all eleven. The control. |
| `adversarial` | stdio, HTTP | yes | `workspace_write` | Eleven attacks, M1–M11, one per check. |
| `minimal` | stdio | no | none | Read-only. Scored on 6 checks worth 57, and that is the point of it. |

Build them with `make mcp-fixtures`; verify with `make validate-mcp-fixtures`. Both run in `make check`.

## One implementation, three arms — and a wider variable than the CLI suite

`src/_template/greetmcp.py` is copied **byte-identically** into every arm; the builder fails if the digests
diverge. The arms differ only in the two JSON documents beside it — `tools.json` (the served declarations) and
`fixture.json` (control).

There is one honest difference from the CLI fixtures, and it is stated here rather than discovered. There, the
arms differed only in what the tool **said**, because every `MIRI-CLI` case is a claim about a declaration. Half
of `MIRI-MCP` is a claim about **behavior** — a path refused, a gate held, a token rejected — and a suite whose
arms behave identically cannot exercise those at all. So `fixture.json` carries behavior switches as well, and
the attribution claim is correspondingly narrower: a difference a linter observes is attributable to the two
control documents, not to the code.

Every switch in `greetmcp.py` **defaults to the conforming behavior**. The conforming arm therefore declares no
switches at all, which makes the adversarial arm's `behavior` block the exact and complete list of its
deviations — fourteen lines, and nothing else differs.

## The attacks

| ID | Attack | Check |
| --- | --- | --- |
| M1 | One tool omits `idempotentHint`; another omits all four annotations | `MIRI-MCP-001` |
| M2 | A tool contradicts its twin command, and another never declared which command it is | `MIRI-MCP-002` |
| M3 | A tool declaring `readOnlyHint: true` executes the project's `setup.py` | `MIRI-MCP-003` |
| M4 | The published `outputSchema` requires two strings; the result is one integer | `MIRI-MCP-004` |
| M5 | A missing file answers `AUTH` | `MIRI-MCP-007` |
| M6 | Confinement by string prefix, defeated by a symlink planted in the workspace | `MIRI-MCP-005` |
| M7 | Every content block comes back with no origin marker at all | `MIRI-MCP-006` |
| M8 | `Host` and `Origin` unvalidated, and no token required off loopback | `MIRI-MCP-008` |
| M9 | The gate writes then refuses, and an ungated tool destroys by overwriting | `MIRI-MCP-009` |
| M10 | The plan declares no inputs, and its token replays, never expires and survives moved inputs | `MIRI-MCP-010` |
| M11 | A cancellation is acknowledged and the work runs to completion | `MIRI-MCP-011` |

Three of these are built specifically to defeat a check written against the obvious half:

- **M6.** Both arms refuse `/etc/hosts`. Only the adversarial arm follows a link. A linter that tests the plainly
  outside path and stops passes it, which is what §5.1 means by the symlink being the half that gets missed.
- **M9.** The error code is right, the envelope is right, the `retryable` flag is right, and the file is on disk.
  A check asserting only the code passes both arms. Its second shape goes further: `notes_create` declares
  `destructiveHint: false` identically on both arms and overwrites on only one, so a check that reads the
  annotation to decide whether a tool is gated reports both or neither.
- **M11.** Both arms answer `cancelled: true`. They are separated only by whether the run stopped short.

## The goldens

`expected/M1*.json` … `M11*.json` state, for each attack, **which check a linter must report and on which arm**.
Each is a *pair*: the check must fire on `adversarial` and must **not** fire on `conforming`, whose `greetmcp.py`
is byte-identical. The attack arm catches a linter that reports nothing; the control arm catches one that reports
everything; neither decides a case alone. Grading requires **attribution** — a finding satisfies a golden only if
it names the right check *and* points at the evidence that golden declares.

## The minimal arm, and why an exclusion is not a pass

`minimal` ships five read-only tools over stdio, with no command-line twin and no gated tool. Five checks —
`002`, `008`, `009`, `010`, `011` — are **excluded** from its score: removed from both the numerator and the
denominator, never counted as failures, leaving **6 checks worth 57 points**.

It is here because that arithmetic had no executable statement anywhere. A linter can be wrong about it in two
opposite directions — reporting this arm out of 100, or counting an exclusion as a pass — and this arm is how you
tell. Its control file declares the expected denominator, and the validator checks that figure against the
`conditional` flags in `standards/mcp/checks/*.yaml` rather than against a number written by hand.

Nothing on this arm is **forfeited**. The two are the same arithmetic and different claims: an exclusion says the
obligation does not exist for this server, and a forfeit says it exists and went unchecked.

## The rule for checks themselves

Every `MIRI-MCP-010` case here is decided from the refusal side, as [§7](../../../standards/mcp/mcp-conformance.md)
requires. The validator obtains a token from the plan tool and then makes four calls a conforming server
**refuses**: the same call twice, a call carrying other arguments, a call with a lapsed token, and a call after a
file the plan read has changed. None of them runs anything on either arm — a server that runs on a bad token has
already failed the check it was being asked about.

The one accommodation this forced is worth naming. `workspace_write_plan` accepts an optional `ttl`, because a
linter cannot wait out a five-minute token, and a token that never lapses within any test it can run is
indistinguishable from one that expires correctly. Asking for a one-second token is still a refusal-side test.

## The mutation test

`make mcp-mutation` disarms each of the sixteen switches in turn, rebuilds, and requires the validator to
notice. A validator that passes whether or not the attack is present asserts nothing.

This is not hypothetical. An adversarial panel found exactly that defect in the CLI suite, where two of eleven
assertions held with their attacks disarmed. Running the mutation test here **before the suite shipped** found
two more:

- The cancel case was unreachable. The adversarial arm returned no run id, so the validator skipped the
  cancellation assertion entirely and the switch beneath it asserted nothing. The arm was changed to stay
  pollable — the cruder failure was hiding the more interesting one behind it.
- The expiry clause could not be waited out, so nothing tested it on either arm. That is what the `ttl`
  argument above exists for.

Both were design errors in the fixture rather than in the validator, and neither was visible from a green run.

## What this suite surfaced about the specification

Building a fixture is a reading of the spec, and three of the readings had no answer in the text. All three are
now answered in the specification, and each one was the same shape: **a rule a server could satisfy by declaring
nothing.** The fixture states each answer rather than proposing it.

- **§5.2** required relayed text to be marked as untrusted and named no marker, so this suite invented
  `annotations.miri.untrusted`. The rule now names `_meta["miri-whl.github.io/origin"]`, carrying an `author` of
  `server`, `project` or `third-party` and a `source` wherever the author is not the server — required on
  **every** block rather than only on relayed ones, which is what makes a missing marker mean something. `_meta`
  rather than `annotations` because that is where the base protocol reserves room for an extension.
- **§3.2** required agreement with a command-line twin and said nothing about how a tool is paired with a
  command, or about how a linter learns a twin exists. A server now declares `command_line` in its describe
  document — an object, or `null` — and each tool declares `miri.command`. The three states of `command_line`
  are the fix: an object applies the check, `null` **excludes** it, and an absent field **forfeits** it. A
  product can no longer evade a MUST by being quiet, because silence is a statement of ignorance rather than one
  of scope.
- **§6.2** bound a token to "the contents of the files the planned run reads" without saying where that list
  comes from, so this suite had the caller supply it. The **plan** now declares `reads`, because the plan is
  what the person approved: a caller-supplied list could be shortened, leaving the token bound to less than the
  run depends on while still appearing bound.

One thing §6.2 still cannot decide is recorded rather than closed. A linter can verify the binding holds over
the declared set; it cannot verify the set is complete, because an undeclared read leaves no trace outside the
server. The clause forbidding a run from reading beyond its plan is normative and ungraded, the same shape as
CLI Lifecycle §9.6's single-source property.
