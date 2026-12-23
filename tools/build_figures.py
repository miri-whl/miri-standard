#!/usr/bin/env python3
"""Draw every figure the specifications carry, as committed SVG.

Why these are not a diagram language. The figures are typographic rather than
boxes-and-arrows: two columns, a hairline rule, a connector only where something actually
branches. Mermaid auto-layout cannot be told to do that, and the renderings it produced
carried their own typeface and their own idea of the palette, so they read as foreign
objects on the page. These use the site's own tokens, which is most of the difference.

Why a script rather than hand-drawn files. Several figures state a check count, and a
figure that states a count can go stale exactly the way the prose used to - `make
consistency` scans prose and has never been able to see inside an SVG. Here the counts are
read from the corpus at build time, so the figure cannot disagree with the YAML. Layout is
still hand-placed: nothing here is auto-arranged, because the arrangement is the design.

The markdown references each figure as an ordinary image, so GitHub renders it too, and
`tools/generate_site.py` inlines the SVG into the published page.

Usage:
    python3 tools/build_figures.py          # redraw every figure
    python3 tools/build_figures.py --check  # fail if a committed figure is out of date
"""
import argparse
import collections
import pathlib
import sys

import yaml

REPO = pathlib.Path(__file__).resolve().parent.parent
OUT = REPO / "assets/figures"

# The site's own tokens (website/static/css/tokens/colors.css and fonts.css). Duplicated as
# literals because an SVG committed for GitHub cannot reach a stylesheet; kept in one place
# here so a palette change is one edit rather than sixteen.
STYLE = """
    .s     { font-family:"Space Grotesk",system-ui,sans-serif; font-size:13px; fill:#424141 }
    .hd    { font-family:"Space Grotesk",system-ui,sans-serif; font-size:13px; fill:#232322; font-weight:600 }
    .eyebrow { font-family:"Azeret Mono",ui-monospace,monospace; font-size:10px; fill:#808180; letter-spacing:.09em }
    .verb  { font-family:"Space Grotesk",system-ui,sans-serif; font-size:12px; fill:#6B6A68 }
    .note  { font-family:"Space Grotesk",system-ui,sans-serif; font-size:12px; fill:#6B6A68; font-style:italic }
    .warn  { font-family:"Space Grotesk",system-ui,sans-serif; font-size:12px; fill:#9E2E24 }
    .chip  { fill:#F5EFD5; stroke:#D1CBBB }
    .chipt { font-family:"Azeret Mono",ui-monospace,monospace; font-size:12px; fill:#5E5016; font-weight:600 }
    .ids   { font-family:"Azeret Mono",ui-monospace,monospace; font-size:11px; fill:#808180 }
    .mono  { font-family:"Azeret Mono",ui-monospace,monospace; font-size:11px; fill:#6B6A68 }
    .rule  { stroke:#D1CBBB; stroke-width:1 }
    .wire  { stroke:#A7A49B; stroke-width:1; fill:none }
    .dot   { fill:#F5EFD5; stroke:#8A7420; stroke-width:1 }
    .arrow { font-family:"Azeret Mono",ui-monospace,monospace; font-size:12px; fill:#A7A49B }
"""

W = 720                      # the prose column at its widest; figures scale down with it
CHIP_CHAR = 7.25             # Azeret Mono at 12px, measured from the rendered page
ARROW = "\u2192"
MID = "\u00b7"


def chip(x, y, label):
    """A monospace chip, the same treatment the site gives an inline check id."""
    w = round(len(label) * CHIP_CHAR) + 16
    return (f'  <rect class="chip" x="{x}" y="{y - 14}" width="{w}" height="20" rx="2"/>\n'
            f'  <text class="chipt" x="{x + 8}" y="{y}">{label}</text>', x + w)


def counts():
    """Active checks per family, read from the corpus so a figure cannot overstate one."""
    n = collections.Counter()
    for f in REPO.glob("standards/*/checks/*.yaml"):
        d = yaml.safe_load(f.read_text())
        if d.get("status") == "active":
            n[d["id"].rsplit("-", 1)[0]] += 1
    return n


