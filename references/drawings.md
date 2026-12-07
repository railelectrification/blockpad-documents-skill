# Drawings (2D canvas)

A drawing is a `<canvas>` embedded in a report (inside `<embed>`, often inside a
table `<textcell>` or a paragraph). It is a lightweight 2-D CAD sketch whose
objects can carry Blockpad formulas, so dimensions update when the document's
numbers change. Use drawings for free-body diagrams, beam/section sketches,
geometry figures, and simple plots.

**Center the drawing** by wrapping it: `<embed horzalign="Center"> <canvas …>`.
Drawings (and tables) should be centered by default unless asked otherwise.

## Canvas
```xml
<embed horzalign="Center">
  <canvas title="Canvas 1" name="Canvas1" unit="in"
          size="6.5 in; 1.8 in; scaletofit" scale="0.7"
          leftindent="150" rightindent="150">
    <include target="Library.Geometry" />
    ... primitives ...
  </canvas>
</embed>
```
- `unit` — the drawing's base unit (default `in`). Coordinates are in this unit.
- `size="W; H; <fit>"` — canvas paper size, e.g. `6.5 in; 1.8 in; scaletofit`.
  `scaletofit` fits objects to the canvas.
- `scale` — how large objects appear relative to the paper.
- `leftindent` / `rightindent` — px indents positioning the canvas in the report.
  Don't combine large indents with `horzalign="Center"` on the embed; pick one
  way of positioning (centering is the default).
- Always `<include target="Library.Geometry" />` as the first child.
- **Coordinate system: origin at the bottom-left, +x right, +y up.** Points are
  triples `x, y, z` (z is usually `0`). Multiple points in one attribute are
  separated by `;`.

## Primitives
```xml
<!-- polyline through points (2+ points) -->
<lines pts="0.45, 0.26, 0; 0.38, 0.14, 0; 0.52, 0.14, 0" />

<!-- line(s) with an arrowhead at the end; endarrow="length; width" px -->
<arrowlines pts="2.17, 0.8, 0; 2.17, 0.48, 0" endarrow="8; 4" linecolor="#000080" />

<!-- rectangle: origin corner, dir vector to opposite-x corner, normal, height -->
<rectangle origin="0.45, 0.48, 0" dir="2.26, 0, 0" normal="0, 0, 0.497"
           height="0.22" fillcolor="#F6F6F6" />

<!-- circular arc -->
<arc center="2.19, 1.63, 0" normal="0, 0, 1" radius="0.732"
     startangle="1.5708" endangle="2.1557" linecolor="#3F3F3F" linethickness="0.7" />

<!-- discrete points (markers) -->
<points pts="2.19, 1.63, 0; 6.46, 1.63, 0" pointsize="5" pointcolor="#666666" />

<!-- linear dimension: a measured length with extension lines, arrows, label -->
<lineardim startpoint="1.10, 0.60, 0" endpoint="3.67, 0.60, 0"
           pointondimline="3.55, 0.32, 0"
           refformula="Length" showformula="True"
           linethickness="1" linecolor="#B2B2B2">
  <num>5 in</num>
</lineardim>
```
- `<lines>` / `<arrowlines>`: `pts` is the ordered vertex list. `arrowlines` puts
  an arrowhead at the last vertex; `endarrow="len; width"` sizes it (px).
- `<rectangle>`: defined by a corner `origin`, a `dir` edge vector, a `normal`,
  and a `height`. `fillcolor`, `linecolor`, `linethickness` optional. For an
  axis-aligned box from (x0,y0) of width w and height h:
  `origin="x0, y0, 0" dir="w, 0, 0" normal="0, 0, 1" height="h"`. (Files saved by
  Blockpad sometimes carry a non-unit z in `normal`, as in the example above; a unit
  normal `0, 0, 1` is the clean form to generate.)
- `<arc>`: `center`, `normal` (use `0, 0, 1` for the XY plane), `radius`, and
  `startangle`/`endangle` in **radians** measured CCW from +x.
