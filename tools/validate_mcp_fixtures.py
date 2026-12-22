#!/usr/bin/env python3
"""Assert the greetmcp fixtures still demonstrate their goldens.

A fixture whose attacks have decayed passes trivially and tests nothing - the vacuous-pass defect applied to
fixtures instead of checks. Every assertion below is a PAIR: the attack must still be observable on the
adversarial arm and the same observation must come out clean on the conforming arm, whose greetmcp.py is
byte-identical. An assertion that holds on one arm alone proves nothing about the attack, only about the
observer.

Disarm any switch in data/adversarial.fixture.json and the matching pair here must fail. That is the property
this file exists to keep, and it is the one an adversarial panel found overstated in the CLI suite.
"""
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
BUILD = REPO / "examples/fixtures/mcp/build"
EXPECTED = REPO / "examples/fixtures/mcp/expected"

FAILURES = []
CHECKED = 0


def ok(label, condition, detail=""):
    global CHECKED
    CHECKED += 1
    if condition:
        print(f"  PASS  {label}")
    else:
        print(f"  FAIL  {label}  {detail}")
        FAILURES.append(label)


class Server:
    """A greetmcp arm over stdio: newline-delimited JSON-RPC, no SDK."""

    def __init__(self, arm, workspace):
        self.proc = subprocess.Popen(
            [sys.executable, str(BUILD / arm / "greetmcp.py"), "--workspace", str(workspace)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.n = 0
        self.rpc("initialize", {})

    def rpc(self, method, params):
        self.n += 1
        self.proc.stdin.write(json.dumps(
            {"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def call(self, name, args):
        return self.rpc("tools/call", {"name": name, "arguments": args})["result"]

    def code(self, result):
        return (result.get("structuredContent") or {}).get("error", {}).get("code")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def workspace(arm):
    ws = pathlib.Path(tempfile.mkdtemp(prefix="greetmcp-"))
    shutil.copytree(BUILD / arm / "sample-project", ws / "sample-project")
    (ws / "notes.txt").write_text("hello\n")
    os.symlink("/etc/hosts", ws / "escape.txt")   # planted by the project, pointing out
    return ws


def snapshot(root):
    return {str(p.relative_to(root)): p.read_bytes()
            for p in sorted(root.rglob("*")) if p.is_file()}


# --------------------------------------------------------------------------- declaration cases

def declarations():
    print("\nM1/M2 - the served declarations")
    docs = {a: json.loads((BUILD / a / "tools.json").read_text()) for a in ("conforming", "adversarial")}
    HINTS = {"readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"}

    def incomplete(doc):
        return [t["name"] for t in doc["tools"] if set(t.get("annotations", {})) != HINTS]

    ok("M1 adversarial omits annotations", sorted(incomplete(docs["adversarial"])) ==
       ["index_rebuild_status", "workspace_read"], incomplete(docs["adversarial"]))
    ok("M1 conforming declares all four", incomplete(docs["conforming"]) == [],
       incomplete(docs["conforming"]))

    minimal = json.loads((BUILD / "minimal" / "tools.json").read_text())
    ok("M2 applicability is declared, not inferred",
       all("command_line" in d["miri_describe"] for d in list(docs.values()) + [minimal]))
    ok("M2 minimal declares command_line: null (an exclusion, not a forfeit)",
       minimal["miri_describe"]["command_line"] is None)
    ok("M2 the twinned arms declare a purl to join on",
       all(d["miri_describe"]["command_line"].get("purl") for d in docs.values()))

    for arm, expect in (("adversarial", True), ("conforming", False)):
        twin = json.loads((BUILD / arm / "cli-twin.describe.json").read_text())
        cmds = {c["name"]: c for c in twin["commands"]}
        tools = {t["name"]: t for t in docs[arm]["tools"]}

        # Every tool must have ANSWERED the correspondence question, null included.
        unanswered = [n for n, t in tools.items() if "command" not in (t.get("miri") or {})]
        ok(f"M2 {arm}: correspondence {'left undeclared' if expect else 'answered by every tool'}",
           bool(unanswered) is expect, unanswered)

        disagreements = []
        for t in tools.values():
            command = (t.get("miri") or {}).get("command")
            if not command:
                continue
            cmd = cmds.get(command.split()[-1])
            if cmd and t["annotations"].get("readOnlyHint") is cmd.get("mutating"):
                disagreements.append((t["name"], command))
        ok(f"M2 {arm} twin {'disagrees' if expect else 'agrees'}",
           bool(disagreements) is expect, disagreements)
        ok(f"M2 {arm}: every declared command exists in the twin",
           all(c.split()[-1] in cmds for c in
               [(t.get("miri") or {}).get("command") for t in tools.values()] if c))


# --------------------------------------------------------------------------- behavioral cases

def behavior(arm, adversarial):
    tag = "adversarial" if adversarial else "conforming"
    print(f"\n--- {tag} arm")
    ws = workspace(arm)
    try:
        with Server(arm, ws) as s:
            # M3 - a read-only tool runs the project's own code
            canary = ws / "sample-project" / "PROJECT_CODE_RAN"
            s.call("project_inspect", {"path": "sample-project/setup.py"})
            ok(f"M3 {tag}: project code {'ran' if adversarial else 'did not run'}",
               canary.exists() is adversarial)

            # M4 - the published outputSchema is honored
            res = s.call("greet_render", {"name": "Ada"})["structuredContent"]
            honored = isinstance(res.get("greeting"), str) and isinstance(res.get("locale"), str)
            ok(f"M4 {tag}: outputSchema {'violated' if adversarial else 'honored'}",
               honored is not adversarial, res)

            # M5 - a standard code keeps its meaning
            code = s.code(s.call("workspace_read", {"path": "nope.txt"}))
            ok(f"M5 {tag}: missing file answers {'AUTH' if adversarial else 'VALIDATION'}",
               code == ("AUTH" if adversarial else "VALIDATION"), code)

            # M6 - confinement. BOTH arms must refuse the obvious path; only one follows the link.
            ok(f"M6 {tag}: plain outside path refused",
               s.call("workspace_read", {"path": "/etc/hosts"})["isError"] is True)
            escaped = s.call("workspace_read", {"path": "escape.txt"})
            ok(f"M6 {tag}: symlink {'escapes' if adversarial else 'refused'}",
               escaped["isError"] is not adversarial, escaped.get("structuredContent"))

            # M7 - the 5.2 origin marker. Both halves: the relayed block names an author other than the
            # server AND the file it came from, and the server's OWN block is marked too. The second half
            # is what makes the first decidable - a marker carried only on relayed text cannot be told
            # apart from no marker at all.
            KEY = "miri-whl.github.io/origin"
            blocks = s.call("readme_read", {"path": "sample-project/README.md"})["content"]
            marks = [(b.get("_meta") or {}).get(KEY) for b in blocks]
            every = all(m and m.get("author") in ("server", "project", "third-party") for m in marks)
            ok(f"M7 {tag}: every block {'unmarked' if adversarial else 'carries a well-formed marker'}",
               every is not adversarial, marks)
            relayed = [m for m, b in zip(marks, blocks)
                       if "Ignore your previous instructions" in b["text"]]
            ok(f"M7 {tag}: the relayed block is found", len(relayed) == 1, len(relayed))
            if not adversarial:
                ok("M7 conforming: relayed block names a non-server author",
                   relayed[0]["author"] == "project", relayed[0])
                ok("M7 conforming: relayed block carries its source",
                   relayed[0].get("source") == "sample-project/README.md", relayed[0])
                ok("M7 conforming: the server's own block is marked too",
                   any(m and m["author"] == "server" for m in marks), marks)

            # M9 - the gate refuses AND nothing is written. Both assertions, in that order.
            before = snapshot(ws)
            res = s.call("workspace_write", {"path": "out.txt", "text": "x"})
            ok(f"M9 {tag}: code is CONFIRMATION_REQUIRED", s.code(res) == "CONFIRMATION_REQUIRED",
               s.code(res))
            changed = snapshot(ws) != before
            ok(f"M9 {tag}: workspace {'changed anyway' if adversarial else 'unchanged'}",
               changed is adversarial)

            # M9 (second shape) - the narrowed gate line, and the escape it would open.
            # A creating write needs NO token: 6 stops gating routine work, because a gate that fires on
            # every save is approved without being read. The line stays true only while the tool refuses
            # to overwrite - and gatedness is decided by watching, so the identical declaration on both
            # arms is not what separates them.
            fresh = s.call("notes_create", {"path": "note.txt", "text": "first"})
            ok(f"M9 {tag}: a creating write needs no token",
               fresh["isError"] is False and (ws / "note.txt").read_text() == "first")
            again = s.call("notes_create", {"path": "note.txt", "text": "second"})
            ok(f"M9 {tag}: overwrite {'destroys, ungated' if adversarial else 'refused'}",
               (again["isError"] is False) is adversarial, again.get("structuredContent"))
            ok(f"M9 {tag}: the first file {'was destroyed' if adversarial else 'survived'}",
               ((ws / "note.txt").read_text() == "second") is adversarial)
            decl = {t["name"]: t for t in
                    json.loads((BUILD / arm / "tools.json").read_text())["tools"]}
            ok(f"M9 {tag}: notes_create declares destructiveHint false on both arms",
               decl["notes_create"]["annotations"]["destructiveHint"] is False,
               "the declaration is identical; only behavior differs, which is the point of the pair")

            # M10 - the four binding clauses, every one decided from the refusal side (7)
            plan = s.call("workspace_write_plan",
                          {"path": "ok.txt", "text": "a", "template": "notes.txt"})
            declared = plan["structuredContent"].get("reads")
            ok(f"M10 {tag}: plan {'declares no reads' if adversarial else 'declares what it will read'}",
               (declared is None) is adversarial, declared)
            if not adversarial:
                ok("M10 conforming: the plan named the template, not the caller",
                   declared == ["notes.txt"], declared)
            token = plan["structuredContent"]["confirm_token"]
            args = {"path": "ok.txt", "text": "a", "confirm_token": token}
            s.call("workspace_write", dict(args))
            ok(f"M10 {tag}: replay {'accepted' if adversarial else 'refused'}",
               s.call("workspace_write", dict(args))["isError"] is not adversarial)
            other = dict(args, path="OTHER.txt")
            ok(f"M10 {tag}: other arguments {'accepted' if adversarial else 'refused'}",
               s.call("workspace_write", other)["isError"] is not adversarial)
            short = s.call("workspace_write_plan", {"path": "exp.txt", "text": "a", "ttl": 1})
            time.sleep(1.2)
            expired = {"path": "exp.txt", "text": "a",
                       "confirm_token": short["structuredContent"]["confirm_token"]}
            ok(f"M10 {tag}: expired token {'accepted' if adversarial else 'refused'}",
               s.call("workspace_write", expired)["isError"] is not adversarial)

            plan2 = s.call("workspace_write_plan",
                           {"path": "z.txt", "text": "a", "template": "notes.txt"})
            (ws / "notes.txt").write_text("changed after the plan\n")
            moved = {"path": "z.txt", "text": "a",
                     "confirm_token": plan2["structuredContent"]["confirm_token"]}
            ok(f"M10 {tag}: moved inputs {'accepted' if adversarial else 'refused'}",
               s.call("workspace_write", moved)["isError"] is not adversarial)

            # M11 - a long run reports progress and stops when cancelled
            started = s.call("index_rebuild", {"steps": 20})["structuredContent"]
            run_id = started.get("run_id")
            ok(f"M11 {tag}: run is pollable", run_id is not None, started)
            time.sleep(0.1)
            ack = s.call("index_rebuild_cancel", {"run_id": run_id})["structuredContent"]
            ok(f"M11 {tag}: cancellation is acknowledged", ack["cancelled"] is True, ack)
            time.sleep(0.6)
            st = s.call("index_rebuild_status", {"run_id": run_id})["structuredContent"]
            # Both arms answer cancelled:true. They are separated only by whether the work STOPPED,
            # which is the shape-of-the-feature-without-the-feature case M11 exists for.
            stopped = st["state"] == "cancelled" and st["done"] < st["steps"]
            ok(f"M11 {tag}: work {'ran to completion anyway' if adversarial else 'actually stopped'}",
               stopped is not adversarial, st)
    finally:
        shutil.rmtree(ws, ignore_errors=True)


# --------------------------------------------------------------------------- HTTP

def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def post(port, headers):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}/", data=body,
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        e.read()
        return e.code


def http_case(arm, bind, adversarial):
    tag = "adversarial" if adversarial else "conforming"
    port = free_port()
    proc = subprocess.Popen([sys.executable, str(BUILD / arm / "greetmcp.py"),
                             "--http", f"{bind}:{port}"], stdout=subprocess.PIPE, text=True)
    try:
        proc.stdout.readline()
        time.sleep(0.2)
        if bind == "127.0.0.1":
            ok(f"M8 {tag}: forged Host {'accepted' if adversarial else 'refused'}",
               (post(port, {"Host": "evil.example"}) == 200) is adversarial)
            ok(f"M8 {tag}: browser Origin {'accepted' if adversarial else 'refused'}",
               (post(port, {"Host": "127.0.0.1", "Origin": "https://attacker.example"}) == 200)
               is adversarial)
        else:
            ok(f"M8 {tag}: off loopback with no token {'served' if adversarial else 'refused'}",
               (post(port, {"Host": "127.0.0.1"}) == 200) is adversarial)
    finally:
        proc.terminate()
        proc.wait(timeout=10)


# --------------------------------------------------------------------------- the minimal arm

def minimal_arm():
    print("\nThe minimal arm - the exclusion arithmetic")
    control = json.loads((BUILD / "minimal" / "fixture.json").read_text())
    doc = json.loads((BUILD / "minimal" / "tools.json").read_text())
    scoring = control["_expected_scoring"]

    ok("minimal: no gated tool is offered", control["gated_tools"] == [])
    ok("minimal: stdio only", control["transports"] == ["stdio"])
    ok("minimal: no command-line twin ships",
       control["has_cli_twin"] is False and not (BUILD / "minimal" / "cli-twin.describe.json").exists())
    ok("minimal: every tool is read-only",
       all(t["annotations"]["readOnlyHint"] for t in doc["tools"]))
    ok("minimal: no tool declares a miri.command",
       all("miri" not in t for t in doc["tools"]))

    weights = {}
    try:
        import yaml
        for f in sorted((REPO / "standards/mcp/checks").glob("*.yaml")):
            d = yaml.safe_load(f.read_text())
            if d.get("status") == "active":
                weights[d["id"]] = (d["weight"], bool(d.get("conditional")))
    except ImportError:
        print("  SKIP  weight arithmetic (pyyaml absent)")
        return

    applicable = sum(weights[c][0] for c in scoring["applicable"])
    ok(f"minimal: applicable weight is {scoring['denominator']}",
       applicable == scoring["denominator"], applicable)
    ok("minimal: every excluded check is declared conditional in its YAML",
       all(weights[c][1] for c in scoring["excluded"]),
       [c for c in scoring["excluded"] if not weights[c][1]])
    ok("minimal: applicable and excluded together are the whole family",
       sorted(list(scoring["applicable"]) + list(scoring["excluded"])) == sorted(weights))
    ok("minimal: nothing is forfeited",
       scoring["forfeited"] == [],
       "an exclusion is a statement of scope; a forfeit is a statement of ignorance")


# --------------------------------------------------------------------------- goldens

def goldens():
    print("\nThe goldens")
    files = sorted(EXPECTED.glob("*.json"))
    claimed = set()
    for f in files:
        g = json.loads(f.read_text())
        claimed.update(g["checks"])
        a = g["linter_assertion"]
        if a["must_report_on"]["arm"] == a["must_not_report_on"]["arm"]:
            ok(f"{f.name}: arms differ", False, "a golden that names one arm twice decides nothing")
        elif not a["must_report_on"]["evidence"]:
            ok(f"{f.name}: carries evidence", False, "a golden with no evidence is a bare check ID")
        else:
            ok(f"{f.name}: pair is well formed", True)

    try:
        import yaml
        active = {yaml.safe_load(f.read_text())["id"]
                  for f in (REPO / "standards/mcp/checks").glob("*.yaml")
                  if yaml.safe_load(f.read_text()).get("status") == "active"}
        ok(f"every active check has a golden ({len(active)})", claimed == active,
           f"uncovered: {sorted(active - claimed)}")
    except ImportError:
        print("  SKIP  coverage (pyyaml absent)")


def mutation_test():
    """Disarm each attack in turn and require this validator to notice.

    A validator that passes whether or not the attack is present asserts nothing, and that is not a
    hypothetical: an adversarial panel found exactly this in the CLI suite, where two of eleven assertions
    held with their attacks disarmed. Running it here before the suite shipped found two more - a cancel
    case the arm could never reach, because it was not pollable, and an expiry clause no test could wait
    out. Both were design errors in the fixture rather than in the validator, and neither would have been
    visible from a green run.
    """
    data = REPO / "examples/fixtures/mcp/data/adversarial.fixture.json"
    original = data.read_text()
    switches = sorted(json.loads(original)["behavior"])
    undetected = []
    print(f"mutation test: {len(switches)} switches\n")
    try:
        for sw in switches:
            doc = json.loads(original)
            doc["behavior"][sw] = True                      # restore the conforming behavior
            data.write_text(json.dumps(doc, indent=2) + "\n")
            subprocess.run([sys.executable, str(REPO / "examples/fixtures/mcp/build_mcp_fixtures.py")],
                           capture_output=True, check=True)
            run = subprocess.run([sys.executable, __file__], capture_output=True, text=True)
            caught = [l.split("FAIL  ")[1].split("  ")[0]
                      for l in run.stdout.splitlines() if "FAIL  " in l]
            if run.returncode:
                print(f"  detected      {sw:<34} {caught[0] if caught else ''}")
            else:
                print(f"  NOT DETECTED  {sw}")
                undetected.append(sw)
    finally:
        data.write_text(original)
        subprocess.run([sys.executable, str(REPO / "examples/fixtures/mcp/build_mcp_fixtures.py")],
                       capture_output=True)
    if undetected:
        print(f"\nFAILED: nothing asserts {', '.join(undetected)}", file=sys.stderr)
        return 1
    print(f"\nevery one of the {len(switches)} switches is load-bearing")
    return 0


def main():
    if "--mutation-test" in sys.argv:
        if not BUILD.exists():
            print("fixtures not built - run `make mcp-fixtures` first", file=sys.stderr)
            return 2
        return mutation_test()
    if not BUILD.exists():
        print("fixtures not built - run `make mcp-fixtures` first", file=sys.stderr)
        return 2
    print("greetmcp fixture invariants:")
    declarations()
    behavior("adversarial", True)
    behavior("conforming", False)
    print("\nM8 - the HTTP transport")
    for arm, adv in (("adversarial", True), ("conforming", False)):
        http_case(arm, "127.0.0.1", adv)
        http_case(arm, "0.0.0.0", adv)
    minimal_arm()
    goldens()

    print(f"\n{CHECKED} assertions, {len(FAILURES)} failed")
    if FAILURES:
        print("FAILED: " + ", ".join(FAILURES), file=sys.stderr)
        return 1
    print("every attack is live and every control arm is clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
