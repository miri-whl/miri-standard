#!/usr/bin/env python3
"""Fail when a gate in `make check` has no counterpart in CI.

This repository has made the same mistake three times. A validator is written, wired into `make check`, and
never added to `.github/workflows/ci.yml` - which does not call `make check` and runs its steps one by one. The
gate then passes locally for whoever remembers to run it and gates nothing on a pull request. `ci.yml` carries a
comment recording the first two instances, for the wheel fixtures and then the CLI ones; the MCP fixtures and
`figures-current` were the third and fourth, found by comparing the two lists rather than by noticing.

So the lists are compared mechanically now. A target added to `make check` is a claim that it gates the
repository, and this fails until CI makes that claim true.

Three targets are deliberately absent from CI as `make` targets because CI runs them as actions instead, pinned
the way the Makefile pins its own copies. They are listed, not pattern-matched, so adding a fourth is a
deliberate act that shows up in review.
"""
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent

# Run in CI by a pinned action rather than by `make`, with the reason it is an action rather than a step.
RUN_AS_ACTION = {
    "lint": "DavidAnson/markdownlint-cli2-action, pinned to the version the Makefile also pins",
    "spell": "streetsidesoftware/cspell-action",
    "links": "gaurav-nelson/github-action-markdown-link-check, which needs the network",
}


def main():
    makefile = (REPO / "Makefile").read_text()
    m = re.search(r"^check: (.+?) ##", makefile, re.M)
    if not m:
        print("could not find the `check` target in the Makefile", file=sys.stderr)
        return 2
    gates = m.group(1).split()

    ci = (REPO / ".github/workflows/ci.yml").read_text()
    in_ci = set(re.findall(r"run: make ([a-z0-9-]+)", ci))

    missing = [t for t in gates if t not in in_ci and t not in RUN_AS_ACTION]
    for target in gates:
        if target in RUN_AS_ACTION:
            print(f"  action  {target:<26} {RUN_AS_ACTION[target]}")
        elif target in in_ci:
            print(f"  gated   {target}")

    if missing:
        print(f"\nFAIL: {len(missing)} gate(s) in `make check` that CI never runs:", file=sys.stderr)
        for t in missing:
            print(f"  {t}", file=sys.stderr)
        print("\nAdd a step to .github/workflows/ci.yml, or list it in RUN_AS_ACTION with the action that\n"
              "covers it. A gate only in `make check` protects whoever remembers to run it.", file=sys.stderr)
        return 1

    print(f"\nci coverage: {len(gates)} gates in `make check`, every one reachable from CI")
    return 0


if __name__ == "__main__":
    sys.exit(main())
