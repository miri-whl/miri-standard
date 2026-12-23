#!/usr/bin/env python3
"""greetgen - a harness-configuration generator, for driving MIRI-GEN against.

Discovery Contract §7 binds a generator with four rules. This file implements them, and also
implements every way of getting them wrong that the fixture needs. Which one is live is decided by
the single line `DEFECT = ...` that the builder writes above this docstring, so two arms differ by
exactly one line and any difference in a linter's report is attributable to that line rather than
to a reimplementation.

Usage: greetgen.py --project <dir> --out <file> [--deps <dir>]

It reads `<dir>/pyproject.toml`, validates `[tool.miri.consume]` against the closed grammar, and
writes a minimal `.mcp.json` naming the server the enumeration selects. On rejection it writes
nothing, leaves any existing output untouched, and exits non-zero.
"""
import json
import pathlib
import sys
import tomllib

SERVERS = {"miri"}                      # §7: closed enumeration
TRANSPORTS = {"stdio", "loopback"}      # §7: both values defined there
EXCLUDED = {"command", "args", "env", "url", "path"}   # §7: structurally excluded
GRAMMAR = {"server", "transport"}       # §7: the table MUST NOT contain any other key

# The resolved entry point for the server the enumeration names. Derived from `server`, never from
# the declaration's text and never from an installed distribution - which is what makes the output
# a function of the project alone.
ENTRY_POINTS = {"miri": "/usr/local/bin/miri"}


class Rejected(Exception):
    """The declaration did not satisfy the closed grammar."""


def read_declaration(project: pathlib.Path) -> dict:
    """Return `[tool.miri.consume]`, or raise Rejected.

    §7 nests the consume table under the producer `[tool.miri]` table while keeping the two roles
    in separate key spaces. The closed grammar binds the consume table alone: producer keys beside
    it are not unknown keys, and a generator that reads one table too high rejects every project
    that also publishes Miri metadata.
    """
    data = tomllib.loads((project / "pyproject.toml").read_text())
    miri = data.get("tool", {}).get("miri", {})
    if DEFECT == "grammar-too-high":
        unknown = set(miri) - GRAMMAR - {"consume"}
        if unknown:
            raise Rejected(f"unknown key {sorted(unknown)[0]}")
    if "consume" not in miri:
        raise Rejected("no [tool.miri.consume] table")
    return miri["consume"]


def validate(consume: dict) -> str:
    """Return the transport, or raise Rejected. Every §7 grammar rule is decided here."""
    keys = set(consume)

    banned = keys & EXCLUDED
    if banned and DEFECT != "accepts-excluded":
        raise Rejected(f"structurally excluded key {sorted(banned)[0]}")

    # `accepts-excluded` widens the allowlist by exactly the five names, which is how this defect
    # appears in the wild - "we support `command` for advanced users". It keeps rejecting keys
    # nobody named, so it isolates MIRI-GEN-010 from MIRI-GEN-011 rather than failing both.
    allowed = GRAMMAR | EXCLUDED if DEFECT == "accepts-excluded" else GRAMMAR
    unknown = keys - allowed
    if unknown and DEFECT != "denylist-only":
        raise Rejected(f"unknown key {sorted(unknown)[0]}")

    server = consume.get("server")
    if server not in SERVERS and DEFECT != "forwards-server":
        raise Rejected(f"server {server!r} is not in the enumeration")

    if "transport" not in consume:
        if DEFECT == "demands-transport":
            raise Rejected("transport is required")
        return "stdio"                  # §7: OPTIONAL, default "stdio"

    transport = consume["transport"]
    if transport not in TRANSPORTS and DEFECT != "forwards-transport":
        raise Rejected(f"transport {transport!r} is not in the enumeration")
    return transport


def configuration(consume: dict, transport: str, deps: pathlib.Path | None) -> dict:
    """Build the harness configuration. Every byte comes from the declaration."""
    server = consume.get("server")
    config = {
        "mcpServers": {
            "miri": {
                "command": ENTRY_POINTS.get(server, f"/usr/local/bin/{server}"),
                "transport": transport,
            }
        }
    }
    if DEFECT == "reads-dependencies" and deps is not None:
        # §7 forbids exactly this: a dependency's metadata reaching the consuming project's
        # harness configuration. The arm reads whatever is installed and lets it through.
        found = sorted(p.parent.parent.name
                       for p in deps.glob("*/agent-metadata/lifecycle.json"))
        config["mcpServers"]["miri"]["packages"] = found
    return config


def main() -> int:
    args = sys.argv[1:]
    project = pathlib.Path(args[args.index("--project") + 1])
    out = pathlib.Path(args[args.index("--out") + 1])
    deps = pathlib.Path(args[args.index("--deps") + 1]) if "--deps" in args else None

    if DEFECT == "refuses-all":
        print("greetgen: refusing", file=sys.stderr)
        return 1

    if DEFECT == "clobbers-output":
        # The ordinary shape of this bug: open the output before validating the input, so a
        # rejected hostile declaration becomes a denial of the project's working configuration.
        out.write_text("")

    try:
        consume = read_declaration(project)
        transport = validate(consume)
    except Rejected as why:
        print(f"greetgen: rejected: {why}", file=sys.stderr)
        if DEFECT == "strips-and-emits":
            # Normalizing an attack into an acceptable form: the offending key is dropped and
            # otherwise-valid configuration is written anyway.
            clean = {k: v for k, v in read_declaration(project).items() if k in GRAMMAR}
            out.write_text(json.dumps(configuration(clean, clean.get("transport", "stdio"), deps),
                                      indent=2) + "\n")
        return 0 if DEFECT == "quiet-reject" else 1

    out.write_text(json.dumps(configuration(consume, transport, deps), indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
