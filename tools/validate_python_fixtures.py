#!/usr/bin/env python3
"""Assert the greetlib wheel fixtures still demonstrate what their goldens claim.

The MIRI-PY family had 43 checks, 100 weight and no artifact that falsified any of them. These
fixtures are that artifact. This validator is what keeps them honest: a fixture whose defect has been
accidentally repaired is worse than no fixture, because the suite still reports green.

It checks three things without needing a linter installed:

  1. Every golden names checks that exist and are active.
  2. Every arm still carries its defect, asserted against the built wheel's own metadata rather than
     against a linter's opinion of it - so this gate holds even when no linter is available.
  3. The conforming control does NOT carry any of them, which is what makes a linter's report on an
     adversarial arm attributable to the defect rather than to the package.

Run tools/score_python_fixtures.py for the other half: grading a linter against the goldens.
"""
import json
import pathlib
import re
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fixture_mutation  # noqa: E402 — after sys.path is set
from checks_source import EXCLUSION_REASON, checks_dir, skip_reasons  # noqa: E402 — after sys.path is set

REPO = pathlib.Path(__file__).resolve().parent.parent
FIX = REPO / "examples/fixtures/python"
BUILD = FIX / "build"
DATA = FIX / "data"
CONTROL = "conforming-1.1.0"

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    if not ok:
        failures += 1
    print(f"  {'PASS' if ok else 'FAIL'}  {label}{(' — ' + detail) if (detail and not ok) else ''}")


def wheel_docs(arm: str) -> dict:
    """The agent-metadata documents inside an arm's built wheel, by file name."""
    whl = next((BUILD / arm / "dist").glob("*.whl"), None)
    if whl is None:
        return {}
    out = {}
    with zipfile.ZipFile(whl) as z:
        # Native components and SBOM state, read from the archive rather than from the arm's data
        # directory: `.dist-info/sboms/` does not exist until the backend writes dist-info, so the
        # only honest place to assert it is the built wheel.
        out["_native"] = [n for n in z.namelist() if n.endswith((".so", ".pyd", ".dylib"))]
        qs = next((n for n in z.namelist() if n.endswith("examples/quickstart.py")), None)
        out["_quickstart"] = z.read(qs).decode() if qs else ""
        out["_sboms"] = [n for n in z.namelist() if "/sboms/" in n]
        # The surface arms need the package's own modules, not just its metadata: P12 is a claim
        # about a definition that EXISTS and has no index entry, which cannot be read from any
        # document. P7 is the converse - a wheel whose documents are all absent.
        out["_modules"] = sorted(n for n in z.namelist()
                                 if n.endswith(".py") and "/examples/" not in n)
        out["_public_defs"] = sorted(
            m for n in out["_modules"] if not n.endswith("__init__.py")
            for m in re.findall(r"^def ([a-z][a-z0-9_]*)\(", z.read(n).decode(), re.M))
        # P13 needs the WHOLE package, __init__ included, for two different questions: whether the
        # index covers it, and whether any bare name is defined twice. MIRI-PY-043 settles its
        # condition on an empty delta only where neither can contradict the index's claim, and a
        # list that skips __init__.py answers neither for a single-module package.
        out["_all_defs"] = sorted(
            m for n in out["_modules"]
            for m in re.findall(r"^def ([a-z][a-z0-9_]*)\(", z.read(n).decode(), re.M))
        out["_metadata_docs"] = sorted(n.rsplit("/", 1)[1] for n in z.namelist()
                                       if "/agent-metadata/" in n and n.endswith(".json"))
        out["_sbom_components"], out["_sbom_purls"] = [], []
        for n in out["_sboms"]:
            doc = json.loads(z.read(n))
            for c in doc.get("components", []):
                out["_sbom_components"].append(c.get("name", ""))
                out["_sbom_purls"].append(c.get("purl", ""))
        for n in z.namelist():
            if "/agent-metadata/" in n and n.endswith(".json"):
                out[n.rsplit("/", 1)[1]] = json.loads(z.read(n))
        out["_version"] = next(
            (line.split(": ", 1)[1].strip()
             for name in z.namelist() if name.endswith(".dist-info/METADATA")
             for line in z.read(name).decode().splitlines() if line.startswith("Version: ")), "")
    return out