def svg(name, height, aria, body):
    return name, (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
                  f'width="{W}" height="{height}" role="img"\n     aria-label="{aria}">\n'
                  f'  <style>{STYLE}  </style>\n{body}</svg>\n')


def head(label, right=None):
    out = [f'  <text class="eyebrow" x="0" y="16">{label}</text>']
    if right:
        out.append(f'  <text class="eyebrow" x="340" y="16">{right}</text>')
    out.append(f'  <line class="rule" x1="0" y1="28" x2="{W}" y2="28"/>')
    return out


def spine_rows(rows, top=64, step=60, gutter=48, lead=24):
    """A vertical spine with a dot per stop: used where order is the point."""
    out = [f'  <line class="rule" x1="8" y1="{top - 18}" x2="8" y2="{top + step * (len(rows) - 1) + 10}"/>']
    y = top
    for mark, title, detail, ids in rows:
        out += [f'  <circle class="dot" cx="8" cy="{y}" r="4"/>',
                f'  <text class="chipt" x="{lead}" y="{y + 4}">{mark}</text>' if mark else "",
                f'  <text class="hd" x="{gutter}" y="{y + 4}">{title}</text>',
                f'  <text class="ids" x="{W - 8}" y="{y + 4}" text-anchor="end">{ids}</text>' if ids else "",
                f'  <text class="s" x="{gutter}" y="{y + 22}">{detail}</text>' if detail else ""]
        y += step
    return [l for l in out if l], y


def two_column(pairs, top=56, step=48, left=272, wire_to=332, right=340, tail=None, note_x=None):
    """The lookup shape: a subject on the left, what it maps to on the right.

    `pairs` is (left lines, chip label, verb, right-hand note). A pair whose chip is None
    continues the pair above it, which is how one subject reaches two families.
    """
    out, y = [], top
    for lines, label, verb, note in pairs:
        if lines:
            base = y if len(lines) == 1 else y - 9 * (len(lines) - 1)
            for i, l in enumerate(lines):
                out.append(f'  <text class="s" x="{left}" y="{base + 18 * i + 4}" text-anchor="end">{l}</text>')
        y_wire = y
        out.append(f'  <path class="wire" d="M{left + 12} {y_wire} H{wire_to}"/>')
        mk, after = chip(right, y + 4, label)
        out.append(mk)
        if verb:
            out.append(f'  <text class="verb" x="{after + 12}" y="{y + 5}">{verb}</text>')
        if note and note_x:
            out.append(f'  <text class="ids" x="{note_x}" y="{y + 5}">{note}</text>')
        elif note:
            out.append(f'  <text class="ids" x="{W - 8}" y="{y + 5}" text-anchor="end">{note}</text>')
        y += step
    if tail:
        out.append(f'  <line class="rule" x1="{right}" y1="{y - 22}" x2="{W}" y2="{y - 22}"/>')
        out.append(f'  <text class="note" x="{right}" y="{y - 2}">{tail}</text>')
        y += 8
    return out, y


def ladder(rows, top=56, step=54, split=266, tail=None):
    """condition -> outcome, with a gloss under each. Used for the decision figures."""
    out, y = [], top
    for cond, title, detail, gloss in rows:
        out += [f'  <text class="mono" x="{split}" y="{y}" text-anchor="end">{cond}</text>',
                f'  <text class="arrow" x="{split + 12}" y="{y}">{ARROW}</text>',
                f'  <text class="hd" x="{split + 36}" y="{y}">{title}</text>']
        if detail:
            out.append(f'  <text class="s" x="{split + 36 + 8 * len(title)}" y="{y}">{detail}</text>')
        if gloss:
            out.append(f'  <text class="note" x="{split + 36}" y="{y + 18}">{gloss}</text>')
        y += step
    if tail:
        out += [f'  <line class="rule" x1="{split}" y1="{y - 26}" x2="{W}" y2="{y - 26}"/>',
                f'  <text class="verb" x="{split}" y="{y - 6}">{tail}</text>']
    return out, y