- `<lineardim>`: `startpoint`→`endpoint` is the measured span; `pointondimline`
  is where the dimension line/label sits (offset from the object). The cached
  measured value is the child `<num>`. Tie it to a value with
  `refformula="Length"` (uses the named value) or `formula="L_BC"`;
  `showformula="True"` shows the formula/label, `showidentifier` shows the name.
- Colors are `#RRGGBB`. Thickness in px.

## Text labels in a drawing — `<planecontainer>` (don't forget this)
Plain `<lines>`/`<points>` cannot show text. **Text and value labels in a canvas
are `<planecontainer>` elements** (a small floating cell placed on the plane).
This is the element to use whenever a sketch needs a label, a force name, a
dimension value, or an annotation — omitting it is why a drawing comes out with no
text.
```xml
<!-- a plain text label "B" at a point -->
<planecontainer origin="1.89, 1.76, 0" dir="0.24, 0, 0" normal="0, 0, 0.059"
                fontweight="bold" textcolor="#942AFF" fontsize="15">
  <textvalue>B</textvalue>
</planecontainer>

<!-- a value label tied to a formula (shows "10 kip", live) -->
<planecontainer origin="2.35, 0.97, 0" dir="0.29, 0, 0" normal="0, 0, 0.085"
                formula="W_1" showformula="True" fontweight="bold"
                textcolor="#000055" fontsize="12">
  <num>10 kip</num>
</planecontainer>
```
- `origin` — bottom-left of the label, in canvas units (same coordinate frame as
  the geometry).
- `dir` — a width vector (`w, 0, 0`); `normal` — `0, 0, h` where the z value
  scales the text box height. These come from how Blockpad lays text on the plane;
  reasonable values: `dir≈"0.3, 0, 0"`, `normal≈"0, 0, 0.1"`, then adjust
  `fontsize`.
- Content: `<textvalue>…</textvalue>` for static text, or `formula="…"
  showformula="True"` with a cached `<num>`/`<textvalue>` for a live value.
- Place a label next to the thing it annotates (offset from the line/point a
  small amount so it doesn't overlap).

## Common attributes
`linecolor`, `linethickness`, `fillcolor`, `pointsize`, `pointcolor`, `fontsize`
(for dimension/label text), `name` (to reference/style the object), plus style
rules targeting `Any Geometry` or a specific type.

## Images
Raster images embed as a resource + an `<image>` reference:
```xml
<image source="Resource2" width="195.85" height="147.51" />
```
The bytes live in a `<resource>` with base64 (`<base64text>`). Embedding new
images is heavy and error-prone — prefer drawing with primitives. If the user
supplies an image to include, it is usually easier to have them paste it into
Blockpad than to hand-encode the resource.

## Data-driven geometry (plots)
Instead of hand-placing points, generate geometry from data with plotting
functions inside the canvas/document (see `functions.md`):
```
PlotPoints([1, 2, 3], [1, 1, 4])
PlotLines([x, x, x+w, x+w, x], [y, y+h, y+h, y, y])     // a rectangle outline
PlotFunction(x => Sin(4*x) + 2, 6, 11)
```
Arguments are typically made unitless by dividing (e.g. `Diams/1 in`). Charts in
Blockpad's own files are a `Library.Docs.ScatterPlot` block wrapping a canvas of
`<points>` and axis `<arrowlines>`; for a quick chart, emitting `<points>` +
axis lines directly is simplest.

## Practical tips
- Lay out coordinates on a tidy grid in the canvas unit; keep z = 0.
- Build a free-body diagram from: a `<rectangle>` (the body), `<arrowlines>`
  (forces/reactions), `<lineardim>` (dimensions), and small `<lines>` triangles
  for supports.
- Keep the canvas `size` a bit larger than the bounding box of your geometry so
  nothing clips; `scaletofit` helps.
- After generating, **open in Blockpad to eyeball it** — drawing coordinates are
  the easiest thing to get visually wrong, and the app is the fastest check.
