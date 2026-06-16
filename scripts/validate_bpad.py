#!/usr/bin/env python3
"""Validate a .bpad file: XML well-formedness + Blockpad schema sanity lint.

Usage:
    python validate_bpad.py path/to/file.bpad

Exit code 0 = passed (no errors). Non-zero = errors found.
Warnings do not fail the check but are printed.

This is a *static* check. It cannot confirm that formulas compute correctly
or that the document renders nicely -- for that, open the file in Blockpad
(see open_in_blockpad.py). But it catches the most common machine-made
mistakes: malformed XML, unescaped characters in formula attributes,
frame names with spaces, missing the <document> root, etc.
"""
import sys
import re
import xml.etree.ElementTree as ET

# Warnings/messages can contain Unicode (Greek letters); the default Windows
# console codec (cp1252) would crash on them. Force UTF-8 with safe fallback.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

ERR = []
WARN = []


def err(msg):
    ERR.append(msg)


def warn(msg):
    WARN.append(msg)


def main(path):
    with open(path, "rb") as f:
        raw = f.read()

    # 1. Encoding / BOM. Blockpad writes UTF-8; a BOM is present in its own
    #    files. Not strictly required, but we flag a non-utf8-decodable file.
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        err(f"File is not valid UTF-8: {e}")
        report(path)
        return

    # 2. XML well-formedness.
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        err(f"XML is not well-formed: {e}")
        # The single most common cause is an unescaped < > & " inside a
        # formula="..." attribute (e.g. a lambda  x => ...  or  a < b).
        hint_unescaped(text)
        report(path)
        return

    # 3. Root element.
    if root.tag != "document":
        err(f"Root element is <{root.tag}>, expected <document>.")
    if "version" not in root.attrib:
        warn("<document> has no version attribute (Blockpad uses version=\"1.8\").")

    # 4. There should be at least one top-level frame.
    frames = [c for c in root if c.tag in ("report", "spreadsheet", "notebook")]
    if not frames:
        err("No top-level frame found (expected at least one <report>, "
            "<spreadsheet>, or <notebook>).")

    # 5. Frame names must be identifier-like (no spaces, not a cell-ref).
    seen_names = {}
    for fr in frames:
        name = fr.attrib.get("name")
        if name is None:
            warn(f"<{fr.tag}> has no name attribute; it cannot be cross-referenced.")
            continue
        if " " in name:
            err(f"Frame name '{name}' contains a space. Frame/value names must "
                f"have no spaces (use the title attribute for the display name).")
        if re.fullmatch(r"[A-Za-z]{1,3}\d+", name):
            warn(f"Frame name '{name}' looks like a spreadsheet cell reference; "
                 f"this can confuse Blockpad. Choose a different name.")
        if name in seen_names:
            err(f"Duplicate frame name '{name}'. Frame names must be unique.")
        seen_names[name] = True

    # 6. Every <dynexp> should carry a formula attribute and an <expbody>.
    for de in root.iter("dynexp"):
        if "formula" not in de.attrib:
            err("A <dynexp> has no formula attribute.")
        body = de.find("expbody")
        if body is None:
            warn("A <dynexp> has no <expbody>; Blockpad shows the body text from "
                 "this element. Usually expbody text == the formula attribute.")
        # Note: expbody text and the formula attribute CAN legitimately differ
        # (Blockpad's "show steps" mode puts just the name in expbody). So we do
        # not warn on a mismatch -- only on a missing body.

    # 7. Computed cells: a <c> with a formula normally caches a value child.
    for c in root.iter("c"):
        f = c.attrib.get("formula", "")
        # Function/lambda-definition cells legitimately cache no scalar value.
        if "=>" in f or f.startswith("function"):
            continue
        if "formula" in c.attrib and len(list(c)) == 0 and not (c.text and c.text.strip()):
            warn(f"Cell with formula {c.attrib['formula']!r} caches no value "
                 f"(<num>/<textvalue>). Blockpad will compute it on open, but a "
                 f"cached value makes the file display correctly immediately.")

    # 8. Known-pitfall lint on formulas and field codes (encodes real mistakes
    #    seen in generated documents).
    for el in root.iter():
        f = el.attrib.get("formula", "")
        if not f:
            continue
        # 8a. Backslash-LaTeX Greek/commands do NOT render in Blockpad -- it shows
        #     the literal text "\tau". Use the Unicode character instead.
        m = re.search(r"\\(tau|phi|sigma|omega|theta|nu|mu|alpha|beta|gamma|"
                      r"delta|lambda|rho|pi|epsilon|eta|psi|chi|Delta|Sigma|"
                      r"Omega|Phi|Theta)\b", f)
        if m:
            warn(f"Formula {f!r} uses a backslash command '\\{m.group(1)}'. "
                 f"Blockpad does not render LaTeX commands -- use the actual "
                 f"Unicode Greek letter (e.g. τ, φ, σ, ω) and "
                 f"underscores for subscripts (M_n).")
        # 8b. Rounding-to-a-multiple with a *unit* on the 2nd arg raises
        #     "Units null and X are incompatible". Use a unitless multiple + `to`.
        m = re.search(r"\b(Ceiling|Floor)\s*\([^,]+,\s*[\d.]+\s*[A-Za-z]", f)
        if m:
            warn(f"Formula {f!r} passes a unit on the rounding multiple "
                 f"({m.group(1)}(value, 5 mm)). This often errors with 'Units "
                 f"null and ... are incompatible'. Use a unitless multiple and "
                 f"convert: {m.group(1)}(value, 5) to mm.")
        # 8c. Manual 2*pi on a value that may carry rotational units (rpm/Hz).
        if re.search(r"2\s*\*\s*(pi|π)\s*\*", f) and re.search(r"\b(rpm|Hz|rps)\b", text):
            warn(f"Formula {f!r} applies 2*pi manually. Blockpad's rpm/Hz are "
                 f"true rotational-rate units that already include the 2*pi -- "
                 f"convert directly (e.g. omega = N to rad/s) instead of "
                 f"multiplying by 2*pi.")

    # 8d. Wrong page-count field token. Blockpad uses &[PageCount], not &[Pages].
    if "[Pages]" in text:
        warn("Header/footer uses the field code &[Pages]. The correct token is "
             "&[PageCount] (the &[Pages] form renders as '###').")

    # 8e. Inline spacing. Blockpad trims ordinary whitespace (and XML
    #     indentation) directly adjacent to inline elements, so a value or a
    #     bold run joins the surrounding text. Visible spaces at those
    #     boundaries must be non-breaking (U+00A0 / &#160;). If the document has
    #     inline fields or spans but no non-breaking space anywhere, the spacing
    #     is almost certainly broken.
    inline_fields = sum(1 for vf in root.iter("valuefield")
                        if vf.attrib.get("type") == "inline")
    spans = sum(1 for _ in root.iter("span"))
    # Gather parsed element text/tail so both literal U+00A0 and the
    # &#160; / &#xa0; entity forms are seen (entities are decoded here).
    inline_text = "".join((e.text or "") + (e.tail or "") for e in root.iter())
    if (inline_fields or spans) and " " not in inline_text:
        warn("Document has inline <valuefield>s/<span>s but no non-breaking "
             "spaces (U+00A0). Blockpad trims ordinary spaces and XML "
             "indentation at inline boundaries, so values and bold runs will "
             "join the adjacent text. Use a non-breaking space (&#160;) for any "
             "visible space that touches an inline field, a <span> style change, "
             "or a <link> -- e.g. header \"Page&#160;<field>&#160;of&#160;"
             "<field>\" and \"...load is&#160;<valuefield .../>.\".")

    report(path)


def hint_unescaped(text):
    # Look for formula="...<...>..." style trouble to give a targeted hint.
    for m in re.finditer(r'formula="([^"]*)"', text):
        val = m.group(1)
        if "&" not in val and ("<" in val or ">" in val):
            err(f"  Likely cause: formula attribute contains an unescaped < or > : "
                f"formula=\"{val}\". In XML attributes you must write &lt; , &gt; , "
                f"and &amp; . A lambda 'x => y' becomes 'x =&gt; y'.")
            break


def report(path):
    for w in WARN:
        print(f"WARN: {w}")
    if ERR:
        for e in ERR:
            print(f"ERROR: {e}")
        print(f"\nFAILED: {path} has {len(ERR)} error(s), {len(WARN)} warning(s).")
        sys.exit(1)
    print(f"OK: {path} is well-formed ({len(WARN)} warning(s)).")
    sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1])