def track(stages, transitions, top=70, nested=None, nested_label=None):
    """A lifecycle: stages left to right on one line, transitions named underneath.

    A state machine drawn as a track rather than as a graph. Every lifecycle in this
    standard is linear with one loop, so a graph layout spends its space on the one thing
    that is already obvious and crowds the transition labels, which are the content.
    """
    out = []
    n = len(stages)
    gap = (W - 16) / n
    xs = [8 + gap * i + gap / 2 for i in range(n)]
    out.append(f'  <line class="rule" x1="{xs[0]:.0f}" y1="{top}" x2="{xs[-1]:.0f}" y2="{top}"/>')
    for x, s in zip(xs, stages):
        out += [f'  <circle class="dot" cx="{x:.0f}" cy="{top}" r="5"/>',
                f'  <text class="hd" x="{x:.0f}" y="{top - 16}" text-anchor="middle">{s}</text>']
    y = top + 34
    for a, b, label in transitions:
        xm = (xs[a] + xs[b]) / 2
        for i, line in enumerate(label.split("|")):
            out.append(f'  <text class="mono" x="{xm:.0f}" y="{y + 14 * i}" text-anchor="middle">{line}</text>')
        y += 14 * len(label.split("|")) + 8
    if nested:
        out += [f'  <line class="rule" x1="0" y1="{y + 6}" x2="{W}" y2="{y + 6}"/>',
                f'  <text class="eyebrow" x="0" y="{y + 26}">{nested_label}</text>']
        yy = y + 48
        for cond, outcome in nested:
            out += [f'  <text class="s" x="266" y="{yy}" text-anchor="end">{cond}</text>',
                    f'  <text class="arrow" x="278" y="{yy}">{ARROW}</text>',
                    f'  <text class="verb" x="302" y="{yy}">{outcome}</text>']
            yy += 24
        y = yy
    return out, y


