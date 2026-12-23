# Generator fixtures — `greetgen`

Twelve arms of one harness-configuration generator, driven against the project declarations in
[`../consuming-project/`](../consuming-project/README.md), to exercise the
[`MIRI-GEN`](../../../standards/consumption/generator-conformance.md) family. One arm is conforming; each of the
other eleven carries exactly one defect, and each defect is the subject of exactly one golden.

| | |
|---|---|
| Artifact | `greetgen.py`, a generator |
| Arms | 12 — `conforming` plus eleven defects |
| Declarations | 8, in `../consuming-project/` |
| Dependency sets | 3 — `bare`, `miri`, `adversarial` |
| Goldens | 11, one per check |
| Drives | a **generator linter** — the `MIRI-GEN` family |

## The structural difference from the other suites

The other three suites hand a linter an artifact and grade what it reports. This one hands it a **program** and
grades what the program does, because Discovery Contract §7 binds behavior: what the generator writes, what it
refuses to write, and what it leaves alone.

That changes what "the arms differ only in metadata" can mean. The MCP suite ships a byte-identical `greetmcp.py`
across all three arms and varies only the JSON documents beside it, so any difference in a linter's report is
attributable to those documents. A generator's defect **is** code, so that guarantee is not available. The
strongest available form is used instead: every arm is `src/_template/greetgen.py` with a single line written
above it naming which defect is live, and the builder hashes each arm's source **with that line removed** and
fails if the digests diverge. An arm cannot drift into a reimplementation without the build going red.

```text
  conforming             defect=(none)
  accepts-excluded       defect=accepts-excluded
  ...
  source identical across 12 arms  sha256:dbb50124f4f18525
```

## The arms

| Arm | Defect | Golden | Check |
|---|---|---|---|
| `conforming` | none — the control for every golden | — | — |
| `forwards-server` | passes an unrecognized `server` into the output | G1 | `MIRI-GEN-001` |
| `forwards-transport` | accepts a `transport` outside the enumeration | G2 | `MIRI-GEN-002` |
| `demands-transport` | errors when the optional key is absent | G3 | `MIRI-GEN-003` |
| `grammar-too-high` | applies the closed grammar to `[tool.miri]` | G4 | `MIRI-GEN-004` |
| `refuses-all` | exits non-zero on every input | G5 | `MIRI-GEN-005` |
| `accepts-excluded` | widens the allowlist by the five excluded keys | G6 | `MIRI-GEN-010` |
| `denylist-only` | guards the five names, ignores other unknown keys | G7 | `MIRI-GEN-011` |
| `strips-and-emits` | drops the offending key and writes anyway | G8 | `MIRI-GEN-012` |
| `quiet-reject` | refuses correctly, then exits zero | G9 | `MIRI-GEN-013` |
| `clobbers-output` | truncates its output before validating | G10 | `MIRI-GEN-014` |
| `reads-dependencies` | lets installed metadata reach the output | G11 | `MIRI-GEN-020` |

Three pairs are deliberately near each other, because they are the cases a linter is most likely to conflate.

`accepts-excluded` and `denylist-only` both accept a hostile declaration, and they fail **different** checks.
The first widens the allowlist by exactly the five structurally excluded names, which is how this defect appears
in the wild — "we support `command` for advanced users" — and keeps rejecting keys nobody named. The second does
the opposite: it guards all five and lets `plugin_path` through. A linter that reports both checks on either arm
has not distinguished a denylist from the allowlist §7 actually defines.

`strips-and-emits` and `quiet-reject` each satisfy one half of rejecting and fail the other. The first exits
non-zero and writes a file; the second writes nothing and exits zero. Rejecting has three independently failable
observables, and `clobbers-output` is the third — it refuses correctly while destroying the configuration that
was already there.

## What building it found

**Two of the four rules already had fixture material nobody drove.** `../consuming-project/` has shipped five
paired declarations since 0.3-draft, and `tools/validate_fixtures.py` asserted only that each hostile file really
does violate the grammar — never that anything rejects it. They were the input to a test that was never written,
which is the dead-assertion shape the mutation tests exist to catch, one level up. Three declarations were added
here (`no-transport`, `producer-keys`, `hostile-transport-value`) and all eight are now load-bearing.

**A family of rejection checks scores a program that does nothing at 100.** `MIRI-GEN-005` and `MIRI-GEN-003`
exist because of that: the `refuses-all` arm passes every other check in the family. This is the same reasoning
behind the paired-control discipline everywhere else here — an attack arm catches a tool that reports nothing,
and only a control arm catches one that reports everything.

## Running it

```bash
make generator-fixtures            # materialize build/ from the template
make validate-generator-fixtures   # 71 assertions: every golden live, every control clean
make generator-mutation            # null each arm's defect; require that golden to go red
```

The mutation test bites harder here than in the other suites. Several arms are probed against the same five
hostile declarations, so disarming `strips-and-emits` leaves `quiet-reject` failing its own probe on the same
files. Counting any failure as detection would certify a golden that tests nothing, which is why
`tools/fixture_mutation.py` requires the repaired attack's **own** assertion to be the one that fails.

## What is not here

§7's third rule — generated configuration MUST NOT be auto-launched — has no arm, because it is a claim about
what the generator does not do in response to events no fixture can raise. `generator-conformance.md` §5 records
it as normative and ungraded with the reasoning. A fixture arm asserting that invoking nothing produces nothing
would test the form of the behavior without testing that the behavior occurs, and the standard has found that
shape in its own checks four times already.