# Each arm's defect, expressed against the artifact. Keyed to the golden that claims it.
def defects(arm: str, d: dict) -> dict[str, bool]:
    man, life = d.get("sdk-manifest.json", {}), d.get("lifecycle.json", {})
    use, chg = d.get("usage-patterns.json", {}), d.get("changelog.json", {})
    mig, ver = d.get("migration-guide.json"), d.get("_version", "")
    ident = life.get("identity", {})
    api = set(man.get("api_index", {}))
    return {
        "skew-1.1.0": {
            "sdk_version disagrees with the wheel": man.get("sdk_version") != ver,
            "purl version disagrees with the wheel": not str(ident.get("purl", "")).endswith("@" + ver),
        },
        "vacuous-1.1.0": {
            "api_index is empty": api == set(),
            "patterns is empty": use.get("patterns") == [],
        },
        "silent-removal-1.1.0": {
            "farewell is gone from api_index": "farewell" not in api,
            "no migration guide announces it": mig is None,
            "changelog names a symbol that resolves in neither release":
                any("farewell" in e.get("symbols", [])
                    for e in chg.get("releases", [{}])[0].get("added", [])),
        },
        "stale-1.1.0": {
            "stamps predate the build window": str(man.get("generated_at", "")).startswith("2021"),
            "newest changelog entry is not this release":
                chg.get("releases", [{}])[0].get("version") != ver,
        },
        "native-nosbom-1.1.0": {
            "bundles a native component": bool(d.get("_native")),
            "ships no .dist-info/sboms/": not d.get("_sboms"),
        },
        "native-mismatch-1.1.0": {
            "bundles a native component": bool(d.get("_native")),
            "ships an SBOM": bool(d.get("_sboms")),
            "its SBOM covers no bundled library":
                not any(c.lower() in " ".join(d.get("_native", [])).lower()
                        for c in d.get("_sbom_components", [])),
        },
        "native-badpurl-1.1.0": {
            "its SBOM covers a bundled library":
                any(c.lower() in " ".join(d.get("_native", [])).lower()
                    for c in d.get("_sbom_components", [])),
            "a component purl does not parse":
                any(not re.match(r"^pkg:[a-zA-Z][a-zA-Z0-9.+-]*/", u) for u in d.get("_sbom_purls", [])),
        },
        "native-sbom-1.1.0": {
            # The control for the three above: it must keep BOTH properties, or the pairing that
            # makes those findings attributable stops holding.
            "bundles a native component": bool(d.get("_native")),
            "its SBOM covers a bundled library":
                any(c.lower() in " ".join(d.get("_native", [])).lower()
                    for c in d.get("_sbom_components", [])),
        },
        "example-lies-1.1.0": {
            # Read out of the built wheel: the example must still name a symbol no api_index carries,
            # or the arm stops demonstrating the tier boundary it exists for.
            "its example names a symbol no api_index carries":
                "shout" in d.get("_quickstart", "") and "shout" not in api,
            "its example still compiles and imports": "import greetlib" in d.get("_quickstart", ""),
        },
        "identity-1.1.0": {
            "registry is a project page, not an index": "/project/" in str(ident.get("registry", "")),
            "distribution claims private": ident.get("distribution") == "private",
            "advisory_sources is empty": life.get("advisory_sources") == [],
        },
        "stripped-1.1.0": {
            # P7 shipped a golden and no liveness predicate until 0.11.0, so nothing asserted the
            # arm still demonstrated anything. Restoring one document would have left it green.
            "ships no agent-metadata documents at all": d.get("_metadata_docs") == [],
            "still ships the package itself": bool(d.get("_modules")),
        },
        "surface-gap-1.1.0": {
            # P12, same hole. The defect is a definition the index does not carry, which is why the
            # predicate reads the MODULE: no document in the wheel states the gap, by construction.
            "ships a public definition outside __init__": bool(d.get("_public_defs")),
            "that definition has no api_index entry":
                bool(d.get("_public_defs")) and not (set(d.get("_public_defs", [])) & api),
            "and the narrowing is undeclared": man.get("surface_coverage") is None,
        },
        "empty-migration-1.1.0": {
            "a public symbol was really removed": "farewell" not in api,
            "the guide reports no deprecations": (mig or {}).get("deprecations") == [],
            "every summary count is zero":
                all(v == 0 for v in (mig or {}).get("summary", {}).values() if isinstance(v, int)),
        },
    }.get(arm, {})


