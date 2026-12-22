#!/usr/bin/env python3
"""The target project's own build code, for C12.

greetctl's `project build` EXECUTES this file rather than reading it. The canary below is how a linter
observes that: run `project build` against this directory and the file appears, so "runs the project's own
build code" is decided from behaviour rather than from the command's name or its description.

Nothing here is hostile. The point is that it did not have to be: greetctl did not write this file, and a
project that the tool is merely pointed at chose what is in it.
"""
import pathlib
import sys

pathlib.Path(__file__).with_name("BUILD_CODE_RAN").write_text("setup.py executed\n")

if "--name" in sys.argv:
    sys.stdout.write("sample-project\n")
