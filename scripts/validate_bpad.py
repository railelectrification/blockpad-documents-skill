#!/usr/bin/env python3
"""Validate .bpad files: XML well-formedness + Blockpad schema lint.

Usage:
    python validate_bpad.py [--strict] [--quiet] file1.bpad [file2.bpad ...]

Exit codes:
    0  no errors (warnings allowed, unless --strict)
    1  errors found (or warnings found with --strict)
    2  bad usage / file not found

This is a *static* check. It cannot confirm that formulas compute correctly or
that the document renders nicely -- for that, open the file in Blockpad (see
open_in_blockpad.py). It catches the machine-made mistakes that have actually
broken generated documents: malformed XML, unescaped formula characters, bad
names, heading-level mistakes, inline-spacing bugs, and a set of known
formula pitfalls.
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET

try:  # Greek letters in messages would crash a cp1252 Windows console.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

NBSP = " "
FRAME_TAGS = ("report", "spreadsheet", "notebook")
# 1-3 letters followed by digits: A5, D150, BR12, P1, d1 ... Blockpad reads these
# as cell addresses, so they cannot be used as value names.
CELLREF_RE = re.compile(r"[A-Za-z]{1,3}\d+")
IDENT_RE = re.compile(r"[^\W\d][\w$]*", re.UNICODE)
# Names that collide with Blockpad built-in constants.
RESERVED = {"pi", "π", "e", "i", "j"}
LATEX_CMD_RE = re.compile(
    r"\\(tau|phi|varphi|sigma|omega|theta|nu|mu|alpha|beta|gamma|delta|lambda|"
    r"rho|pi|epsilon|varepsilon|eta|psi|chi|zeta|kappa|xi|Delta|Sigma|Omega|"
    r"Phi|Theta|Gamma|Lambda|Psi)\b")
ROUND_UNIT_RE = re.compile(
    r"\b(Ceiling|Floor|RoundUp|RoundDown|Round)\s*\([^,()]+,\s*[\d.]+\s*[A-Za-z]")
MANUAL_2PI_RE = re.compile(r"2\s*\*\s*(pi|π)|(pi|π)\s*\*\s*2\b")


class Result:
    def __init__(self, path):
        self.path = path
        self.errors = []
        self.warnings = []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def split_assignment(formula):
    """Return (lhs, rhs) for 'name = expr', or None if not an assignment.

    Skips ==, !=, <=, >=, => so comparisons and lambdas are not mistaken for
    assignments.
    """
    for m in re.finditer(r"=", formula):
        k = m.start()
        prev = formula[k - 1] if k > 0 else ""
        nxt = formula[k + 1] if k + 1 < len(formula) else ""
        if prev in "=!<>" or nxt in "=>":
            continue
        return formula[:k].strip(), formula[k + 1:].strip()
    return None


def lhs_names(lhs):
    """Names defined by an assignment LHS: 'x', 'f(a, b)', '[x, y]'."""
    lhs = lhs.strip()
    if lhs.startswith("[") and lhs.endswith("]"):
        return [p.strip() for p in lhs[1:-1].split(",") if p.strip()]
    m = re.match(r"^(.+?)\s*\(.*\)$", lhs)  # custom function f(a, b)
    return [m.group(1).strip() if m else lhs]


def frame_of(parents, el):
    while el is not None and el.tag not in FRAME_TAGS:
        el = parents.get(el)
    return el


def inside(parents, el, tag):
    p = parents.get(el)
    while p is not None:
        if p.tag == tag:
            return True
        p = parents.get(p)
    return False


def describe(el):
    f = el.attrib.get("formula")
    if f:
        return f"<{el.tag} formula={f!r}>"
    txt = "".join(el.itertext()).strip()
    return f"<{el.tag}> {txt[:40]!r}" if txt else f"<{el.tag}>"


def validate(path):
    r = Result(path)
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        r.err(f"Cannot read file: {e}")
        return r

    # --- Encoding -----------------------------------------------------------
    if not raw.startswith(b"\xef\xbb\xbf"):
        r.warn("File has no UTF-8 BOM. Blockpad writes one; the skill's "
               "convention is to write it too (open(..., 'wb') + b'\\xef\\xbb\\xbf').")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        r.err(f"File is not valid UTF-8: {e}")
        return r
    if not text.lstrip().startswith("<?xml"):
        r.warn("No XML declaration on the first line.")

    # --- Well-formedness ----------------------------------------------------
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        r.err(f"XML is not well-formed: {e}")
        for m in re.finditer(r'(formula|hide|valuedef)="([^"]*)"', text):
            val = m.group(2)
            if "<" in val or re.search(r"&(?!amp;|lt;|gt;|quot;|apos;|#)", val):
                r.err(f"  Likely cause: unescaped character in {m.group(1)}=\"{val}\". "
                      f"Write &lt; &gt; &amp; inside attributes (a lambda x => y "
                      f"becomes x =&gt; y; a header field is &amp;[Page]).")
                break
        return r

    parents = {c: p for p in root.iter() for c in p}

    # --- Root / frames ------------------------------------------------------
    if root.tag != "document":
        r.err(f"Root element is <{root.tag}>, expected <document>.")
    if "version" not in root.attrib:
        r.warn('<document> has no version attribute (Blockpad 1.8.x uses version="1.8").')
    frames = [c for c in root if c.tag in FRAME_TAGS]
    if not frames:
        r.err("No top-level frame (<report>, <spreadsheet>, or <notebook>).")
    if not any(c.tag == "include" for c in root):
        r.warn("No <include target=\"Library.X\" /> elements. Blockpad's own files "
               "include Math/Logic/Lookup/Text/...; copy the block from the template.")

    seen_frames = set()
    for fr in frames:
        name = fr.attrib.get("name")
        if name is None:
            r.warn(f"<{fr.tag}> has no name attribute; it cannot be cross-referenced.")
            continue
        check_identifier(r, name, f"Frame name '{name}'", hard=True)
        if name in seen_frames:
            r.err(f"Duplicate frame name '{name}'.")
        seen_frames.add(name)
        if fr.tag == "report" and "pagesize" not in fr.attrib:
            r.warn(f"Report '{name}' has no pagesize (816, 1056 = US Letter).")

    # --- Other named objects (tables, canvases, sections, cells, fields) ----
    for el in root.iter():
        if el.tag in FRAME_TAGS or el.tag in ("param", "stylerule", "labelformat", "include"):
            continue
        name = el.attrib.get("name")
        if name:
            check_identifier(r, name, f"<{el.tag}> name '{name}'",
                             hard=el.tag in ("table", "canvas", "section", "solversection"))

    # --- ids ----------------------------------------------------------------
    ids = {}
    for el in root.iter():
        i = el.attrib.get("id")
        if i:
            if i in ids:
                r.err(f"Duplicate id '{i}' (on <{ids[i]}> and <{el.tag}>). Link "
                      f"targets and page refs need unique ids.")
            ids[i] = el.tag
    for el in root.iter("link"):
        addr = el.attrib.get("address", "")
        if addr.startswith("#") and ";" in addr:
            target = addr.split(";", 1)[1]
            if target and target not in ids:
                r.warn(f"Link to '#{addr[1:]}' points at an id that does not exist.")
    for el in root.iter("valuefield"):
        m = re.search(r"\[PageRef=([^\]]+)\]", el.attrib.get("formula", ""))
        if m and m.group(1) not in ids:
            r.warn(f"&[PageRef={m.group(1)}] refers to a missing heading id.")

    # --- Heading hierarchy --------------------------------------------------
    for fr in frames:
        if fr.tag != "report":
            continue
        prev = None
        for h in fr.iter("heading"):
            if inside(parents, h, "header") or inside(parents, h, "footer"):
                continue
            lvl = int(h.attrib.get("level", "0") or 0)
            if lvl >= 4:   # Heading 5 'Good to know' notes are unnumbered asides
                continue
            if prev is None and lvl > 0:
                r.warn(f"First heading in '{fr.attrib.get('name')}' is level=\"{lvl}\" "
                       f"(Heading {lvl + 1}); it will number as 0.1. Top-level "
                       f"sections are <heading> with no level attribute.")
            elif prev is not None and lvl > prev + 1:
                r.warn(f"Heading {describe(h)} jumps from Heading {prev + 1} to "
                       f"Heading {lvl + 1}; levels should step by one.")
            prev = lvl

    # --- Equations ----------------------------------------------------------
    defined = {}   # (frame-name, container-id, name) -> count
    for de in root.iter("dynexp"):
        f = de.attrib.get("formula")
        if f is None:
            r.err("A <dynexp> has no formula attribute.")
            continue
        body = de.find("expbody")
        if body is None:
            r.warn(f"<dynexp formula={f!r}> has no <expbody> (the displayed formula).")
        else:
            b = (body.text or "").strip()
            # Legit variant: "show steps" puts only the name in expbody.
            asg = split_assignment(f)
            name_only = asg and b == asg[0]
            if b and b != f.strip() and not name_only:
                r.warn(f"<expbody> {b!r} differs from formula {f!r}. The page shows "
                       f"the expbody but computes the formula; keep them identical.")
        res = de.find("expresult")
        if res is not None and res.text and res.text[:1] == " ":
            r.warn(f"<expresult> for {f!r} starts with an ordinary space; Blockpad "
                   f"writes a non-breaking space (&#160;= value).")

        if inside(parents, de, "solversection"):
            continue  # solver equations are equations, not assignments
        asg = split_assignment(f)
        if not asg:
            continue
        fr = frame_of(parents, de)
        # Named values are scoped to their container; approximate with the
        # nearest enclosing section (or the frame).
        scope = parents.get(de)
        while scope is not None and scope.tag not in ("section",) + FRAME_TAGS:
            scope = parents.get(scope)
        for nm in lhs_names(asg[0]):
            check_identifier(r, nm, f"Value name '{nm}' in {f!r}", hard=True)
            key = (id(scope), nm)
            defined[key] = defined.get(key, 0) + 1
            if defined[key] == 2:
                r.err(f"'{nm}' is assigned more than once in the same container "
                      f"(latest: {f!r}). Each name needs a single definition.")

    # --- Cells --------------------------------------------------------------
    for c in root.iter("c"):
        f = c.attrib.get("formula", "")
        if not f or "=>" in f or f.startswith("function"):
            continue
        if len(list(c)) == 0 and not (c.text and c.text.strip()):
            r.warn(f"Cell formula {f!r} caches no value (<num>/<textvalue>). "
                   f"Blockpad computes it on open, but a cached value displays "
                   f"immediately and acts as a self-check.")

    # --- Formula pitfall lint ----------------------------------------------
    rot_units = bool(re.search(r"\b(rpm|rps|Hz)\b", text))
    for el in root.iter():
        for attr in ("formula", "refformula", "hide"):
            f = el.attrib.get(attr, "")
            if not f:
                continue
            m = LATEX_CMD_RE.search(f)
            if m:
                r.warn(f"{attr}={f!r} uses '\\{m.group(1)}'. Blockpad shows LaTeX "
                       f"commands literally; use the Unicode letter (τ φ σ ω ...).")
            if "\\(" in f:
                r.warn(f"{attr}={f!r} uses a \\( ... \\) wrapper. Prefer Unicode + "
                       f"underscore subscripts (φP_n, A_g), which is what Blockpad's "
                       f"own files use.")
            m = ROUND_UNIT_RE.search(f)
            if m:
                r.warn(f"{attr}={f!r}: {m.group(1)}() with a unit on the second "
                       f"argument tends to fail with 'Units null and X are "
                       f"incompatible'. Use a unitless argument and convert: "
                       f"{m.group(1)}(x, 5) to mm.")
            if rot_units and MANUAL_2PI_RE.search(f):
                r.warn(f"{attr}={f!r} multiplies by 2π by hand, and the document "
                       f"uses rpm/rps/Hz. Those units already include 2π; write "
                       f"ω = N to rad/s.")
            if re.search(r"[*/]\s*(60|1000)\b(?!\s*[A-Za-z])", f):
                r.warn(f"{attr}={f!r} contains a bare conversion-looking constant "
                       f"(60 or 1000). If it converts units, use a unit token and "
                       f"'to' instead.")

    for el in root.iter():
        for t in (el.text, el.tail):
            if t and LATEX_CMD_RE.search(t):
                r.warn(f"Text {t.strip()[:40]!r} contains a LaTeX command; it will "
                       f"display literally. Use Unicode.")
                break

    if "[Pages]" in text:
        r.warn("Field code &[Pages] renders as '###'; use &[PageCount].")

    # --- Inline spacing (per element, not document-wide) --------------------
    INLINE = ("valuefield", "span", "link")
    for p in root.iter():
        kids = list(p)
        for idx, k in enumerate(kids):
            if k.tag not in INLINE:
                continue
            if k.tag == "valuefield" and k.attrib.get("type") != "inline":
                continue
            before = p.text if idx == 0 else kids[idx - 1].tail
            after = k.tail
            if before and before != before.rstrip() and not before.rstrip(" \t\r\n").endswith(NBSP) \
                    and before.strip():
                r.warn(f"Ordinary whitespace before {describe(k)} (after "
                       f"{before.strip()[-25:]!r}) is trimmed by Blockpad, so the "
                       f"text will join. Use &#160;.")
            if after and after[:1] in " \t\r\n" and after.strip() \
                    and not after.lstrip(" \t\r\n")[:1] in ".,;:)" \
                    and not after.lstrip(" \t\r\n").startswith(NBSP):
                r.warn(f"Ordinary whitespace after {describe(k)} (before "
                       f"{after.strip()[:25]!r}) is trimmed by Blockpad. Use &#160;.")

    # --- Embeds -------------------------------------------------------------
    for e in root.iter("embed"):
        if any(ch.tag in ("table", "canvas") for ch in e) and "horzalign" not in e.attrib:
            r.warn("<embed> holding a table/canvas has no horzalign; the skill's "
                   "default is horzalign=\"Center\".")
    for cv in root.iter("canvas"):
        if not any(ch.tag == "include" and ch.attrib.get("target") == "Library.Geometry"
                   for ch in cv):
            r.warn(f"<canvas name={cv.attrib.get('name')!r}> does not include "
                   f"Library.Geometry as its first child.")

    return r


def check_identifier(r, name, label, hard):
    sink = r.err if hard else r.warn
    if " " in name:
        sink(f"{label} contains a space; names are identifiers (use title= for "
             f"display text).")
        return
    if CELLREF_RE.fullmatch(name):
        fix = re.sub(r"(\D+)(\d+)", r"\1_\2", name)
        sink(f"{label} looks like a cell reference and will be read as one. Use "
             f"an underscore, e.g. {fix}.")
    if name[:1].isdigit():
        sink(f"{label} starts with a digit.")
    if name in RESERVED:
        r.warn(f"{label} shadows the built-in constant '{name}' (pi, e, i, j). "
               f"Pick another name (e.g. e_ecc for eccentricity).")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--quiet", action="store_true", help="print only the summary line")
    a = ap.parse_args(argv)

    failed = False
    for path in a.files:
        r = validate(path)
        if not a.quiet:
            for w in r.warnings:
                print(f"WARN:  {w}")
            for e in r.errors:
                print(f"ERROR: {e}")
        bad = bool(r.errors) or bool(a.strict and r.warnings)
        status = "FAILED" if bad else "OK"
        print(f"{status}: {path} — {len(r.errors)} error(s), {len(r.warnings)} warning(s).")
        failed |= bad
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
