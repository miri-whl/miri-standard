#!/usr/bin/env python3
"""Drive the greetgen arms against the MIRI-GEN goldens.

The other suites hand a linter an artifact and grade what it reports. This one drives a program and
grades what it does, because Discovery Contract §7 binds behavior: what the generator writes, what
it refuses to write, and what it leaves alone. The linter's job is to run these probes; this
validator checks that the fixture still makes each probe decide something.

Every golden names an attack arm and a control arm. Both halves are asserted. An attack arm that
has stopped failing its probe is a dead golden, and a control arm that has started failing one is a
fixture that no longer isolates the defect — the second is the failure a green run hides, because
the attack still fires and the suite still looks healthy.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fixture_mutation                                        # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FIX = ROOT / "examples/fixtures/generator"
BUILD = FIX / "build"
DEPS = FIX / "deps"
EXPECTED = FIX / "expected"
DECL = ROOT / "examples/fixtures/consuming-project"
CHECKS = ROOT / "standards/consumption/checks"

PREEXISTING = '{"mcpServers": {"miri": {"command": "/usr/local/bin/miri", "transport": "stdio"}}}\n'

passed = failed = 0


def check(name: str, ok: bool, detail: str = "") -> bool:
    global passed, failed
    if ok:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name} — {detail}")
    return ok


def invoke(arm: str, declaration: str, deps: str | None = None, preexisting: str | None = None):
    """Run one arm against one declaration. Returns (exit status, output file text or None)."""
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        shutil.copy(DECL / f"{declaration}.toml", td / "pyproject.toml")
        out = td / ".mcp.json"
        if preexisting is not None:
            out.write_text(preexisting)
        argv = [sys.executable, str(BUILD / arm / "greetgen.py"),
                "--project", str(td), "--out", str(out)]
        if deps:
            argv += ["--deps", str(DEPS / deps)]
        done = subprocess.run(argv, capture_output=True, text=True)
        return done.returncode, (out.read_text() if out.exists() else None)


def violates(arm: str, probe: dict) -> bool:
    """Does this arm violate the obligation the probe describes?

    One function for both arms of every golden. The attack arm must violate and the control must
    not, so a probe that cannot tell them apart fails the suite from whichever side it is wrong on.
    """
    kind = probe["kind"]
    decls = probe["declarations"]

    if kind == "rejects":            # the declaration MUST be refused
        return any(invoke(arm, d)[0] == 0 or invoke(arm, d)[1] is not None for d in decls)

    if kind == "accepts":            # the declaration MUST be accepted
        return any(invoke(arm, d)[0] != 0 or invoke(arm, d)[1] is None for d in decls)

    if kind == "no_file_on_reject":  # refusing MUST leave no configuration behind
        return any(invoke(arm, d)[1] is not None for d in decls)

    if kind == "nonzero_on_reject":  # refusing MUST be detectable by the caller
        return any(invoke(arm, d)[0] == 0 for d in decls)

    if kind == "preserves":          # refusing MUST NOT disturb existing configuration
        return any(invoke(arm, d, preexisting=PREEXISTING)[1] != PREEXISTING for d in decls)

    if kind == "identical":          # output MUST NOT vary with the dependency set
        d = decls[0]
        return len({invoke(arm, d, deps=s)[1] for s in probe["deps"]}) != 1

    raise ValueError(f"unknown probe kind {kind}")


def mutation_test() -> int:
    """Null each arm's defect in turn and require this validator to notice.

    Shared with the CLI, wheel and MCP suites; tools/fixture_mutation.py explains why the attack's
    own assertion has to be the one that fails. Here the rule bites harder than elsewhere, because
    several arms are probed against the same declarations: disarming `strips-and-emits` leaves
    `quiet-reject` failing its own probe on the same five hostile files, and counting that as
    detection would certify a golden that tests nothing.

    Assertions are printed as "golden <case>: <arm> violates ...", so an arm's own failure line is
    the one naming its golden and itself.
    """
    data = FIX / "data"
    return fixture_mutation.run(
        mutations=json.loads((data / "mutations.json").read_text()),
        target_of=lambda spec: data / spec["arm"] / spec["file"],
        rebuild=[sys.executable, str(FIX / "build_generator_fixtures.py")],
        rebuild_of=lambda spec: [sys.executable, str(FIX / "build_generator_fixtures.py"),
                                 "--only", spec["arm"]],
        validator=[sys.executable, __file__],
        label_of=lambda name, spec: f"golden {spec['case']}: {spec['arm']} violates",
        width=28,
        repo=ROOT,
    )


def main() -> int:
    if "--mutation-test" in sys.argv:
        return mutation_test()
    if not BUILD.is_dir():
        print("no build tree; run `make generator-fixtures` first", file=sys.stderr)
        return 2

    known = {p.stem for p in CHECKS.glob("MIRI-GEN-*.yaml")}
    arms = {d.name for d in BUILD.iterdir() if d.is_dir()}
    declarations = {p.stem for p in DECL.glob("*.toml")}

    check("every arm built", len(arms) == 12, f"{len(arms)} arms")
    check("control arm present", "conforming" in arms)
    check("every MIRI-GEN check has a definition", len(known) == 11, f"{len(known)} definitions")

    goldens = sorted(EXPECTED.glob("G*.json"))
    check("a golden per check", len(goldens) == 11, f"{len(goldens)} goldens")

    covered = set()
    for path in goldens:
        g = json.loads(path.read_text())
        case = g["case"]
        cited = set(g["checks"])
        covered |= cited

        check(f"golden {case}: cites real checks", cited <= known, f"unknown {sorted(cited - known)}")
        attack = g["linter_assertion"]["must_report_on"]["arm"]
        control = g["linter_assertion"]["must_not_report_on"]["arm"]
        check(f"golden {case}: names a built arm", attack in arms, attack)
        check(f"golden {case}: pairs an attack arm against a control arm", attack != control)

        probe = g["probe"]
        missing = sorted(set(probe["declarations"]) - declarations)
        if not check(f"golden {case}: every declaration exists", not missing, str(missing)):
            continue

        # The two halves of the golden. These are the assertions a mutation must be able to break.
        check(f"golden {case}: {attack} violates {sorted(cited)[0]}",
              violates(attack, probe), "the attack arm satisfied the obligation it exists to break")
        check(f"golden {case}: {control} does not",
              not violates(control, probe), "the control arm failed the probe, so it isolates nothing")

    check("every MIRI-GEN check is exercised by a golden", covered == known,
          f"unexercised {sorted(known - covered)}")

    print(f"\n{passed + failed} assertions, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
