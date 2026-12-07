#!/usr/bin/env python3
"""Open a .bpad file in the installed Blockpad desktop app for visual verification.

Usage:
    python open_in_blockpad.py path/to/file.bpad

This launches the GUI and returns immediately (it does not wait for the app to
close). Verification is then done by a human looking at the window: confirm the
document opens without an error dialog, equations show results, tables/drawings
render, and the layout looks professional.

Blockpad recomputes formulas when it opens a file, so any equation/cell that has
a correct `formula` will display the right result even if the cached result was
missing or stale. Use this step to catch structural problems the static
validator cannot see (a formula that references an undefined name, a unit
mismatch, an ugly layout).
"""
import os
import subprocess
import sys

# Default install location on Windows. Override with the BLOCKPAD_EXE env var.
DEFAULT_EXE = os.path.expandvars(
    r"%LOCALAPPDATA%\Blockpad\appfiles\Blockpad.exe"
)


CANDIDATES = [
    DEFAULT_EXE,
    os.path.expandvars(r"%ProgramFiles%\Blockpad\Blockpad.exe"),
    os.path.expandvars(r"%ProgramFiles%\Blockpad\appfiles\Blockpad.exe"),
]


def find_exe():
    env = os.environ.get("BLOCKPAD_EXE")
    if env:
        return env
    for c in CANDIDATES:
        if os.path.exists(c):
            return c
    return DEFAULT_EXE


def main(path):
    if os.name != "nt" and "BLOCKPAD_EXE" not in os.environ:
        print("Blockpad desktop is a Windows app and this machine is not Windows.")
        print("The file was NOT opened. Tell the user it is statically validated only,")
        print("and ask them to open it in Blockpad and check the results.")
        sys.exit(3)
    exe = find_exe()
    if not os.path.exists(exe):
        print(f"Blockpad.exe not found at: {exe}")
        print("Set the BLOCKPAD_EXE environment variable to the correct path.")
        sys.exit(1)
    if not path.lower().endswith(".bpad"):
        print(f"Not a .bpad file: {path}")
        sys.exit(2)
    if not os.path.exists(path):
        print(f"File not found: {path}")
        sys.exit(1)

    abspath = os.path.abspath(path)
    # Launch detached so this script returns immediately.
    subprocess.Popen([exe, abspath], close_fds=True)
    print(f"Launched Blockpad on: {abspath}")
    print("Ask the user to confirm it opens cleanly and looks correct.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1])
