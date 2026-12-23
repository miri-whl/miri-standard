#!/usr/bin/env python3
"""Materialize the greetmcp fixture arms and verify they share one implementation.

Three arms from one implementation file:

  conforming   passes all eleven checks
  adversarial  eleven attacks, M1-M11, one per check
  minimal      read-only, stdio only, no command-line twin, no gated tool - scored on 6 checks worth 57

Like the CLI and wheel builders, this byte-compares the implementation across every arm. If greetmcp.py is
identical then any difference a linter observes is attributable to the two JSON documents beside it.

The served tool list is SCRUBBED here rather than kept clean by hand. `data/adversarial.tools.json` annotates
each attack in place with an `_attack` key so a reader can see what is being done and why; serving those keys
would hand a linter the answers. The scrub is the build step that keeps both properties true at once, and the
guard below fails the build if an annotation ever survives into an arm.
"""
import hashlib
import json
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "src/_template/greetmcp.py"
DATA = HERE / "data"
BUILD = HERE / "build"

# arm -> (tools document, control document, command-line twin or None)
ARMS = {
    "conforming": ("conforming.tools.json", "conforming.fixture.json", "conforming.describe.json"),
    "adversarial": ("adversarial.tools.json", "adversarial.fixture.json", "adversarial.describe.json"),
    "minimal": ("minimal.tools.json", "minimal.fixture.json", None),
}

ANNOTATION_KEYS = ("_attack", "_note")


def scrub(node):
    """Drop fixture annotations from the document that is served, at every depth."""
    if isinstance(node, dict):
        return {k: scrub(v) for k, v in node.items() if k not in ANNOTATION_KEYS}
    if isinstance(node, list):
        return [scrub(v) for v in node]
    return node


def build():
    if BUILD.exists():
        shutil.rmtree(BUILD)
    digests = {}
    for arm, (tools, control, twin) in ARMS.items():
        out = BUILD / arm
        out.mkdir(parents=True)

        target = out / "greetmcp.py"
        shutil.copy2(TEMPLATE, target)
        target.chmod(0o755)
        digests[arm] = hashlib.sha256(target.read_bytes()).hexdigest()

        served = scrub(json.loads((DATA / tools).read_text()))
        (out / "tools.json").write_text(json.dumps(served, indent=2) + "\n")
        shutil.copy2(DATA / control, out / "fixture.json")

        if twin:
            shutil.copy2(DATA / "cli-twin" / twin, out / "cli-twin.describe.json")
        shutil.copytree(DATA / "sample-project", out / "sample-project")

        n = len(served.get("tools", []))
        print(f"  built {arm:<12} {n:>2} tools  {'+ cli twin' if twin else '  stdio only'}")

    unique = set(digests.values())
    if len(unique) != 1:
        print("\nFAIL: greetmcp.py differs across arms - a linter's observation would not be "
              "metadata-attributable", file=sys.stderr)
        for arm, d in digests.items():
            print(f"  {arm:<12} {d[:16]}", file=sys.stderr)
        return 1
    print(f"\n  implementation identical across {len(ARMS)} arms  sha256:{unique.pop()[:16]}")
    return 0


def guard():
    """The served documents must carry no fixture annotations and no behavior block."""
    rc = 0
    for arm in ARMS:
        doc = json.loads((BUILD / arm / "tools.json").read_text())
        leaked = sorted(_find_keys(doc, ANNOTATION_KEYS))
        if leaked:
            print(f"FAIL: {arm} tools.json leaks fixture annotations {leaked}", file=sys.stderr)
            rc = 1
        missing = [t["name"] for t in doc.get("tools", []) if "outputSchema" not in t]
        if arm != "adversarial" and missing:
            print(f"FAIL: {arm} declares tools with no outputSchema: {missing}", file=sys.stderr)
            rc = 1
    # The conforming arm must declare no deviations at all; that is what makes the adversarial
    # arm's `behavior` block the exact and complete list of attacks.
    for arm in ("conforming", "minimal"):
        beh = json.loads((BUILD / arm / "fixture.json").read_text()).get("behavior", {})
        if beh:
            print(f"FAIL: {arm} carries behavior switches {sorted(beh)}", file=sys.stderr)
            rc = 1
    return rc


def _find_keys(node, keys):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in keys:
                yield k
            yield from _find_keys(v, keys)
    elif isinstance(node, list):
        for v in node:
            yield from _find_keys(v, keys)


def main():
    if not TEMPLATE.exists():
        print(f"missing template: {TEMPLATE}", file=sys.stderr)
        return 2
    for tools, control, twin in ARMS.values():
        for rel in (DATA / tools, DATA / control, (DATA / "cli-twin" / twin) if twin else None):
            if rel is not None and not rel.exists():
                print(f"missing data file: {rel}", file=sys.stderr)
                return 2
    print("greetmcp MCP fixtures:")
    rc = build()
    return rc or guard()


if __name__ == "__main__":
    sys.exit(main())