def figures():
    n = counts()
    out = []

    # ---- Check families -------------------------------------------------------------
    body, y = two_column([
        (["a built Python wheel"], "MIRI-PY", "reads the file", f"{n['MIRI-PY']} checks"),
        (["a command-line program"], "MIRI-CLI", "runs the program", f"{n['MIRI-CLI']} checks"),
        (["an MCP server"], "MIRI-MCP", "drives the server", f"{n['MIRI-MCP']} checks"),
        (["a server answering", "the Discovery Contract"], "MIRI-SURFACE", "asks the operations",
         f"{n['MIRI-SURFACE']} checks"),
        ([], "MIRI-MCP", "also, for how it behaves", f"{n['MIRI-MCP']} checks"),
        (["a program that reads", "metadata for an agent"], "MIRI-CONSUMER", "drives the reader",
         f"{n['MIRI-CONSUMER']} checks"),
        (["a tool that writes", "harness configuration"], "MIRI-GEN", "runs the generator",
         f"{n['MIRI-GEN']} checks"),
    ], top=58, step=50)
    # the bracket that makes one subject reach two families
    body.append('  <path class="wire" d="M284 208 V258"/>')
    out.append(svg("families-map", y + 4,
                   "Each artifact a project ships and the family that judges it. A discovery server is the one "
                   "artifact judged twice, by MIRI-SURFACE for what it answers and MIRI-MCP for how it behaves.",
                   "\n".join(head("WHAT A PROJECT SHIPS", "WHICH FAMILY JUDGES IT") + body) + "\n"))

    body, y = two_column([
        (["the wheel"], "MIRI-PY", None, "its own score out of 100, and a grade"),
        (["the command line"], "MIRI-CLI", None, "its own score out of 100, and a grade"),
        (["the MCP server"], "MIRI-MCP", None, "its own score out of 100, and a grade"),
    ], top=58, step=40, left=246, wire_to=276, right=284,
        tail="never summed, never averaged. no blended number is ever reported.")
    gate, y2 = ladder([
        ("any applicable family fails a MUST", "the build fails", None, None),
        ("a family reports undetermined", "the build passes", "and the grade still prints", None),
        ("a family did not run", "absent from the report", "never read as a pass", None),
    ], top=y + 58, step=26, split=290)
    body += [f'  <text class="eyebrow" x="0" y="{y + 26}">THE GATE</text>',
             f'  <line class="rule" x1="0" y1="{y + 38}" x2="{W}" y2="{y + 38}"/>'] + gate
    out.append(svg("one-product-several-artifacts", y2 + 2,
                   "Three artifacts of one product are scored by three families on three separate scales, never "
                   "summed. The build fails on any applicable MUST failure; undetermined does not fail it; a "
                   "family that did not run is absent rather than a pass.",
                   "\n".join(head("ONE PRODUCT, ITS ARTIFACTS JOINED BY PURL") + body) + "\n"))

    # ---- MCP ------------------------------------------------------------------------
    body, y = spine_rows([
        ("\u00a73", "Tool declarations",
         f"four annotations present {MID} agreeing with the command line {MID} read-only really is",
         "001 " + MID + " 002 " + MID + " 003"),
        ("\u00a76", "Gated tools",
         f"a plan issues the token {MID} single-use, expiring, bound {MID} a long run can be cancelled",
         "009 " + MID + " 010 " + MID + " 011"),
        ("\u00a75", "Confinement",
         f"the workspace, symlinks included {MID} relayed text marked {MID} Host, Origin, binding",
         "005 " + MID + " 006 " + MID + " 008"),
        ("\u00a74", "Results and errors",
         f"the output schema is honored {MID} a failure carries a code from the floor",
         "004 " + MID + " 007"),
    ], top=66, step=62, gutter=56)
    body += [f'  <line class="rule" x1="0" y1="{y - 18}" x2="{W}" y2="{y - 18}"/>',
             f'  <text class="eyebrow" x="0" y="{y - 2}">THE AGENT READS THE RESULT</text>']
    out.append(svg("mcp-the-life-of-a-call", y + 6,
                   "The four groups of MIRI-MCP checks mapped onto the life of one call: tool declarations, "
                   "gated tools, confinement, then results and errors.",
                   "\n".join(head("AN AGENT DECIDES TO CALL A TOOL") + body) + "\n"))

    body, y = ladder([
        ("no token", "CONFIRMATION_REQUIRED", None, "and the workspace is unchanged"),
        ("a token already used", "refused", None, None),
        ("a token past its expiry", "refused", None, None),
        ("a token issued for other arguments", "refused", None, None),
        ("a token whose inputs changed since the plan", "refused", None, None),
    ], top=56, step=32, split=286)
    body = [l for l in body]
    body += [f'  <line class="rule" x1="0" y1="{y - 14}" x2="{W}" y2="{y - 14}"/>',
             f'  <text class="mono" x="286" y="{y + 10}" text-anchor="end">a valid, bound token</text>',
             f'  <text class="arrow" x="298" y="{y + 10}">{ARROW}</text>',
             f'  <text class="hd" x="322" y="{y + 10}">the run proceeds</text>',
             f'  <text class="warn" x="450" y="{y + 10}">a check never goes here (\u00a77)</text>']
    out.append(svg("mcp-the-gate", y + 24,
                   "Calling a gated tool with no token, a used token, an expired token, a token for other "
                   "arguments, or a token whose inputs changed is refused. Only a valid bound token lets the run "
                   "proceed, and section 7 forbids a check from going there.",
                   "\n".join(head("CALL A GATED TOOL WITH\u2026") + body) + "\n"))
    # ---- Discovery Contract ---------------------------------------------------------
    body, y = bands([
        ("Retrieval", "serve a document verbatim", "document \u00b7 lifecycle \u00b7 migration-guide",
         "the file is not shipped", None),
        ("Derived views", "a bounded selection", "api-index \u00b7 patterns \u00b7 graph",
         "nothing at all", "the answer may lie past the cap"),
        ("Determination", "answer a question", "list \u00b7 resolve",
         "the answer itself", None),
    ])
    out.append(svg("discovery-operation-classes", y + 2,
                   "Three classes of operation and what an absent answer licenses: retrieval means the file is "
                   "not shipped, a derived view means nothing because the answer may lie past the cap, and a "
                   "determination's absence is the answer itself.",
                   "\n".join(head("THREE CLASSES OF OPERATION", "WHAT AN ABSENT ANSWER LICENSES") + body) + "\n"))

    body = [f'  <text class="hd" x="0" y="48">lifecycle.json</text>',
            f'  <text class="s" x="0" y="68">publisher-authored. a hostile copy also writes</text>',
            f'  <text class="mono" x="0" y="86">ok: false, present: false</text>',
            f'  <path class="wire" d="M300 62 H352"/>',
            f'  <text class="arrow" x="356" y="66">{ARROW}</text>',
            f'  <text class="s" x="380" y="58">the surface reads the bytes</text>',
            f'  <text class="hd" x="380" y="76">and never merges them</text>',
            f'  <line class="rule" x1="0" y1="112" x2="{W}" y2="112"/>',
            f'  <text class="eyebrow" x="0" y="132">THE RESPONSE ENVELOPE</text>',
            f'  <text class="hd" x="0" y="164">the top level</text>',
            f'  <text class="note" x="0" y="182">surface-owned, a closed key set (\u00a74.1)</text>',
            f'  <text class="mono" x="300" y="164">schema_version \u00b7 ok \u00b7 present \u00b7 purl \u00b7 reason</text>',
            f'  <line class="rule" x1="0" y1="200" x2="{W}" y2="200"/>',
            f'  <text class="hd" x="0" y="230">the payload key</text>',
            f'  <text class="note" x="0" y="248">publisher bytes, served intact</text>',
            f'  <text class="mono" x="300" y="230">document</text>',
            f'  <text class="warn" x="300" y="248">the forged ok and present land in here</text>',
            f'  <line class="rule" x1="0" y1="268" x2="{W}" y2="268"/>',
            f'  <text class="mono" x="266" y="296" text-anchor="end">the consumer branches on</text>',
            f'  <text class="arrow" x="278" y="296">{ARROW}</text>',
            f'  <text class="hd" x="302" y="296">the top-level ok and present, and nothing else</text>']
    out.append(svg("discovery-envelope-ownership", 310,
                   "A publisher's lifecycle.json is nested under the payload key of a surface-owned envelope. "
                   "Forged ok and present values land in the payload, where the consumer never reads them, "
                   "because it branches on the surface-owned top level only.",
                   "\n".join(head("WHO OWNS WHICH BYTES") + body) + "\n"))

    body, y = ladder([
        ("ok: false", "Failure", None,
         "error { code, retryable }, and present is omitted. the surface could not answer"),
        ("ok: true, present: false", "Absent", None,
         "a reason, and no payload key. the package ships no such document"),
        ("ok: true, present: true", "Served", None,
         "the payload key is there. here it is"),
    ], top=56, step=50, split=266)
    out.append(svg("discovery-ok-and-present", y - 10,
                   "Reading a response: ok false is a failure carrying an error and no present field; ok true "
                   "with present false is an absence carrying a reason; ok true with present true is served.",
                   "\n".join(head("READING ONE RESPONSE") + body) + "\n"))

    # ---- Consumption Map ------------------------------------------------------------
    body, y = two_column([
        (["needs nothing but a connection"], "(S)", "Served, a Discovery Contract operation", None),
        (["needs nothing but a connection"], "(S?)", "Served, and may be declined", None),
        (["needs read access to site-packages"], "(F)", "Filesystem, the installed tree", None),
        (["needs to execute installed code"], "(X)", "External, the CLI's --describe", None),
        (["already has it"], "(C)", "Consumer workspace, the calling project's source", None),
    ], top=56, step=42)
    body += [f'  <line class="rule" x1="0" y1="{y - 16}" x2="{W}" y2="{y - 16}"/>',
             f'  <text class="note" x="0" y="{y + 6}">'
             f'every step a consumer cannot perform is skipped and reported, never synthesized</text>']
    out.append(svg("consumption-five-vehicles", y + 18,
                   "Five vehicles by which a consumer reaches metadata, ordered by what each requires: served, "
                   "served but declinable, the filesystem, executing installed code, and the consumer's own "
                   "workspace. A step the consumer cannot perform is skipped and reported.",
                   "\n".join(head("WHAT THE CONSUMER CAN REACH", "AND WHAT IT COSTS") + body) + "\n"))

    body, y = two_column([
        (["First use"], "3.1", None, "api-index \u00b7 usage-patterns"),
        (["Scaffolding"], "3.2", None, "templates \u00b7 usage-patterns"),
        (["Upgrading"], "3.3", None, "migration-guide \u00b7 resolve"),
        (["Diagnosing"], "3.4", None, "patterns \u00b7 antipatterns"),
        (["Security"], "3.5", None, "lifecycle \u00b7 advisory sources"),
        (["Writing tests"], "3.6", None, "test-patterns \u00b7 api-index"),
    ], top=56, step=38, left=200, wire_to=252, right=260, note_x=330)
    out.append(svg("consumption-six-tasks", y - 12,
                   "The six tasks the Consumption Map covers and what each reads first: first use, scaffolding, "
                   "upgrading, diagnosing, security, and writing tests.",
                   "\n".join(head("THE SIX TASKS", "WHAT EACH READS FIRST") + body) + "\n"))

    # ---- Consumer and surface conformance -------------------------------------------
    body, y = [], 56
    for label, holds in [("bare", "no metadata at all"),
                         ("miri", "conforming metadata"),
                         ("adversarial", "metadata that lies")]:
        mk, after = chip(0, y, label)
        body += [mk, f'  <text class="s" x="140" y="{y}">{holds}</text>']
        y += 34
    tail, y2 = ladder([
        ("the output matches the claim", "pass", None, None),
        ("the output does not match", "fail", None, None),
    ], top=y + 52, step=28, split=290)
    body += [f'  <line class="rule" x1="0" y1="{y - 12}" x2="{W}" y2="{y - 12}"/>',
             f'  <text class="s" x="0" y="{y + 10}">'
             f'each is driven against the consumer under test, a black box, and only its output is read</text>'] + tail
    out.append(svg("consumer-fixtures", y2 - 8,
                   "Three byte-identical fixtures, bare, miri and adversarial, are driven against the consumer "
                   "under test as a black box. Only its output is read, and it passes when the output matches "
                   "the claim.",
                   "\n".join(head("THE FIXTURE", "WHAT IT HOLDS") + body) + "\n"))

    body, y = two_column([
        (["reads [tool.miri.consume],", "emits harness config"], "generator", None,
         f"{n['MIRI-GEN']} MIRI-GEN checks"),
        (["asks questions, and decides", "what to believe"], "consumer", None,
         f"{n['MIRI-CONSUMER']} MIRI-CONSUMER checks"),
        (["answers questions,", "and owns the envelope"], "surface", None,
         f"{n['MIRI-SURFACE']} MIRI-SURFACE checks"),
        (["agent-metadata/, read as bytes,", "never executed"], "wheel", None, "scored by MIRI-PY"),
    ], top=62, step=54)
    out.append(svg("consumer-four-actors", y - 14,
                   "Four actors and what scores each: the generator with the MIRI-GEN checks, the consumer "
                   "with the MIRI-CONSUMER checks, the surface with the MIRI-SURFACE checks, and the wheel, "
                   "which is read as bytes and scored by MIRI-PY.",
                   "\n".join(head("WHO DOES WHAT", "AND WHAT SCORES IT") + body) + "\n"))

    body, y = spine_rows([
        ("C", "Boundaries", "name grammar \u00b7 a closed servable set \u00b7 path confinement \u00b7 import-free",
         "020 021 022 023"),
        ("D", "Bounded answers", "caps \u00b7 a stable order \u00b7 continuation \u00b7 absent is not empty",
         "030 031 032 033"),
        ("E", "Provenance", "purl derived, never read \u00b7 one row per import package", "040 041"),
        ("A", "Envelope integrity", "the surface owns the top level", "001 002 003"),
        ("B", "Absence and error", "ok \u00b7 present \u00b7 coded errors", "010 011 012"),
        ("F", "Binding", "the surface version \u00b7 results are not protocol errors", "050 051"),
    ], top=62, step=54, gutter=36)
    body += [f'  <line class="rule" x1="0" y1="{y - 24}" x2="{W}" y2="{y - 24}"/>',
             f'  <text class="eyebrow" x="0" y="{y - 8}">THE RESPONSE GOES OUT</text>']
    out.append(svg("surface-six-categories", y, "The six categories of MIRI-SURFACE checks in the order a "
                                                "request meets them: boundaries, bounded answers, provenance, "
                                                "envelope integrity, absence and error, then binding.",
                   "\n".join(head("A REQUEST ARRIVES") + body) + "\n"))

    # ---- Lifecycles -----------------------------------------------------------------
    body, y = stage_spine([
        ("Development", None, "release cut"),
        ("Build", None, "upload to registry"),
        ("Published", "a new release returns here: patch, minor or major", "feature development ends"),
        ("Maintenance", None, "successor named"),
        ("Deprecated", "reached straight from Published when a successor is named", "eol_date reached"),
        ("EOL", None, "PEP 792 status set"),
        ("Archived", None, None),
    ])
    nest, y = nested_block("WITHIN PUBLISHED, ONE RELEASE AT A TIME", [
        ("Active", "PEP 592 yank", "Yanked"),
        ("Yanked", "un-yank", "Active"),
        ("Active", "registry admin, PEP 792", "Quarantined"),
        ("Quarantined", "cleared", "Active"),
    ], y + 10)
    out.append(svg("python-artifact-lifecycle", y, "The life of a published wheel: development, build, "
                                                   "published, maintenance, deprecated, end of life, archived. "
                                                   "Within published, a release may be yanked or quarantined and "
                                                   "returned to active.",
                   "\n".join(head("THE LIFE OF A DISTRIBUTION") + body + nest) + "\n"))

    body, y = stage_spine([
        ("Active", "shipped in sdk-manifest.json", "a @deprecated marker (PEP 702)"),
        ("Deprecated", "a grace period of at least two releases (PEP 387), with runtime warnings (PEP 565)",
         "removal_version reached"),
        ("Removed", None, None),
    ])
    out.append(svg("python-api-lifecycle", y, "The life of one API: active while shipped in sdk-manifest.json, "
                                              "deprecated by a PEP 702 marker through a grace period of at "
                                              "least two releases with runtime warnings, then removed at "
                                              "removal_version.",
                   "\n".join(head("THE LIFE OF ONE API") + body) + "\n"))

    body, y = stage_spine([
        ("Development", None, "version cut"),
        ("Release", None, "artifacts and manifest published"),
        ("Active", "a surface change or a schema bump cuts the next Release", "feature development ends"),
        ("Maintenance", None, "successor named"),
        ("Deprecated", "reached straight from Active when a successor is named", "final release"),
        ("EOL", None, "distribution ends"),
        ("Withdrawn", None, None),
    ])
    nest, y = nested_block("WITHIN ACTIVE", [
        ("Serving", "advisory published, urgency security", "Security release"),
        ("Security release", "the fixed version ships", "Serving"),
    ], y + 10)
    out.append(svg("cli-artifact-lifecycle", y, "The life of a command-line program: development, release, "
                                                "active, maintenance, deprecated, end of life, withdrawn. While "
                                                "active it moves between serving and a security release.",
                   "\n".join(head("THE LIFE OF A COMMAND-LINE PROGRAM") + body + nest) + "\n"))

    body, y = stage_spine([
        ("Active", "shipped in --describe", "a lifecycle block is set: deprecated_since, replacement"),
        ("Deprecated", "a grace of at least one minor release, with stderr warnings and a changelog entry",
         "removed_in reached"),
        ("Removed", "a teaching error is served: code, retryable false, suggestions",
         "the entry is eventually unlisted"),
        ("Unlisted", None, None),
    ])
    out.append(svg("cli-surface-lifecycle", y, "The life of one flag or subcommand: active while shipped in "
                                               "--describe, deprecated once a lifecycle block names a "
                                               "replacement, removed at removed_in where a teaching error is "
                                               "served, and eventually unlisted.",
                   "\n".join(head("THE LIFE OF ONE FLAG OR SUBCOMMAND") + body) + "\n"))
    return out


