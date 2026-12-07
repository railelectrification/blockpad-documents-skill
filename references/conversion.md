# Converting existing documents into Blockpad

Goal: turn a static source (Word/PDF calc report, plain-text/markdown notes, a
photo or scan of hand calcs) into a **live** Blockpad document where numbers are
real equations with units, not dead text. The value of Blockpad is that
quantities recompute — so the conversion's job is to recover the *calculation
structure*, not just the words.

## Workflow
1. **Extract the source content.**
   - `.docx`: read the document text/tables (e.g. with `python-docx`, or unzip
     and read `word/document.xml`). Capture headings, paragraphs, tables, and any
     equations/numbers.
   - `.pdf`: read it with the Read tool (it accepts PDFs by page) to get text,
     structure, tables, and figures. For scanned/image PDFs, read the page images
     and transcribe.
   - Plain text / markdown: read directly.
   - Image / photo / scan: read the image and transcribe the calculations,
     including units and intermediate steps.
2. **Recover the calculation graph.** For every numeric line, decide:
   - Is it an **input** (a given) → a named value: `f_c = 4000 psi`.
   - Is it **derived** → an equation referencing earlier names:
     `A_g = b*h`, `φP_n = φ*0.85*f_c*A_g`.
   - Identify the **units** on every quantity. Recovering units is the single
     biggest quality win — `150 kip*ft` not `150`.
   - Preserve the author's **variable names** where sensible, written as Unicode
     Greek + underscore subscripts (`A_g`, `φP_n`, `τ_allow`). Rename any that
     would be cell-ref-shaped (`P1` → `P_1`) or collide with a constant (`e` →
     `e_ecc`), and tell the user about each rename.
3. **Map structure to Blockpad elements** (see `document-structure.md`):
   - Document title → `<title>`. Section headers → `<heading>` (with levels).
   - Narrative → `<paragraph>`. Bullet lists → `<paragraph level="N">` with
     `<paragraphlabel>`.
   - Calc lines → `<dynexp>` equations, laid out with tab stops where the source
     showed columns.
   - Data tables → `<table>` (embedded) or a `<spreadsheet>` frame; turn computed
     columns into cell `formula`s, not static numbers.
   - Figures/sketches → a `<canvas>` rebuilt with primitives if simple
     (free-body diagrams, section sketches); otherwise note the figure and let
     the user paste the original image in-app.
   - Header/footer (project no., page x of y) → a `<pagetemplate>`.
4. **Recompute and reconcile.** Compute each derived value yourself and compare to
   the number printed in the source. If they match, you have likely recovered the
   formula correctly — cache that result in `<expresult>`. If they *don't* match,
   the source may use a different formula, rounding, or hidden assumption: flag it
   to the user rather than forcing a wrong formula to hit the printed number.
5. **Validate & verify.** Run `scripts/validate_bpad.py`, then open in Blockpad
   and confirm the recomputed results match the original document.

## Fidelity guidance
- **Reproduce the engineering, improve the liveness.** Keep the same values,
  units, and answers; the upgrade is that they are now editable equations.
- **Don't silently "fix" the source.** If the original rounds 4.99→5.0 or uses an
  unusual unit, mirror it, but surface anything that looks like an actual error.
- **Tables: make computed columns formulas.** A "Volume = side³" column should be
  `formula="B2^3"`, so changing a side updates volumes. That is the whole point.
- **Lossy parts are OK to defer.** Complex embedded raster figures, bespoke
  formatting, or scanned equations you cannot read confidently: include a clear
  placeholder paragraph and tell the user what to add manually in-app.
- **Ask when the structure is ambiguous.** If you cannot tell whether a number is
  an input or a derived result, ask — it changes the formula graph.

## Example mapping
Source (PDF) line:  `Mu = wu L² / 8 = 3.6 (24)² / 8 = 295 ft-k`
Becomes (inputs elsewhere in the document: `w_u = 3.6 kip/ft`, `L = 24 ft`):
```xml
<paragraph>
  <dynexp mathlayout="on" formula="M_u=w_u*L^2/8">
    <expbody>M_u=w_u*L^2/8</expbody>
    <expresult>&#160;= 259.2 kip*ft</expresult>
  </dynexp>
</paragraph>
```
Recomputing gives 259.2 kip·ft, not the printed 295 — the source has an
arithmetic or transcription error (3.6 × 576 / 8 = 259.2). Keep the correct
formula and result, and report the discrepancy to the user with both numbers. Do
not tweak inputs to reproduce the printed value.
