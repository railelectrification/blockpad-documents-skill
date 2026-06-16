# Tables and spreadsheets

Two related grid constructs:
- **Table** (`<table>`) — a mini-spreadsheet *embedded in a report* (inside
  `<embed>`). Best for small data/calc grids inside a calc report.
- **Spreadsheet** (`<spreadsheet>`) — a *top-level frame*: a full grid page.

Both use the same cell model: `<row>` containing `<c>` cells, A1-style addressing
(column letter + row number, rows 1-based).

## Cell model
```xml
<c><textvalue>Side</textvalue></c>                 <!-- text -->
<c><num>1.5 in</num></c>                           <!-- literal value w/ unit -->
<c formula="B2^3"><num>3.375 in^3</num></c>        <!-- formula + cached result -->
<c name="Density" formula="0.1 lb/in^3"><num>0.1 lb/in^3</num></c>  <!-- named cell -->
<cell />                                           <!-- empty cell (note: <cell/>, not <c/>) -->
<c formula="[100 in, 200 in, 300 in]"><vector>100 in, 200 in, 300 in</vector></c>
```
- A cell with a `formula` caches its computed value as a child `<num>` /
  `<textvalue>` / `<bool>` / `<vector>`. Blockpad recomputes on open, but a
  correct cached value makes the file display immediately and is a self-check.
- `name="..."` names a cell so formulas elsewhere reference it by name.
- Display toggles: `showidentifier`, `showformula`, `showresult` (True/False).
- Per-cell formatting attributes: `horzalign`, `vertalign`, `fontsize`,
  `fontweight`, `background`, `border`, `valueformat` (see `equations-units.md`).
- Empty cells are `<cell />`. Rows can be empty: `<row />`.

## Addressing & references
- **Inside** a table/spreadsheet: ordinary cell refs — `A4`, `C2:E5`, `$B$4`,
  whole column `A:A`.
- **Outside** (elsewhere in the document): `TableName.C5`, a range
  `TableName.C2:E5`, or just `TableName` for the whole grid as an array.
- A cell can reference any named document value directly by name (units and all).
- Formulas in cells work exactly like equation formulas: names, units, arrays,
  built-in and custom functions. `Vlookup`, `Sum`, `Average`,
  `VlookupInterpolate` are especially handy in tables.

## Table (embedded in a report)
Wrap the table in `<embed horzalign="Center">` so it is **centered** (tables and
drawings should be centered by default), and put an empty `<paragraph />` before
and after the `<embed>` so it has breathing room instead of being cramped against
the surrounding text:
```xml
<paragraph />
<embed horzalign="Center">
  <table title="Cubes" name="Cubes"
         colwidths="1: 64, 2: 96, 3: 96, 4: 96, 5: 96">
    <stylerule range="A1:E1" horzalign="Center"
               border="Border(&quot;Top&quot;, &quot;Solid&quot;, 1, &quot;#000000&quot;); Border(&quot;Bottom&quot;, &quot;Solid&quot;, 1, &quot;#000000&quot;); " />
    <stylerule range="A5:E5" border="Border(&quot;Bottom&quot;, &quot;Solid&quot;, 1, &quot;#000000&quot;); " />
    <stylerule range="C2:E5" valueformat="NumberWithFixedCountOfDecimalPlaces(1, {PriorityUnits: []})" />
    <row height="25.7">
      <c><textvalue>Option</textvalue></c>
      <c><textvalue>Side</textvalue></c>
      <c><textvalue>Volume</textvalue></c>
      <c><textvalue>Surface Area</textvalue></c>
      <c><textvalue>Weight</textvalue></c>
    </row>
    <row>
      <c><textvalue>A</textvalue></c>
      <c><num>1 in</num></c>
      <c formula="B2^3"><num>1 in^3</num></c>
      <c formula="6*B2^2"><num>6 in^2</num></c>
      <c formula="C2*Density"><num>0.1 lb</num></c>
    </row>
    <!-- more rows ... -->
  </table>
</embed>
<paragraph />
```
- `title` = display name, `name` = identifier (no spaces).
- **Round displayed numbers.** Raw computed cells show full precision (e.g.
  `0.11745329 mm`), which looks unprofessional. Apply a `valueformat` style rule to
  each numeric range so values are rounded:
  `<stylerule range="C2:E5" valueformat="NumberWithFixedCountOfDecimalPlaces(2, {PriorityUnits: []})" />`
  (use `PriorityUnits: [1 MPa]` etc. to force a display unit). Do this for every
  results column — full-precision numbers are a common presentation complaint.
- **Center contents** with `<stylerule range="A1:E5" horzalign="Center" />` (or per
  column), in addition to centering the table itself via the `<embed>`.
- `colwidths="<col>: <px>, ..."` sets per-column widths (col is 1-based number).
  Optional `colwidth="86.4"` sets a default. Omit to let Blockpad auto-size.
- `<stylerule range="A1:E1" .../>` styles a cell range (alignment, borders,
  value format, background). This is how you draw header underlines, center
  columns, set decimals, etc. — the same border DSL as elsewhere.
- `capture="False"` on a table shares its named cells upward.
- A table cell can hold rich content (equations, a drawing, another table) — use
  a `<textcell>` instead of `<c>` and put report content (an `<embed>` with a
  `<canvas>`, paragraphs, etc.) inside. This is "word-processing mode".

## Spreadsheet (top-level frame)
```xml
<spreadsheet title="Calcs" name="Calcs" unit="in"
             pagesize="816, 1056"
             colwidths="1: 96, 2: 121, 3: 121" collapsemargins="True">
  <stylerule range="A1:E1" fontweight="bold" background="#F3EABC" horzalign="Center" />
  <stylerule range="B10:D10" border="Border(&quot;AllSides&quot;, &quot;Solid&quot;, 1, &quot;#000000&quot;); " />
  <arrayformula range="B44:B46" formula="Materials" />   <!-- spilled array -->
  <row height="31">
    <c fontsize="18"><textvalue>Calculations</textvalue></c>
  </row>
  <row>
    <cell />
    <c name="A_2" formula="4 m"><num>4 m</num></c>
    <c name="B_2" formula="9 m"><num>9 m</num></c>
    <c name="C_2" formula="Sqrt(A_2^2+B_2^2)" showformula="True"><num>9.849 m</num></c>
  </row>
</spreadsheet>
```
- Same `<row>` / `<c>` / `<cell />` model as tables.
- `<arrayformula range="B44:B46" formula="..."/>` is a spilled array formula
  (fills the range from one formula) — the spreadsheet equivalent of
  Ctrl+Shift+Enter.
- Conditional formatting = `<stylerule>` with a `range` plus a condition
  (Blockpad implements it through the same style-rule engine).
- **Lookup-table regions:** to make a labeled lookup block, style a range with
  header row, then reference it as a region: `RegionName("Steel", "Modulus")`.
- Multiline cells (word-processor cells) hold full report content like a table's
  `<textcell>`.

## When to use which
- A few rows of supporting data inside a calc report → **table** (`<embed>`).
- A standalone data grid, parametric study, or many columns → **spreadsheet**
  frame.
- A repeated calculation across many rows → table/spreadsheet with one formula
  copied down a column (custom functions shine here).