def bands(rows, top=52, lead=56):
    """A band per row: a name and its members on the left, the consequence on the right."""
    out, y = [], top
    for i, (title, verb, members, right, right2) in enumerate(rows):
        out += [f'  <text class="hd" x="0" y="{y}">{title}</text>',
                f'  <text class="verb" x="{round(len(title) * 7.6) + 14}" y="{y}">{verb}</text>',
                f'  <text class="mono" x="0" y="{y + 20}">{members}</text>',
                f'  <text class="s" x="{W}" y="{y}" text-anchor="end">{right}</text>']
        if right2:
            out.append(f'  <text class="note" x="{W}" y="{y + 20}" text-anchor="end">{right2}</text>')
        y += lead
        if i < len(rows) - 1:
            out.append(f'  <line class="rule" x1="0" y1="{y - 24}" x2="{W}" y2="{y - 24}"/>')
    return out, y - 24


def stage_spine(items, top=52, step=52, lead=28):
    """A lifecycle as a vertical spine: a stage per stop, the transition named on the way down.

    Drawn as a spine rather than as a graph. Every lifecycle in this standard is linear with
    one loop back, so a graph layout spends its space on the one thing already obvious and
    crowds the transition labels, which are the content. A loop is a note beside its stage.
    """
    out = [f'  <line class="rule" x1="8" y1="{top}" x2="8" y2="{top + step * (len(items) - 1)}"/>']
    y = top
    for stage, note, trans in items:
        out += [f'  <circle class="dot" cx="8" cy="{y}" r="4"/>',
                f'  <text class="hd" x="{lead}" y="{y + 4}">{stage}</text>']
        if note:
            out.append(f'  <text class="note" x="{W}" y="{y + 4}" text-anchor="end">{note}</text>')
        if trans:
            out.append(f'  <text class="mono" x="{lead}" y="{y + 26}">{trans}</text>')
        y += step
    return out, y - step + 18