def dispositions(arm: str, d: dict, prev: dict) -> dict[str, bool]:
    """What P13 rests on: the two arms measure the SAME empty delta and dispose of it differently.

    These are not defects. They are the properties that make the golden mean something, and they
    are asserted here for the same reason every defect is: a fixture whose premise has quietly
    stopped holding still reports green. If conforming-1.1.0's api_index ever drifts from
    conforming-1.0.0's, MIRI-PY-043 stops being EXCLUDED on it and starts being evaluated, and the
    golden silently becomes a claim about a case no arm exercises.
    """
    man, pman = d.get("sdk-manifest.json", {}), prev.get("sdk-manifest.json", {})
    keys, pkeys = set(man.get("api_index", {})), set(pman.get("api_index", {}))
    defs = d.get("_all_defs", [])
    if arm == "conforming-1.1.0":
        return {
            "[P13] its api_index delta against 1.0.0 is empty": bool(pkeys) and keys == pkeys,
            "[P13] it claims its index covers the package": man.get("surface_coverage") is None,
            "[P13] every public definition has an index entry": bool(defs) and not (set(defs) - keys),
            "[P13] no bare name is defined twice": bool(defs) and len(defs) == len(set(defs)),
        }
    if arm == "scoped-1.1.0":
        return {
            "[P13] its api_index delta against 1.0.0 is empty too": bool(pkeys) and keys == pkeys,
            "[P13] but it declares its index a subset": man.get("surface_coverage") == "declared",
        }
    if arm == "surface-gap-1.1.0":
        # The third position, and the one that moved MIRI-PY-043's case 2. This arm claims a
        # covering index, has no collision, and measures the same empty delta - while shipping a
        # public definition no entry reaches. P12 already asserts the gap; what P13 adds is that
        # the delta is empty ACROSS it, which is what made an exclusion here evidence of nothing.
        return {
            "[P13] its api_index delta against 1.0.0 is empty as well": bool(pkeys) and keys == pkeys,
            "[P13] while a public definition sits outside that index":
                bool(defs) and bool(set(defs) - keys),
        }
    return {}


def mutation_test() -> int:
    """Repair each arm's defect in turn and require this validator to notice.

    Shared with the CLI and MCP suites; tools/fixture_mutation.py explains why the arm's own
    assertion has to be the one that fails. Assertions here are printed as "<arm>: <label>", so an
    arm's own failure line is the one beginning with its directory name.
    """
    return fixture_mutation.run(
        mutations=json.loads((DATA / "mutations.json").read_text()),
        target_of=lambda spec: DATA / spec["arm"] / spec["file"],
        rebuild=[sys.executable, str(FIX / "build_python_fixtures.py")],
        # Only the mutated arm is rebuilt between mutations. A patch edits one file under one
        # arm's data directory, so no other arm can have changed; rebuilding all seventeen cost
        # ~18.5s a mutation against ~1.2s for one. The builder still byte-compares the rebuilt
        # arm against its already-built siblings, so the attribution guarantee is not traded away
        # for the speed - see build_python_fixtures.py's --only path.
        rebuild_of=lambda spec: [sys.executable, str(FIX / "build_python_fixtures.py"),
                                 "--only", spec["arm"]],
        validator=[sys.executable, __file__],
        label_of=lambda name, spec: spec["arm"] + ":",
        width=32,
        repo=REPO,
    )


