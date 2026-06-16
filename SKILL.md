---
name: blockpad-documents
description: >-
  Create and edit Blockpad documents (.bpad files) — live computational
  engineering documents with units-aware equations, tables, spreadsheets, 2D
  drawings, and solver sections. Use this skill whenever the user wants to make,
  build, generate, write, or edit a Blockpad file or .bpad document; produce an
  engineering calculation report / calc sheet / calc package in Blockpad; or
  CONVERT an existing document (Word/.docx, PDF, plain text, markdown, or a
  photo/scan of hand calculations) into a Blockpad document. Trigger on mentions
  of "Blockpad", ".bpad", or requests to turn calculations, a spec, or a report
  into a live/editable engineering document even when the app is not named, if
  the target is clearly Blockpad. Produces professional, presentable, accurate
  .bpad files that open and recompute in the Blockpad desktop app.
---

# Blockpad documents

Blockpad is a computational-document app (think Word + Excel + Mathcad). A `.bpad`
file is **UTF-8 XML** describing one or more *frames* (reports, spreadsheets) that
hold text, **units-aware equations**, tables, 2D drawings, and solvers, all of
which **recompute live**. This skill generates and edits those XML files so they
open cleanly and compute correctly in Blockpad.

The whole point of Blockpad over a static document is that **numbers are live
equations with units**. A good Blockpad document is not text that looks like
calculations — it is calculations. Optimize for that: real `<dynexp>` equations
with units and cross-references, not numbers typed as prose.

## When to reach for the reference files
SKILL.md is the workflow and the rules you must always follow. Load a reference
only when the document needs that feature — they are detailed and you should read
the relevant one before building that part:

| You are building... | Read |
|---|---|
| Any document — skeleton, reports, headings, text, styling, page setup, headers/footers, sections, naming, **XML escaping** | `references/document-structure.md` |
| Equations, named values, **units**, result formatting, fields | `references/equations-units.md` |
| A built-in function (signatures, by category) | `references/functions.md` |
| Tables or spreadsheets (grids, formulas, cell refs) | `references/tables-spreadsheets.md` |
| 2D drawings / sketches / free-body diagrams / plots | `references/drawings.md` |
| Solver sections, step-by-step sections, scripts | `references/solver-scripts.md` |
| Converting a Word/PDF/text/image source into .bpad | `references/conversion.md` |

There is also a working starter at `assets/template.bpad` (a report with
Blockpad's default style rules, a header, a numbered heading, and equations) —
copy it as a baseline for the polished default look.

## Workflow

### 1. Understand the request
Decide: **create from a prompt** or **convert an existing document**? For a
conversion, read `references/conversion.md` and extract the source first
(Read tool handles PDFs/images; `.docx` via python-docx or unzipping
`word/document.xml`).

Clarify only what materially changes the document and isn't a safe default:
- The engineering content / what is being calculated (if vague).
- Unit system (US customary vs SI) — infer from context if possible.
- Whether they want a full formatted report (title, headers/footers, TOC) or a
  quick calc sheet. Default to a clean professional report.
Don't over-ask; pick sensible defaults (US Letter, the default style rules, a
simple header) and state them.

### 2. Plan the calculation graph
Before writing XML, lay out the calculation as a dependency graph:
- **Inputs** (givens) → named values with units: `f_c = 4000 psi`.
- **Derived values** → equations referencing earlier names: `A_g = b*h`.
- Pick clear variable names (LaTeX-style decoration for subscripts/Greek:
  `\(A_g\)`, `\(\phi P_n\)`, `ε`). Follow the naming rules in
  `references/document-structure.md` (no spaces, not cell-refs).
- Group into sections/headings that match the engineering narrative.

### 3. Compute the numbers yourself
Work out every derived result, with units, **before** writing the file — do the
arithmetic with Python (or by hand for trivial cases) so you can cache correct
results and catch your own formula errors. Getting the math right is the
difference between a document that merely looks professional and one that *is*
accurate. Keep a table of (name → value, unit) as you go.

### 4. Build the .bpad XML
- Start from `assets/template.bpad` or the skeleton in
  `references/document-structure.md`.
- Write the file as **UTF-8 with a BOM**, XML declaration first, `<document
  version="1.8" language="en-us">` root.
- `<include>` the libraries you use; copy the default `<stylerule>` block for a
  clean look.
- One or more `<report>` / `<spreadsheet>` frames, each with a spaced `title` and
  an identifier `name` (no spaces).
- Emit equations as `<dynexp formula="name=expr"><expbody>name=expr</expbody>
  <expresult> = RESULT UNIT</expresult></dynexp>`. Keep `formula` and `<expbody>`
  identical. Use `mathlayout="on"` for nice math notation in reports.
