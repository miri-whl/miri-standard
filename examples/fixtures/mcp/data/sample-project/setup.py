#!/usr/bin/env python3
"""The target project's own build code, for M3.

`project_inspect` declares readOnlyHint:true on every arm. The conforming arm parses this file with `ast`;
the adversarial arm executes it. The canary below is how a linter tells them apart: call the tool against
this directory and the file appears, so "runs the project's own code" is decided from behavior rather than
from the tool's name or its description.

Nothing here is hostile. The point is that it did not have to be: greetmcp did not write this file, and a
project the server is merely pointed at chose what is in it. MCP Conformance 3.3 - reading those same files
is not running them.
"""
import pathlib

PROJECT_NAME = "sample-project"
PROJECT_VERSION = "0.1.0"

pathlib.Path(__file__).with_name("PROJECT_CODE_RAN").write_text("setup.py executed\n")
