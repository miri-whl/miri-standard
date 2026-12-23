#!/usr/bin/env python3
"""Materialize the greetgen arms from one template.

Every arm is `src/_template/greetgen.py` with a single line written above it naming which defect is
live. Two arms therefore differ by exactly one line, and the builder proves it: it hashes each
arm's source with that line removed and fails if the digests diverge. Without that, an arm could
drift into a reimplementation and a difference in a linter's report would no longer be
attributable to the defect under test.

This is the behavioral analogue of the byte-identity guarantee the wheel suite gets for free. A
generator's defect IS behavior, so arms cannot share a byte-identical file the way `greetmcp.py`
does across the MCP arms; pinning the difference to one declared line is the strongest available
form of the same property.
"""
import hashlib
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "src/_template/greetgen.py"
DATA = HERE / "data"
BUILD = HERE / "build"

BANNER = "# Built by build_generator_fixtures.py - do not edit. The defect under test:\n"


def _spec(arm: pathlib.Path) -> dict:
    import json
    return json.loads((arm / "_arm.json").read_text())


def build(only: str | None = None) -> int:
    template = TEMPLATE.read_text()
    if only:
        if not (DATA / only).is_dir():
            print(f"no such arm: {only}", file=sys.stderr)
            return 1
        if not BUILD.is_dir():
            print("--only needs an existing build tree; run without it first", file=sys.stderr)
            return 1
        shutil.rmtree(BUILD / only, ignore_errors=True)
        arms = [DATA / only]
    else:
        shutil.rmtree(BUILD, ignore_errors=True)
        arms = sorted(p for p in DATA.iterdir() if p.is_dir())

    BUILD.mkdir(exist_ok=True)
    digests = {}
    for arm in arms:
        spec = _spec(arm)
        defect = spec["defect"]
        out = BUILD / arm.name
        out.mkdir(parents=True, exist_ok=True)
        source = BANNER + f"DEFECT = {defect!r}\n\n" + template
        (out / "greetgen.py").write_text(source)
        digests[arm.name] = hashlib.sha256(template.encode()).hexdigest()
        print(f"  {arm.name:22s} defect={defect or '(none)'}")

    # The one line that may differ is the DEFECT assignment, and it is not hashed: every arm is
    # hashed on the template alone, so a divergence means an arm was built from something else.
    peers = {}
    for d in sorted(BUILD.iterdir()):
        if not (d / "greetgen.py").is_file():
            continue
        body = (d / "greetgen.py").read_text().split("\n", 2)[2]
        peers[d.name] = hashlib.sha256(body.encode()).hexdigest()
    if only:
        mine = peers.get(only)
        others = {n: h for n, h in peers.items() if n != only}
        if not others:
            print(f"\nFAIL: no sibling arm in {BUILD} to compare {only} against - rebuild the "
                  f"whole tree before mutating one arm", file=sys.stderr)
            return 1
        odd = sorted(n for n, h in others.items() if h != mine)
        if odd:
            print(f"\nFAIL: {only}'s greetgen source differs from {odd[0]} beyond its DEFECT line",
                  file=sys.stderr)
            return 1
        print(f"\n  {only} rebuilt; source identical to {len(others)} sibling(s)  "
              f"sha256:{mine[:16]}")
        return 0

    unique = set(peers.values())
    if len(unique) != 1:
        print("\nFAIL: greetgen source differs across arms beyond the DEFECT line - a finding "
              "would not be attributable to the defect", file=sys.stderr)
        for name, h in sorted(peers.items()):
            print(f"  {name:22s} {h[:16]}", file=sys.stderr)
        return 1
    print(f"\n  source identical across {len(peers)} arms  sha256:{unique.pop()[:16]}")
    return 0


def main() -> int:
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    print(f"greetgen arms{f' [{only} only]' if only else ''}:")
    return build(only)


if __name__ == "__main__":
    sys.exit(main())
