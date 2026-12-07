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
copy it as a baseline for the polished default look — and a builder,
`scripts/bpad_builder.py`, that produces the same baseline from Python (see
[Recommended approach](#recommended-approach-build-with-scriptsbpad_builderpy)).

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
- Pick clear variable names: Unicode Greek + underscore subscripts (`A_g`,
  `φP_n`, `τ_allow`, `ε`). Follow the naming rules in
  `references/document-structure.md`: no spaces, **not cell-ref-shaped** (`P1`,
  `d1`, `L2` are cell addresses — write `P_1`, `d_1`, `L_2`), not a built-in
  constant (`e`, `i`, `j`, `pi` — use `e_ecc`, `i_rate`), one definition per name.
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
  <expresult>&#160;= RESULT UNIT</expresult></dynexp>` (the character before `=` is
  a non-breaking space, as Blockpad writes it). Keep `formula` and `<expbody>`
  identical. Use `mathlayout="on"` for nice math notation in reports.
- **Escape XML everywhere** (`&`→`&amp;`, `<`→`&lt;`, `>`→`&gt;`, `"`→`&quot;`).
  This is the #1 source of broken files — lambdas (`x =&gt; y`), comparisons,
  header field codes (`&amp;[Page]`), and string compares all need escaping.
  Build the XML with a real serializer or escape explicitly; never concatenate
  raw formula strings into attributes. A small Python builder is the reliable way
  to produce a large document — see [Recommended approach](#recommended-approach-build-with-scriptsbpad_builderpy).

### 5. Validate (static)
Run the bundled validator before opening:
```
python <skill>/scripts/validate_bpad.py --strict path/to/file.bpad
```
It checks well-formedness and escaping, BOM, frame/value/table names (spaces,
cell-ref shapes, reserved constants, duplicate definitions), duplicate ids and
dangling links/page refs, heading hierarchy, `formula`/`<expbody>` mismatches,
per-element inline spacing, embed centering, and the formula pitfalls listed
below. Fix every ERROR. With `--strict` warnings fail too; either fix each one or
state in the delivery why it is intentional.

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

**If Blockpad is not reachable** (you are in a Linux/cloud sandbox, or
`open_in_blockpad.py` reports the exe is missing): do not claim the file was
verified. Deliver it as *statically validated, not yet opened*, and give the user
a short checklist of what to look at on first open — any red/error equations,
cached vs. recomputed values on the key results, heading numbering, header page
count, table rounding, drawing labels.

### 7. Deliver
Tell the user the file path and give a short summary of what the document
contains and any assumptions/placeholders. Surface any reconciliation
discrepancies (for conversions) or values Blockpad couldn't resolve.

## Recommended approach: build with `scripts/bpad_builder.py`
For anything beyond a few equations, write a short build script on top of the
bundled builder. It escapes everything, converts spaces at inline boundaries to
`&#160;`, numbers headings (`1.`, `1.1.`) with the correct `level` attributes,
writes default style rules/includes/header, and saves UTF-8 + BOM:
```python
import sys; sys.path.insert(0, "<skill>/scripts")
from bpad_builder import Doc, Eq, Field, Calc

doc = Doc("Beam B-1 Flexure Check", name="BeamB1", project="Project 1234")
r = doc.report
r.heading("Design inputs")                                   # 1.
r.equations(Eq("L = 24 ft", "24 ft"), Eq("w_u = 3.6 kip/ft", "3.6 kip/ft"))
r.heading("Flexure", level=2)                                # 1.1.
r.equations(Eq("M_u = w_u*L^2/8", "259.2 kip*ft"))
r.para("The factored moment is ", Field("M_u", "259.2 kip*ft", decimals=1), ".")
r.check("M_u", "<=", "φM_n", name="flex")                    # DCR + OK/NG
doc.write("beam.bpad")
```
Use `r.raw(element)` for anything the builder doesn't cover (canvas, sections,
solver sections) — build that element with `xml.etree.ElementTree` so it is still
escaped. If you hand-roll ElementTree instead, remember that text after an inline
element goes in that element's `.tail`, and do **not** call `ET.indent` on
paragraphs: it treats a lone `&#160;` tail as blank and replaces it. Keep the
build script next to the output so edits re-run cleanly.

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
- **Names are identifiers.** No spaces, not cell-refs (`P1` → `P_1`), not a
  built-in constant (`e`, `i`, `j`, `pi`), one definition each, case-sensitive;
  use `title` for display names.
- **Escape XML.** Always.
- **Open it in Blockpad before claiming success.** Static validation is necessary
  but not sufficient; the app is the real check. If you cannot open it, say so
  plainly (see step 6).

## Engineering content defaults (what a reviewer expects in a calc)
Unless the user wants a bare calc sheet, structure the report the way a checker
would read it:
1. **Purpose / scope** — one or two sentences: what element, what check.
2. **Design criteria** — governing codes *with edition* (e.g. AISC 360-22, ACI
   318-19), load combinations, material grades. Never invent a code clause number;
   cite only what the user or source gives you, otherwise write the criterion in
   words.
3. **Assumptions** — boundary conditions, simplifications, units system.
4. **Inputs** — named values with units, grouped; source of each non-obvious value.
5. **Calculations** — dependency-ordered equations under numbered headings.
6. **Checks** — demand, capacity, **DCR** with 2 decimals, and an `If(...,"OK","NG")`
   result (`r.check(...)` in the builder). Text results render without a cached
   value; Blockpad fills them on open.
7. **Summary** — a results table of governing DCRs.
Put project, calc title, and page x of y in the header; add prepared-by / checked-by /
date in the footer when the user gives them (leave labelled blanks otherwise).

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
- Value named `P1`, `L2`, `d1` → read as a cell address; use `P_1`, `L_2`, `d_1`.
- Value named `e` (eccentricity), `i`, `j` → collides with a built-in constant.
- `<expbody>` text different from `formula` → the page shows one thing and computes
  another. Keep them identical (the only exception is Blockpad's own show-steps form,
  where `<expbody>` is just the name).

The validator (`scripts/validate_bpad.py`) flags several of these automatically;
still verify visually in Blockpad.

## Editing an existing .bpad
- Read the file; it is human-readable XML. Locate the frame/section/equation to
  change.
- Prefer small targeted edits to the existing structure (matching its `id`s,
  names, style rules) over regenerating, so you preserve the user's formatting and
  ids. Keep `formula` and `<expbody>` in sync; update or clear stale
  `<expresult>`/cached `<num>` values you change.
- Edit as text (string replace on the exact element) rather than parsing and
  re-serialising the whole file with ElementTree: a round-trip drops comments,
  rewrites the declaration, can strip the BOM, and pretty-printing corrupts
  mixed-content spacing. Work on a copy; keep the original until the user confirms.
- When you change an input, every cached result downstream of it is now stale.
  Either recompute and update them all, or delete their `<expresult>`s so Blockpad
  fills them — never leave a mix of old and new.
- Re-validate (run the validator on the original first, so you can tell your new
  warnings from pre-existing ones) and re-open in Blockpad.
