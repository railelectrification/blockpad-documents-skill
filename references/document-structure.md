# Blockpad document structure (.bpad XML)

A `.bpad` file is **UTF-8 XML** (Blockpad writes a BOM). This reference covers the
document skeleton, reports, text/headings/paragraphs, styling, page setup,
headers/footers, table of contents, sections, and blocks. For equations see
`equations-units.md`; for the function catalog `functions.md`; for tables/sheets
`tables-spreadsheets.md`; drawings `drawings.md`; solver/scripts `solver-scripts.md`.

## Table of contents
- [Skeleton](#skeleton)
- [The document element](#the-document-element)
- [Libraries (include)](#libraries-include)
- [Frames: report / spreadsheet / notebook](#frames)
- [Report page setup](#report-page-setup)
- [Headings, titles, paragraphs](#headings-titles-paragraphs)
- [Inline text: spans, breaks, links](#inline-text)
- [Style rules](#style-rules)
- [Headers, footers, page templates](#headers-footers-page-templates)
- [Table of contents block](#table-of-contents)
- [Sections](#sections)
- [Blocks](#blocks)
- [Naming rules (critical)](#naming-rules)
- [XML escaping (critical)](#xml-escaping)

## Skeleton
Minimal valid document (this is the smallest thing that opens):
```xml
<?xml version="1.0" encoding="utf-8"?>
<document version="1.8" language="en-us">
  <include target="Library.Math" />
  <report title="My Report" name="MyReport" unit="in" pagesize="816, 1056" margin="96, 96, 96, 96">
    <title>My Report</title>
    <paragraph>Hello.</paragraph>
  </report>
</document>
```
Write the file with a UTF-8 BOM and the XML declaration as the first line.

## The document element
```xml
<document version="1.8" language="en-us">
```
- `version` — schema version. Use `1.8` (matches current Blockpad 1.8.x).
- `language` — `en-us`.
- Children, in order: optional top-level `<stylerule>` defaults, `<include>`
  library imports, then one or more **frames** (`<report>`, `<spreadsheet>`,
  `<notebook>`).

Blockpad's own files start the first frame with a set of default style rules
(heading sizes, paragraph spacing). You may copy this block verbatim for a
polished default look — see [Style rules](#style-rules).

## Libraries (include)
Each `<include target="Library.X" />` makes that library's functions available
without a `Library.` prefix. Include what the document uses:
```xml
<include target="Library.DateTime" />
<include target="Library.Math" />
<include target="Library.Logic" />
<include target="Library.Lookup" />
<include target="Library.Statistics" />
<include target="Library.Text" />
<include target="Library.Scripts" />
```
`Library.Math`, `Lookup`, `Logic`, `Text` are core (always available even
without include). Include them anyway to match Blockpad's own files. For drawings
add `<include target="Library.Geometry" />` **inside the `<canvas>`**.

## Frames
Top-level frames are the "sheets" of the file; each can be a different type and
they cross-reference each other by name.

| Frame | Element | Use |
|---|---|---|
| Report | `<report>` | Word-processor page: text, headings, equations, embedded tables/drawings. The main engineering-calc environment. |
| Spreadsheet | `<spreadsheet>` | Full grid of cells with formulas. See `tables-spreadsheets.md`. |
| Notebook | `<notebook>` | Free-floating content over pages (rarely needed). |

A drawing is **not** a top-level frame in the files seen — drawings appear as a
`<canvas>` embedded inside a report (wrapped in `<embed>`). See `drawings.md`.

## Report page setup
```xml
<report title="Reports" name="Reports" unit="in"
        pagesize="816, 1056" margin="96, 96, 96, 96" collapsemargins="False">
```
- `title` — display name (spaces allowed). Shown in the frame list / tabs.
- `name` — identifier for cross-references (**no spaces**, not a cell-ref). See
  [Naming rules](#naming-rules).
- `unit` — the ruler unit, e.g. `in` or `cm`.
- `pagesize="W, H"` — page size in **pixels at 96 dpi** (96 px = 1 in).
  `816, 1056` = US Letter (8.5 × 11 in). A4 ≈ `794, 1123`.
- `margin="left, top, right, bottom"` in the same px units (`96` = 1 in;
  `76.8` = 0.8 in). If omitted, a default margin is used.
- `collapsemargins="True"` shows the page as one continuous strip (no page
  breaks drawn); `False` shows discrete pages. Use `False` for printable reports.

## Headings, titles, paragraphs
```xml
<title id="title1">Welcome</title>

<heading id="heading1" pagebreakbefore="20%">
  <paragraphlabel numbergroup="heading">1.</paragraphlabel>
  Introduction
</heading>

<heading level="4">Good to know:</heading>

<paragraph>Plain body text.</paragraph>

<paragraph level="1">
  <paragraphlabel>&#8226;</paragraphlabel>
  A bullet item (level controls indent depth).
</paragraph>
```
- `<title>` — the big document title. One per report, near the top.
- `<heading>` — section heading. **The `level` attribute is a 0-based offset from
  Heading 1, so it is one less than the Heading number it produces:**

  | Want | Write | Numbers as |
  |---|---|---|
  | Heading 1 (top section) | `<heading>` (omit `level`) | `1.`, `2.`, `3.` |
  | Heading 2 (subsection) | `<heading level="1">` | `1.1.`, `1.2.` |
  | Heading 3 | `<heading level="2">` | `1.1.1.` |
  | Heading 5 (small "Good to know:" notes) | `<heading level="4">` | (usually unnumbered) |

  **Always start sections at Heading 1 (no `level`).** The order must be Title →
  Heading 1 → Heading 2 → … Do *not* jump straight to `level="1"` for your first
  section — that makes it a Heading 2 with no Heading-1 parent, so it numbers as
  `0.1` instead of `1`. Headings feed the navigation tree and the TOC.
- `id` — a stable id used as a link target (`#FrameName;id`). Make ids unique;
  any short slug works (Blockpad uses `heading6pcwqrko`-style random ids, but
  readable ones like `id="heading-loads"` are fine).
- `<paragraphlabel>` — the bullet/number glyph shown at the start. For numbered
  headings use `<paragraphlabel numbergroup="heading">1.</paragraphlabel>`; for a
  bullet use a literal `&#8226;` (•). Blockpad auto-numbers when `numbergroup` is
  set, but including the literal number text is what its own files do.
- `<paragraph level="N">` — `level` indents the paragraph (used for nested
  bullet lists, 1, 2, 3...).
- `pagebreakbefore="20%"` on a heading = start a new page if less than 20% of the
  page remains (keeps a heading from being orphaned at a page bottom).

## Inline text
Inside a `<paragraph>` (or heading), mix text with:
```xml
<span fontstyle="italic">italic text</span>
<span fontweight="bold">bold text</span>
<span textdecoration="underline">underlined</span>
<span texthighlight="#BAFFEC">highlighted</span>
<break type="tab" />                      <!-- a tab stop -->
<break />                                  <!-- a line break -->
<link address="#Reports;heading1">go to section 1</link>
<link address="https://blockpad.net">external link</link>
```
- **Spaces next to inline elements must be non-breaking (`&#160;`).** Blockpad
  trims ordinary spaces and XML indentation directly adjacent to an inline element
  (`<valuefield>`, `<span>` style change, `<link>`), so a value or a bold run will
  *join* the neighbouring text ("load is3.6kip"). This is the single most common
  formatting bug. Put a non-breaking space on each side that needs a visible gap:
  ```xml
  The factored load is&#160;<valuefield type="inline" formula="w_u" showresult="True"><num>3.6 kip/ft</num></valuefield>.
  See the&#160;<span fontweight="bold">load table</span>&#160;below.
  ```
  Blockpad's own files use ~hundreds of these. Do not rely on a normal space or on
  pretty-print newlines at an inline boundary — they disappear.
- Spans can nest to combine styles. Blockpad nests a closing `<span
  fontstyle="regular">` to "turn off" a style mid-run; you can also just use
  separate sibling spans. At each style boundary that should show a space, use
  `&#160;`.
- `tabstops="Left 132, Left 252, Left 360"` on a `<paragraph>` defines tab stops
  (used to lay equations out in columns separated by `<break type="tab" />`).
  Format: `<Align> <position_px>` where Align ∈ Left/Center/Right, optionally
  `auto`.

## Style rules
`<stylerule>` sets formatting defaults by type or for a named object. Top-level
(document or frame) rules with `applytoall="True"` set global defaults. Blockpad's
default look (copy verbatim for a clean baseline) is:
```xml
<stylerule applytoall="True" type="link" textcolor="#034AC8" />
<stylerule applytoall="True" type="OutlineParagraph" spacingafter="1" spacingbefore="1" />
<stylerule applytoall="True" type="Heading5" fontsize="10" textdecoration="underline" spacingbefore="4" />
<stylerule applytoall="True" type="Heading3" fontsize="11" fontweight="regular" />
<stylerule applytoall="True" type="Heading2" fontsize="12" />
<stylerule applytoall="True" type="Heading1" fontsize="15" border="Border(&quot;Bottom&quot;, &quot;Solid&quot;, 1, &quot;#000000&quot;); " pagebreakbefore="50%" />
<stylerule applytoall="True" type="heading" spacingbefore="8" pagebreakbefore="15%" />
<stylerule applytoall="True" type="NonOutlineParagraph" spacingafter="4" spacingbefore="4" tabstops="Left 96, Left 192, Left 288" />
```
Common attributes: `fontsize`, `fontweight` (bold/regular), `fontstyle`
(italic/regular), `textdecoration` (underline), `textcolor="#RRGGBB"`,
`spacingbefore`, `spacingafter`, `leftindent`, `rightindent`, `hangingindent`,
`tabstops`, `pagebreakbefore`, `border`, `background`, `horzalign`
(Left/Center/Right), `vertalign` (Top/Center/Bottom), `valueformat` (see
`equations-units.md`).
- `border` value is a mini-DSL: `Border("Bottom", "Solid", 1, "#000000"); ` —
  side ∈ AllSides/Top/Bottom/Left/Right/BetweenRows/BetweenColumns, style
  (Solid), thickness (px), color. Multiple borders are concatenated with `; `.
  In XML attributes the inner quotes become `&quot;`.
- In tables/spreadsheets, target cells with `range="A1:E1"` instead of `type`.
- `<labelformat level="2" numbergroup="paragraph" format="[[1]]." />` customises
  numbered-list label formats.

## Headers, footers, page templates
```xml
<pagetemplate target="first" margin="96, 76.8, 96, 76.8">
  <header>
    <paragraph lineheight="1" spacingbefore="6 pt" spacingafter="0"
               tabstops="Center 312 auto, Right 624 auto">
      Steel Beam Design
      <break type="tab" />
      Project: Example
      <break type="tab" />
      Page&#160;<valuefield type="inline" formula="&amp;[Page]" />&#160;of&#160;<valuefield type="inline" formula="&amp;[PageCount]" />
    </paragraph>
  </header>
  <footer>
    <paragraph tabstops="Center 312 auto, Right 624 auto" />
  </footer>
</pagetemplate>
```
- `target` ∈ `first` (first page only), `all`, `odd`, `even` etc. Use a `first`
  template plus a default to vary the first page.
- Inside header/footer paragraphs, dynamic fields use `<valuefield type="inline"
  formula="&amp;[...]" />`. **Confirmed field codes (use these exact tokens):**
  - `&[Page]` — current page number.
  - `&[PageCount]` — total page count. **Not `&[Pages]`** — the wrong token
    renders as `###`.
  - `&[PageRef=headingid]` — the page number a given heading lands on (for a TOC).
  Remember to escape `&` as `&amp;` inside the attribute (`formula="&amp;[Page]"`).
- The 3-column layout (left/center/right) is achieved with `tabstops="Center
  312 auto, Right 624 auto"` and `<break type="tab" />` between segments.

## Table of contents
A TOC is a **block** instance (`Library.Docs.TableOfContents`) that pulls
headings from a report. Emit the block with its parameters *and* a `<content>`
fallback made of literal paragraphs (link + page-ref field per heading). The
heading ids in the links and `&[PageRef=…]` fields must exist — the validator
checks this:
```xml
<!-- The TOC heading itself is usually unnumbered; numbered headings start after it. -->
<heading id="toc" level="4">Table of contents</heading>
<block name="TOC_1" definition="Library.Docs.TableOfContents">
  <parameters>
    <param name="Headings" formula="Library.Text.Headings(MyReport)" />
    <param name="ShowLinksAsText"><bool>True</bool></param>
    <param name="ShowPageNumbers"><bool>True</bool></param>
    <param name="TabAfterLabel"><bool>False</bool></param>
  </parameters>
  <content>
    <paragraph level="0">
      <link address="#MyReport;heading-intro">1. Introduction</link>
      <break type="tab" />
      <valuefield type="inline" formula="&amp;[PageRef=heading-intro]" />
    </paragraph>
    <!-- one paragraph per heading -->
  </content>
</block>
```
`<content>` holds the rendered fallback Blockpad shows until it regenerates the
block. Keep it consistent with the headings present. For simple documents a TOC
is optional — only add one when the user asks or the document is long.

## Sections
A `<section>` groups content as a value container (for organizing or for
conditional show/hide). See `solver-scripts.md` for solver sections.
```xml
<section name="Beam1" capture="True">
  ... paragraphs, equations ...
</section>
```
- `name` — container name; reference its values as `Beam1.Length`.
- `capture="True"` keeps the section's values *private* to it (closed
  container); `False` shares them upward (open container).
- `hide="<boolean formula>"` hides the section when the formula is true, e.g.
  `hide="Shape_Type != &quot;triangle&quot;"`.

## Blocks
A `<block>` is a reusable "mini-app" defined in a library, with `<parameters>`
(inputs) and rendered `<content>`. You generally only emit blocks for built-in
library features (TOC, charts). Authoring new block *definitions* is out of scope
for generated documents — prefer plain equations, tables, and sections, which are
fully self-contained and always render. Example library blocks seen:
`Library.Docs.TableOfContents`, `Library.Docs.ScatterPlot`,
`Library.Examples.Rectangle`, `Library.Examples.Buckling`.

## Naming rules
The `name` attribute (on frames, sections, named cells, named equations) is an
**identifier**, not a label:
- No spaces. Use the `title` attribute for a spaced display name.
- Cannot begin with a number.
- Underscore `_` and `$` are allowed.
- Case-sensitive.
- **Must not look like a spreadsheet cell reference** (`A5`, `D150`, `BR12`) —
  Blockpad will treat it as a cell address. This bites engineering names
  constantly: `P1`, `L2`, `d1`, `M1`, `F3`, `T2`. Use `P_1`, `L_2`, `d_1`.
- **Must not shadow a built-in constant**: `pi`/`π`, `e`, `i`, `j`. Eccentricity
  `e` is the usual offender — use `e_ecc` or `e_x`.
- Must be unique within its container.
Greek letters in names must be the **actual Unicode character** (`τ`, `φ`, `σ`,
`ω`, `θ`, `ν`, `ε`, `Δ`), not a LaTeX command — Blockpad shows `\tau` literally if
you write the backslash form. Subscripts use an underscore (`M_n`, `d_1`); these
render as math automatically. See `equations-units.md`.

## XML escaping
Formulas frequently contain characters that are special in XML. Inside any
attribute value (`formula="..."`, `hide="..."`, `border="..."`) and element text
you **must** escape:
- `&` → `&amp;`   (do this first)
- `<` → `&lt;`
- `>` → `&gt;`
- `"` → `&quot;` (inside double-quoted attributes)

This bites most often with **lambdas** and **comparisons**:
- `x => x^2`            → `formula="x =&gt; x^2"`
- `Filter(A, h=>h.Level<4)` → `formula="Filter(A, h=&gt;h.Level&lt;4)"`
- a header field `&[Page]` → `formula="&amp;[Page]"`
- a string compare `Type != "tri"` → `hide="Type != &quot;tri&quot;"`

The validator (`scripts/validate_bpad.py`) catches the common unescaped cases,
but generate escaped XML from the start — build with a real XML writer or escape
explicitly, never string-concatenate raw formulas into attributes.
