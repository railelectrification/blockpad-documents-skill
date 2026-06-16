# Solver sections, step-by-step sections, and scripts

## Solver section (systems of equations)
A `<solversection>` solves a system of equations inline. Write the equations as
`<dynexp>` (using both sides of `=`, like a true system), introducing **new
names** for the unknowns. Existing named values are treated as knowns. Results
appear in `<solverresults>`.
```xml
<solversection name="Solver1" capture="False">
  <paragraph>
    <dynexp formula="a*x + b*y = 30"><expbody>a*x + b*y = 30</expbody></dynexp>
  </paragraph>
  <paragraph>
    <dynexp formula="c*x + d*y = 50"><expbody>c*x + d*y = 50</expbody></dynexp>
  </paragraph>
  <solverresults>
    <paragraph><resultitem varname="x" formula="x = 1.923">x = 1.923</resultitem></paragraph>
    <paragraph><resultitem varname="y" formula="y = -0.846">y = -0.846</resultitem></paragraph>
  </solverresults>
</solversection>
```
- The unknowns (`x`, `y` here) must be previously unused names.
- For a **non-linear** system, give a starting guess via
  `initialguesses="f=.01"` on the `<solversection>`:
  ```xml
  <solversection name="Solver1" capture="False" initialguesses="f=.01">
    <paragraph>
      <dynexp formula="1/Sqrt(f)=-2*Log(ε/(3.7*Diam_pipe)+2.51/(Re*Sqrt(f)))">
        <expbody>1/Sqrt(f)=-2*Log(ε/(3.7*Diam_pipe)+2.51/(Re*Sqrt(f)))</expbody>
      </dynexp>
    </paragraph>
    <solverresults>
      <paragraph><resultitem varname="f" formula="f = 0.0250">f = 0.0250</resultitem></paragraph>
    </solverresults>
  </solversection>
  ```
- `<resultitem>` carries `varname` and a `formula`/text of the form
  `name = value`. After solving, results are referenceable like any named value
  (e.g. a later `x*10`).
- Solver sections are often nested inside a `<section>` (which can be hidden
  conditionally). For a single-variable root, `GoalSeek(fn, target)` (see
  `functions.md`) is simpler than a solver section.

If you cannot reliably compute the solution by hand, still emit the equations
correctly and either omit `<solverresults>` or leave a clearly-approximate value
— Blockpad solves on open. Never fabricate a precise-looking wrong root.

## Step-by-step section
A `<section>` evaluated top-to-bottom like a script (not by dependency order):
values must be defined before use, and a redefined name overwrites the earlier
one (programming-language semantics). Use the normal `<section>` element; the
"step-by-step" behavior is a section property set in-app. For generated documents
prefer ordinary equations (dependency-ordered) unless the user specifically wants
imperative reassignment.

## Scripts (Stemscript) — advanced, usually unnecessary
Blockpad has a JavaScript-derived scripting language ("Stemscript") for macros,
modules (custom functions), in-line programs, and Python integration. Generated
documents rarely need scripts — plain equations, tables, and custom functions
cover almost everything and render without the developer features enabled. Reach
for scripts only when the user explicitly asks, or for genuinely procedural logic.

Syntax essentials (for reference):
- Statements end with `;`. Declare new variables with `var`. Comments `//`.
- Include libraries: `include(Library.Math);`
- In-line program inside a formula: `Program{ ... }` (supports `if/else`, `for`,
  `return`).
- **Module** (defines callable functions):
  ```
  Module.Hypotenuse = (A, B) => {
      return Sqrt(A^2 + B^2);
  };
  ```
  Called from formulas as `ScriptFrameName.Hypotenuse(3 ft, 4 ft)`.
- **Macro** (reads/writes document cells, run on demand):
  ```
  var w = Properties.Volume * 62.4 lb/ft^3 to lb;
  Results.C6 = w;
  ```
- Bisection / custom numeric solving lives naturally in a module; but
  `GoalSeek()` or a solver section is preferred when readable math matters.

The XML for script frames was not needed for any document in scope; if a script
is truly required, author it in Blockpad and copy the resulting XML rather than
hand-writing it.
