#!/usr/bin/env python3
"""Rebuild blockpad-documents.skill from the skill files in this repo.

Run from the repo root:  python tools/package_skill.py
Keeps the packaged copy in sync with the source (the committed .skill had
drifted to CRLF line endings) and normalises text files to LF.
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME = "blockpad-documents"
INCLUDE = ["SKILL.md", "assets", "references", "scripts"]
TEXT = {".md", ".py", ".bpad", ".json", ".txt"}

out = ROOT / f"{NAME}.skill"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for item in INCLUDE:
        p = ROOT / item
        files = [p] if p.is_file() else sorted(f for f in p.rglob("*") if f.is_file())
        for f in files:
            if "__pycache__" in f.parts:
                continue
            data = f.read_bytes()
            if f.suffix in TEXT:
                data = data.replace(b"\r\n", b"\n")
            z.writestr(f"{NAME}/{f.relative_to(ROOT).as_posix()}", data)
print(f"wrote {out}")
