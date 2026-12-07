# Equations, named values, units, and result formatting

How to write calculations in a `.bpad` file. The function catalog is in
`functions.md`.

## The dynamic equation element
Every calculation is a `<dynexp>`:
```xml
<dynexp formula="C=Sqrt(A^2+B^2)">
  <expbody>C=Sqrt(A^2+B^2)</expbody>
  <expresult> = 5 ft</expresult>
</dynexp>
```
- `formula` attribute — the literal formula text (the source of truth).
- `<expbody>` — the text Blockpad displays for the formula. Keep it identical to
  the `formula` attribute.
- `<expresult>` — the cached result, written as `" = <value>"` (note the leading
  space and `=`). **Optional** but recommended (see [Results](#results)).
- Optional `mathlayout="on"` renders the formula in 2-D math notation (fractions
  stacked, etc.). Plain (no attribute) shows linear notation. Use `mathlayout="on"`
  for nice-looking engineering reports.

Equations live inside `<paragraph>` elements. Multiple equations on one line are
separated by `<break type="tab" />` with matching `tabstops` on the paragraph:
```xml
<paragraph tabstops="Left 132, Left 252, Left 360">
  <dynexp formula="A=3 ft"><expbody>A=3 ft</expbody></dynexp>
  <break type="tab" />
  <dynexp formula="B=4 ft"><expbody>B=4 ft</expbody></dynexp>
  <break type="tab" />
  <dynexp formula="C=Sqrt(A^2+B^2)">
    <expbody>C=Sqrt(A^2+B^2)</expbody>
    <expresult> = 5 ft</expresult>
  </dynexp>
</paragraph>
```

### Demand/capacity checks
Show the ratio and a text verdict as two live equations:
```
DCR_flex = M_u/φM_n                          (valueformat: 2 decimals)
Check_flex = If(M_u <= φM_n, "OK", "NG")     (escape <= as &lt;= in the attribute)
```
`If` returning text is supported (`If(0<1, "A", "B") = "A"`). Leave the text
result uncached; Blockpad fills it on open.

### Static (non-computing) equations
`<staticexp>` shows math notation that does **not** calculate — for writing a
formula symbolically before plugging in numbers. Use sparingly.

## Formula syntax
Type a formula the way you would in a spreadsheet; Blockpad renders it as math.

### Named values (assignment)
```
name = expression
```
- `M = 150 kip*ft`
- `area = length * width`
- Reference a named value by writing its name in a later formula.
- Text value: `material = "steel"` (double or single quotes).
- Array/multiple assignment: `[x, y] = [3 ft, 4 ft]`.

Naming follows the rules in `document-structure.md` (no leading digit, no spaces
in the *identifier*, case-sensitive, not a cell-ref).

**Greek letters and subscripts (important — this is a common mistake):**
- Use the **actual Unicode Greek character**, typed directly:
  `τ_allow = 40 MPa`, `φ = 0.9`, `ω = N to rad/s`, `σ_max = 250 MPa`, `ε = 0.045 mm`.
- **Do NOT use LaTeX commands** like `\tau`, `\phi`, `\sigma` — Blockpad renders
  them as the literal text `\tau`, not the letter.
- Subscripts use an underscore: `M_n`, `d_1`, `P_u`, `θ_AB`. They render as math
  automatically (`M_n` → Mₙ). Combine with Greek: `φ_b`, `τ_allow`.
- Common letters to copy: `α β γ δ ε θ λ μ ν π ρ σ τ φ ψ ω Δ Σ Φ Ω`.
The reliable recipe is **Unicode letter + underscore subscript**. (A
LaTeX-style `\(x_1^+\)` wrapper exists for rare superscript cases, but prefer the
plain Unicode+underscore form, which is what Blockpad's own files use.)

### Operators
| Kind | Operators |
|---|---|
| Arithmetic | `+  -  *  /  ^` (`^` = exponent) |
| Comparison | `==  !=  <>  <  >  <=  >=` |
| Lambda | `=>`  (e.g. `x => x^2`) |
Built-in constants (no parentheses): `pi` / `π`, `e`, `i` / `j` (imaginary).
Don't use these as value names (`e` for eccentricity, `i` for an interest rate) —
pick `e_ecc`, `i_rate`.
With arrays, `+ - * /` do matrix math, falling back to element-wise when shapes
differ.

### Units — the core feature
Attach a unit by typing it right after the number:
```
50 ft        100 m/s        10 kN/m        5 kN/100 mm^2
```
Compound units use `*`, `/`, `^`:  `m^3/min`, `ft*lb`, `m/s^2`.
Convert with the `to` keyword, anywhere in a formula:
```
Pressure = 5 kN/100 mm^2 to MPa            => 50 MPa
result   = 100 cm to ft
angle    = Atan(3/4) to deg
length   = 2.5 m to ft in                  (compound display: feet & inches)
```
Compound display formats reachable with `to`: `ft in`, `deg min sec`,
`hr min sec`, `day hr min`, etc.
Mixed fractions are written `(whole numerator/denominator)`, e.g.
`(0 1/2)*9.8 m/s^2`. Foot-inch input like `4 ft 3 in` is understood.
Remove units by dividing by `1 unit` (`v/1 m`); add by multiplying (`v*1 m`).
Mismatched units (`5 m + 5 kN`) produce an error.

### Trust the units — don't re-derive conversion factors (common mistake)
Blockpad knows the physics of its units, including rotational ones. **Do not
manually insert factors it already carries.** The classic trap:
- `rpm` is a true rotational-rate unit (revolutions per minute) and **already
  includes the 2·π** (1 rev = 2π rad). So for a speed `N = 1750 rpm`, the angular
  velocity is just `ω = N to rad/s` (= 183.3 rad/s). Writing `ω = 2*π*N` is
  **wrong** — it multiplies by 2π a second time (giving 1151 rad/s).
- Likewise `Hz` already means cycles/s. Convert with `to`; don't add `2*π` by hand.
- General rule: express the given quantity in its natural unit (`rpm`, `Hz`,
  `deg`, `°C`) and use `to` for the unit you want. Let Blockpad do the conversion
  rather than hand-coding `/60`, `*2*pi`, `*1000`, etc. If you find yourself
  typing a numeric conversion constant, check whether a unit token does it.

### Rounding a unit value to a multiple (Ceiling/Floor)
`Ceiling(value, multiple)` with a **unit** on the multiple often errors with
`Units null and <unit> are incompatible`. Use a **unitless** multiple and convert
the display:
```
d_used = Ceiling(d, 5) to mm        ✓  rounds up to the next 5 mm  (= 30 mm)
d_used = Ceiling(d, 5 mm)           ✗  may raise a units-incompatibility error
```
The same unitless-argument rule applies to `Floor`. Note that `Round`, `RoundUp`
and `RoundDown` take a **number of digits**, not a multiple (`RoundUp(d/1 mm, 0)
* 1 mm` rounds up to the next whole mm); use `Ceiling`/`Floor` when you want a
multiple like 5 mm or 1/8 in.

Prefer explicit compound units over shorthand like `klf`, `ksf`, `plf`, `pcf`:
write `kip/ft`, `kip/ft^2`, `lb/ft`, `lb/ft^3`. Compound forms always resolve;
shorthand tokens may or may not exist in Blockpad's unit table.

Common unit abbreviations: length `in ft m mm cm km`; force `lb kip N kN`;
moment `kip*ft kN*m`; mass `kg lb g`; pressure `psi ksi Pa kPa MPa` (or compound
`kN/m^2`); volume/flow `ft^3 m^3 m^3/min`; velocity/accel `ft/s m/s m/s^2`;
temperature `C F K`; angle `deg rad`; time `sec min hr day`. When unsure of a
unit's exact token, prefer SI/US tokens above or build it compound; Blockpad
auto-corrects close matches and flags unknown units on open.

### Custom (user-defined) functions
Declare like a named value whose name takes parameters:
```
hypotenuse(A, B) = Sqrt(A^2 + B^2)
```
Call it like any function: `hypotenuse(3 ft, 4 ft)`. Definitions may reference
document values and may nest. Inline/lambda form: `(x) => x^2` (drop the parens
for a single arg: `x => x^2`). Custom functions appear as `<dynexp>` like any
equation. In a cell, a function value looks like
`<c formula="(A, B) =&gt; Sqrt(A^2 + B^2)" />` or with the `function` keyword:
`formula="function(A, B) =&gt; Sqrt(A^2+B^2)"`.

## Results
Blockpad **recomputes formulas when it opens a file** (verified: opening a file
whose equations have no stored result, or a deliberately wrong stored result,
shows the correct recomputed value). So a correct `formula` attribute is the real
source of truth, and Blockpad will overwrite any stale cached value on open.
Cached `<expresult>` / `<num>` values still matter: they are what the file shows
*before* a recompute and in any static rendering (e.g. exporting/printing to PDF
without first letting it recompute), and they let you self-check your formulas.

Strategy for generated documents:
- Always get the **formula** right — correct names, units, function calls. This is
  non-negotiable; Blockpad computes from it.
- Also fill in a **correct cached result** whenever you can compute it reliably
  (compute the arithmetic yourself, e.g. with Python, and format per below). A
  correct cached result makes the file look right the instant it opens and serves
  as a self-check: if your cached value and Blockpad's recomputed value disagree
  when the user opens it, something is off.
- If a result is genuinely hard to compute by hand (a solver root, a complex
  unit reduction), it is acceptable to omit `<expresult>` and let Blockpad fill
  it on open — never invent a wrong number. A missing result is fine; a wrong one
  is misleading.

Format the cached result text as `"<nbsp>= <magnitude> <unit>"` — a leading
**non-breaking space** then `= value`, matching the equation's value format
(default ~3 significant decimals). In Blockpad's own files the leading character is
U+00A0, written `&#160;`: `<expresult>&#160;= 5 ft</expresult>`,
`<expresult>&#160;= 50 MPa</expresult>`, `<expresult>&#160;= 31.25 kN*m</expresult>`.
(Blockpad rewrites this on open, so an ordinary leading space here is not fatal,
but use `&#160;` to match what it produces.)

## Result formatting (value format)
Display precision/format is controlled by a `valueformat` attribute (on the
`<dynexp>`, a `<stylerule>`, a cell, or a field). Forms seen in real files:
```
valueformat="NumberWithFixedCountOfDecimalPlaces(2, {PriorityUnits: []})"
valueformat="GeneralNumber({PriorityUnits: [], HideUnits: true})"
```
- `NumberWithFixedCountOfDecimalPlaces(n, {PriorityUnits: [...]})` — fixed
  decimals. `PriorityUnits` forces display units, e.g. `[1 MPa]`.
- `GeneralNumber({PriorityUnits: [], HideUnits: true})` — general format,
  optionally hide units.
- Other available formats (set via the value-format UI; emit only if needed):
  scientific notation, significant figures, fractions to a chosen denominator.
Most equations need no explicit `valueformat`; rely on the default and reach for
the `to` keyword in the formula to control units, which is simpler and robust.

## Value type elements
When a computed/literal value is cached as a child element (in cells, fields,
dimensions), the type elements are:
```xml
<num>15.625 in^3</num>        <!-- a number, optionally with units -->
<textvalue>steel</textvalue>  <!-- a text/string value -->
<bool>True</bool>             <!-- a boolean -->
<vector>100 in, 200 in, 300 in</vector>   <!-- a 1-D array/vector -->
```
`<dynexp>` uses `<expresult>` text (not these elements); cells/fields/dimensions
use these elements as the cached value.

## Fields (floating cells / dropdowns)
A `<valuefield>` is a single floating spreadsheet cell embedded in text — used for
inline dynamic values and dropdown inputs.

**Whenever you state a computed value inside prose, make it a live field, not
typed text** — so it updates when inputs change. The space before/after the field
**must be a non-breaking space `&#160;`** — an ordinary space (or a pretty-print
newline) next to an inline field is trimmed by Blockpad, joining the value to the
text. Keep the field and its surrounding `&#160;` on the same line:
```xml
<paragraph>The peak contact pressure is&#160;<valuefield type="inline" formula="p_max" showresult="True" valueformat="NumberWithFixedCountOfDecimalPlaces(1, {PriorityUnits: []})"><num>271.0 MPa</num></valuefield>, giving a factor of safety of&#160;<valuefield type="inline" formula="FoS" showresult="True" valueformat="NumberWithFixedCountOfDecimalPlaces(2, {PriorityUnits: []})"><num>5.53</num></valuefield>.</paragraph>
```
(Note `&#160;` before each `<valuefield>` and the `valueformat` to round the
display. No space is needed before the trailing `,`/`.` since punctuation hugs the
value.) General field syntax:
```xml
<!-- inline dynamic value -->
the weight is
<valuefield formula="Weight" showresult="True" type="inline"
            valueformat="NumberWithFixedCountOfDecimalPlaces(1, {PriorityUnits: []})">
  <num>0.1 lb</num>
</valuefield>

<!-- dropdown input bound to a table column -->
<valuefield name="Option" valuedef="FromOptionsOrValue(null, Cubes.A2:A5)"
            showidentifier="True" horzalign="Center">
  <textvalue>A</textvalue>
</valuefield>
```
- `type="inline"` makes the field flow with the text and size to its content.
- `formula="..."` gives it a computed value; `name="..."` names it so other
  formulas can reference it; `valuedef="FromOptionsOrValue(null, <range>)"` makes
  it a dropdown over an array/table range.
- `showresult` / `showidentifier` / `showformula` toggle what is displayed.