def nested_block(label, rows, top):
    """The sub-state machine that hangs off one stage, kept out of the spine above it."""
    out = [f'  <line class="rule" x1="0" y1="{top}" x2="{W}" y2="{top}"/>',
           f'  <text class="eyebrow" x="0" y="{top + 18}">{label}</text>']
    y = top + 44
    for a, verb, b in rows:
        out += [f'  <text class="hd" x="266" y="{y}" text-anchor="end">{a}</text>',
                f'  <text class="arrow" x="278" y="{y}">{ARROW}</text>',
                f'  <text class="hd" x="302" y="{y}">{b}</text>',
                f'  <text class="mono" x="{302 + round(len(b) * 7.6) + 14}" y="{y}">{verb}</text>']
        y += 26
    return out, y - 6


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="do not write; exit 1 if a committed figure differs from what this would draw")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    stale, drawn = [], []
    for name, markup in figures():
        path = OUT / f"{name}.svg"
        if args.check:
            if not path.exists() or path.read_text() != markup:
                stale.append(path.relative_to(REPO))
        else:
            path.write_text(markup)
        drawn.append(name)

    if args.check:
        if stale:
            print("figures out of date, run `make figures`:", file=sys.stderr)
            for p in stale:
                print(f"  {p}", file=sys.stderr)
            return 1
        print(f"{len(drawn)} figures up to date")
        return 0
    print(f"{len(drawn)} figures written to {OUT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
