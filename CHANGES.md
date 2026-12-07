# Changes in this revision

## Bugs fixed
- **Validator missed most real failures.** A file with a first section at
  `level="1"`, a value named `P1` defined twice, duplicate heading ids, an
  `<expbody>` showing a different name from the computed `formula`, no BOM, and
  ordinary spaces beside an inline field passed with one warning. Rewritten:
  per-element inline-spacing check (the old one passed if *any* NBSP existed
  anywhere), cell-ref/reserved/duplicate value names, duplicate ids, dangling
  links and `&[PageRef=…]`, heading hierarchy, expbody/formula mismatch, BOM,
  missing includes/pagesize, embed centering, Library.Geometry in canvases,
  RoundUp/RoundDown/Round with units, LaTeX in text, `\( \)` wrappers.
  Adds `--strict`, `--quiet`, multiple files, no global state.
- **Contradictory naming guidance.** SKILL.md step 2 and conversion.md told the
  model to use `\(A_g\)` / `\(\phi P_n\)`, which the core rules and validator
  forbid. Now Unicode + underscore everywhere.
- **Broken conversion example**: unclosed `<paragraph>` and arithmetic that
  didn't match its own narrative. Replaced with a coherent example.
- **Template had no BOM** and used an ordinary space in `<expresult>`, contrary
  to SKILL.md. Fixed; template now passes `--strict`.
- **TOC section contradicted itself** ("write literal paragraphs" then shows a
  block) and numbered the TOC heading 1 while linking "2. Introduction".
- **RoundUp/RoundDown described as rounding to a multiple** in
  equations-units.md, while functions.md lists them as `(value, digits)`.
- **Eval 3 fixture missing** (`source/hand-calc.md`). Reconstructed in
  `evals/source/`; expected stress corrected to 23.2 MPa (23.16 rounds up).
- Packaged `.skill` had CRLF scripts (breaks the shebang on macOS/Linux).
- SKILL.md said "the user chose visual verification" — leftover development
  context that meant nothing to a new user.
- README install command copied a folder that doesn't exist in the repo.

## Added
- `scripts/bpad_builder.py` — escaping, NBSP at inline boundaries, heading
  numbering/levels, unique ids, default styles/includes/header, BOM; tables
  with rounding/centering; `check()` for DCR + OK/NG. NBSP-safe indenter
  (`ET.indent` silently replaces a lone NBSP tail).
- Engineering content defaults (criteria with code edition, assumptions,
  DCR checks, summary table, prepared/checked footer).
- Fallback when Blockpad can't be opened: report "statically validated only"
  plus a first-open checklist; launcher exits 3 on non-Windows.
- Safer edit workflow (text-level edits, stale cached results, validate the
  original first).
- `tools/package_skill.py` keeps the `.skill` in sync; `.gitattributes` forces LF.
- Eval expectations for all three evals.