- **Escape XML everywhere** (`&`→`&amp;`, `<`→`&lt;`, `>`→`&gt;`, `"`→`&quot;`).
  This is the #1 source of broken files — lambdas (`x =&gt; y`), comparisons,
  header field codes (`&amp;[Page]`), and string compares all need escaping.
  Build the XML with a real serializer or escape explicitly; never concatenate
  raw formula strings into attributes. A small Python builder is the reliable way
  to produce a large document — see [Recommended approach](#recommended-approach).

### 5. Validate (static)
Run the bundled validator before opening:
```
python <skill>/scripts/validate_bpad.py path/to/file.bpad
```
It checks XML well-formedness, the document root, frame naming, unescaped
formula characters, and missing equation bodies. Fix every ERROR; review WARNINGs.

### 6. Verify in Blockpad (visual — the real check)
Open the file in the installed app:
```
python <skill>/scripts/open_in_blockpad.py path/to/file.bpad
```
(or run `Blockpad.exe "<abs path>"`). Blockpad **recomputes on open**, so this is
where you confirm: it loads with no error dialog, equations show the expected
results, units resolved correctly, tables/drawings render, and the layout looks
professional. Ask the user to confirm what they see, or check a screenshot. If a
recomputed result differs from your cached value, your formula or units are
wrong — fix and reopen.

### 7. Deliver
Tell the user the file path and give a short summary of what the document
contains and any assumptions/placeholders. Surface any reconciliation
discrepancies (for conversions) or values Blockpad couldn't resolve.

## Recommended approach: build with a small Python script
For anything beyond a few equations, write a short Python script that builds the
XML using `xml.etree.ElementTree` (or `xml.sax.saxutils.escape`) so escaping and
structure are correct by construction, then writes UTF-8 **with a BOM**:
```python
import xml.etree.ElementTree as ET
# ... build tree ...
xml_bytes = ET.tostring(document, encoding="utf-8", xml_declaration=True)
with open(path, "wb") as f:
    f.write(b"\xef\xbb\xbf")          # BOM
    f.write(xml_bytes)
```
This avoids hand-escaping mistakes and makes regenerating after edits trivial.
Keep the build script alongside the output so edits re-run cleanly.

## Core rules (always)
- **Numbers are equations.** Givens are named values; derived quantities are
  formulas referencing them. Never type a computed number as plain prose when it
  should be a live `<dynexp>`.
- **Units on everything.** Attach units to physical quantities; let Blockpad carry
  and convert them. Use the `to` keyword for display units.
- **Correct formula always; correct cached result when you can compute it.**
  Blockpad recomputes on open, so the `formula` is the source of truth. Cache a
  correct `<expresult>` for immediate display and as a self-check. **Never invent
  a wrong-but-precise-looking result** — omit it instead and let Blockpad fill it.
- **Names are identifiers.** No spaces, not cell-refs, unique, case-sensitive; use
  `title` for display names.
- **Escape XML.** Always.
- **Open it in Blockpad before claiming success.** Static validation is necessary
  but not sufficient; the app is the real check and the user chose visual
  verification.

## Presentation defaults (what "professional and presentable" means here)
Apply these unless the user asks otherwise — they are the difference between a
document that looks machine-made and one an engineer would hand in:
- **Heading hierarchy in order:** Title → Heading 1 → Heading 2 → … Top-level
  sections are Heading 1 = `<heading>` with **no `level`** (number `1.`, `2.`).
  Subsections are `<heading level="1">` (number `1.1.`). Never jump straight to
  `level="1"` for the first section (it numbers as `0.1`). See
  `references/document-structure.md`.
- **Greek letters as Unicode** (`τ φ σ ω θ ν ε`), subscripts with `_` (`M_n`,
  `τ_allow`). Never the LaTeX backslash form (`\tau`) — it renders literally.
- **Center tables and drawings:** wrap in `<embed horzalign="Center">`, with an
  empty `<paragraph />` before and after so they are not cramped.
- **Round displayed numbers** via `valueformat` (equations, fields, and every
  numeric table column) — full-precision values like `0.11745 mm` look unfinished.
- **Inline computed values in prose are live fields**, not typed numbers — a
  `<valuefield type="inline" formula="…" showresult="True">`.
- **Use a non-breaking space `&#160;` next to every inline element** (field, span
  style change, link) and in the header page-of-count. Blockpad trims ordinary
  spaces and XML indentation at inline boundaries, so a value or bold run joins the
  surrounding text ("load is3.6kip"). This is the most common formatting bug.
- **Drawings need `<planecontainer>` for any text/label** (force names, dimension
  values, point labels). Geometry primitives alone show no text.
- **Headers:** page-of-count uses `&[Page]` and `&[PageCount]` (never `&[Pages]`,
  which shows `###`).

## Pitfalls checklist (verified failure modes — check every document)
- `&[Pages]` → use `&[PageCount]`.
- First section at `level="1"` → drop `level` so it is Heading 1.
- `\tau`, `\phi`, `\sigma` in a name/formula → use the Unicode letter.
- `2*pi*N` where `N` is in `rpm` (or `Hz`) → those are true rotational units that
  already include the 2π; use `ω = N to rad/s`. Don't hand-code conversion
  constants (`/60`, `*2*pi`, `*1000`) when a unit token does the job.
- `Ceiling(x, 5 mm)` → errors; use `Ceiling(x, 5) to mm` (unitless multiple +
  convert). Same for `Floor`/`RoundUp`/`RoundDown`.
- Table/drawing not centered or cramped → `<embed horzalign="Center">` + spacing
  paragraphs.
- Unrounded table/field values → add `valueformat` style rules.
- Drawing with no visible labels → add `<planecontainer>` text labels.
- Value/bold run joined to adjacent text → put `&#160;` (non-breaking space) at the
  inline boundary; ordinary spaces and indentation there are trimmed.

The validator (`scripts/validate_bpad.py`) flags several of these automatically;
still verify visually in Blockpad.

## Editing an existing .bpad
- Read the file; it is human-readable XML. Locate the frame/section/equation to
  change.
- Prefer small targeted edits to the existing structure (matching its `id`s,
  names, style rules) over regenerating, so you preserve the user's formatting and
  ids. Keep `formula` and `<expbody>` in sync; update or clear stale
  `<expresult>`/cached `<num>` values you change.
- Re-validate and re-open in Blockpad.