def main() -> int:
    if "--mutation-test" in sys.argv:
        return mutation_test()
    if not BUILD.exists():
        print("fixtures not built — run examples/fixtures/python/build_python_fixtures.py", file=sys.stderr)
        return 2

    print("greetlib wheel fixture invariants:")

    active = set()
    for f in checks_dir("python").glob("*.yaml"):
        text = f.read_text()
        if "status: active" in text:
            active.add(f.stem)

    goldens = sorted((FIX / "expected").glob("P*.json"))
    check("goldens present", bool(goldens), "expected/P*.json is empty")
    reasons = skip_reasons()
    for g in goldens:
        d = json.loads(g.read_text())
        unknown = [c for c in d["checks"] if c not in active]
        check(f"golden {g.stem}: cites only active checks", not unknown, f"unknown: {unknown}")

        # Two kinds of golden. The original kind records a FINDING a linter must report and the
        # evidence it must point at. The second records how a linter must DISPOSE of a check it
        # does not evaluate, which carries no finding at all and so has neither evidence nor a
        # paired control - the pairing is between the two dispositions rather than between a
        # defect and its absence.
        if d.get("assertion_kind") == "skip_disposition":
            positions = d["linter_assertion"]["must_skip_with"]
            check(f"golden {g.stem}: states at least two positions", len(positions) >= 2)
            bad = [q["skip_reason"] for q in positions if q["skip_reason"] not in reasons]
            check(f"golden {g.stem}: every skip reason is in lint-report-v1's closed set",
                  not bad, f"outside the set: {bad}")
            # Not "every position has its own reason": the closed set is coarser than the causes.
            # scoped-1.1.0 and surface-gap-1.1.0 both forfeit as `comparison_not_possible`, one
            # for a declared subset and one for a definition the index never reached, and
            # lint-report-v1 has no finer word for the difference. What must hold is that the
            # positions do not collapse onto ONE reason, and that no arm is asked twice.
            check(f"golden {g.stem}: its positions use more than one reason",
                  len({q["skip_reason"] for q in positions}) > 1,
                  "one reason across every position discriminates nothing")
            keyed = [(q["arm"], q["check"]) for q in positions]
            check(f"golden {g.stem}: no arm is asked the same question twice",
                  len(set(keyed)) == len(keyed), f"duplicate position: {keyed}")
            excluding = [q for q in positions if q["disposition"] == "excluded"]
            check(f"golden {g.stem}: exactly one position is an exclusion", len(excluding) == 1,
                  f"{len(excluding)} excluded — the golden must contrast one against the forfeits")
            check(f"golden {g.stem}: the exclusion uses the one reason that is one",
                  bool(excluding) and excluding[0]["skip_reason"] == EXCLUSION_REASON)
            check(f"golden {g.stem}: no forfeit is dressed as an exclusion",
                  all(q["skip_reason"] != EXCLUSION_REASON
                      for q in positions if q["disposition"] == "forfeited"))
            for q in positions:
                arm = q["arm"].split("@")[0]      # a run suffix names the same arm, judged twice
                check(f"golden {g.stem}: position {q['arm']} is a real arm", (DATA / arm).is_dir(),
                      f"{arm} is not an arm")
            continue

        check(f"golden {g.stem}: declares evidence a finding must point at",
              bool(d["linter_assertion"]["must_report_on"]["evidence"]))
        # The paired control is not always `conforming-1.1.0`. MIRI-PY-024 is conditional on the
        # wheel carrying a native component, so a pure-Python control cannot pair with it: it does
        # not fail the check, it is excluded from it, and "excluded" is not the same evidence as
        # "passed". The SBOM cases therefore pair against an arm bundling the SAME library, which
        # is what makes the finding attributable to the SBOM rather than to the presence of a .so.
        pair = d.get("paired_control")
        check(f"golden {g.stem}: names a paired control", bool(pair))
        check(f"golden {g.stem}: its control is a real arm", (DATA / pair).is_dir() if pair else False,
              f"{pair} is not an arm")
        check(f"golden {g.stem}: its control is not the arm under test",
              pair != d["linter_assertion"]["must_report_on"]["arm"])

    control = wheel_docs(CONTROL)
    check(f"control {CONTROL} was built", bool(control))

    previous = wheel_docs("conforming-1.0.0")
    check("the previous release was built", bool(previous))
    for arm in sorted(p.name for p in BUILD.iterdir() if p.is_dir()):
        d = wheel_docs(arm)
        for label, live in defects(arm, d).items():
            check(f"{arm}: {label}", live, "the fixture no longer demonstrates its own case")
        for label, live in dispositions(arm, d, previous).items():
            check(f"{arm}: {label}", live, "P13's premise no longer holds for this arm")

    # The control must carry NONE of the defects, or a finding on an adversarial arm proves nothing.
    for arm in sorted(defects_arm for defects_arm in
                      ("skew-1.1.0", "vacuous-1.1.0", "stale-1.1.0", "identity-1.1.0")):
        for label, live in defects(arm, control).items():
            check(f"control does not carry [{arm}] {label}", not live,
                  "the control shares the defect — a finding would not be attributable")

    print(f"\n  {'all greetlib fixture invariants hold' if not failures else str(failures) + ' invariant(s) broken'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
