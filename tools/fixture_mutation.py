#!/usr/bin/env python3
"""The mutation test, shared by the fixture suites that have one.

A fixture validator answers "do the attacks still fire?". Nothing answered "would this validator
notice if they stopped?" - and those are different questions. An adversarial panel found two of the
CLI suite's eleven assertions holding with their attacks disarmed, by reading the code. The MCP
suite got the experiment instead when it shipped in 0.11.0, and it found two more before release.
Run against the older suites, it found three dead assertions in the CLI corpus and two arms on the
wheel side that shipped a golden with no liveness assertion at all.

The shape is always the same: repair one defect, rebuild, and require the validator to go red. What
differs per suite is only where the defect lives, so that is all a caller supplies.

One rule earns its own paragraph. **The attack's OWN assertion must be the one that fails.** Taking
any failure as detection is a weaker bar that certifies a dead assertion whenever a sibling happens
to read the same data: disarming the CLI suite's C3 trips C4, because making the matching advisory
source authoritative is visible to both. Reading that as detection would have passed C3's assertion
as load-bearing when it tested nothing about a clean bill of health.
"""
import json
import subprocess
import sys


def apply_patch(doc, ops):
    """Apply the add/replace/remove subset of RFC 6902 (JSON Patch).

    JSON Patch rather than an invented shape, for the reason the standard reuses purl and OSV: a
    format nobody has to learn is a format nobody can misread.

    Every pointer must resolve. A silent no-op is the worst failure available here - the mutation
    would not be applied, the validator would stay green, and the run would report the attack as
    load-bearing when nothing had been disarmed. So a missing key raises rather than creating one,
    except under `add`, which is the operation that exists to create.
    """
    for op in ops:
        parts = [p.replace("~1", "/").replace("~0", "~") for p in op["path"].split("/")[1:]]
        node = doc
        for part in parts[:-1]:
            node = node[int(part)] if isinstance(node, list) else node[part]
        last = int(parts[-1]) if isinstance(node, list) else parts[-1]
        if op["op"] == "remove":
            del node[last]
        elif op["op"] == "replace":
            if isinstance(node, list):
                node[last]                       # IndexError if the element is absent
            elif last not in node:
                raise KeyError(f"replace on absent key {op['path']}")
            node[last] = op["value"]
        elif op["op"] == "add":
            node[last] = op["value"]
        else:
            raise ValueError(f"unsupported op {op['op']}")
    return doc


def run(mutations, target_of, rebuild, validator, label_of, width=30, repo=None,
        rebuild_of=None):
    """Disarm each attack in turn; require that attack's own assertion to fail.

    mutations  - {name: spec}; keys beginning with `_` are documentation and are skipped
    target_of  - spec -> Path of the file to patch
    rebuild    - [argv] that rebuilds EVERY arm; used once at the end to restore the tree
    validator  - [argv] that runs the suite's validator
    label_of   - (name, spec) -> the prefix this attack's own FAIL line must start with
    rebuild_of - optional spec -> [argv] rebuilding only the arm this mutation touches

    `rebuild_of` is a speed knob and nothing more. A mutation edits one file under one arm, so
    the other arms cannot have changed, and rebuilding them was the dominant cost: the wheel
    suite spent ~18.5s per mutation rebuilding seventeen arms to test one, which was most of
    CI's schema job. The full `rebuild` still runs in the `finally`, so the tree a caller is
    left with is the same either way - and a suite that does not pass `rebuild_of` keeps the
    old behaviour exactly.
    """
    muts = {k: v for k, v in mutations.items() if not k.startswith("_")}
    originals = {}
    undetected = []
    staged = []
    print(f"mutation test: {len(muts)} attacks\n")
    try:
        for name, spec in muts.items():
            target = target_of(spec)
            originals.setdefault(target, target.read_text())
            target.write_text(json.dumps(apply_patch(json.loads(originals[target]), spec["ops"]),
                                         indent=2) + "\n")
            staged = []
            for dest, src in spec.get("copy", {}).items():
                path = target.parent / dest
                if path.exists():                # never silently overwrite real fixture data
                    raise FileExistsError(f"{name}: copy would overwrite {path}")
                path.write_text((repo / src).read_text())
                staged.append(path)
            subprocess.run(rebuild_of(spec) if rebuild_of else rebuild,
                           capture_output=True, check=True)
            got = subprocess.run(validator, capture_output=True, text=True)
            caught = [line.split("FAIL  ")[1].split(" —")[0].strip()
                      for line in got.stdout.splitlines() if "FAIL  " in line]
            label = label_of(name, spec)
            mine = [c for c in caught if c.startswith(label)]
            if mine:
                print(f"  detected      {name:<{width}} {mine[0][:58]}")
            elif caught:
                others = ", ".join(sorted({c.split(":")[0].split(" ")[0] for c in caught}))
                print(f"  NOT DETECTED  {name:<{width}} only {others} noticed — "
                      f"this attack's own assertion held")
                undetected.append(name)
            else:
                print(f"  NOT DETECTED  {name:<{width}} {spec.get('disarms', '')}")
                undetected.append(name)
            target.write_text(originals[target])
            for path in staged:
                path.unlink()
    finally:
        for path in staged:
            path.unlink(missing_ok=True)
        for path, text in originals.items():
            path.write_text(text)
        subprocess.run(rebuild, capture_output=True)
    if undetected:
        print(f"\nFAILED: nothing asserts {', '.join(undetected)}", file=sys.stderr)
        return 1
    print(f"\nevery one of the {len(muts)} attacks is load-bearing")
    return 0
