# Blockpad built-in function catalog

Signatures and verbatim examples, by category. Units are first-class — most
numeric functions accept and return unit-bearing values. Functions live in
libraries (`Math`, `Logic`, `Lookup`, `Text`, `Statistics`, `DateTime`,
`Geometry`); include the library (see `document-structure.md`) to call them
unqualified, or write `Library.Statistics.Median(...)`.

If a needed operation is not listed here, prefer composing it from these
primitives or a custom function/lambda rather than guessing a function name.

## Math — general
`Sqrt(value)` · `NthRoot(value, n)` · `Log(number, base)` · `Log10(number)` ·
`Ln(number)` · `Abs(number)` · `Exp(power)` · `GCD(numbers)` · `LCM(numbers)` ·
`Modulus(number, divisor)`
Constants (no parens): `pi`/`π`, `e`, `i`/`j`.

## Trigonometry
Angle inputs accept rad or deg; inverse functions return **radians** (convert
with `to deg`).
`Sin Cos Tan` · `Asin Acos Atan` · `Atan2(x, y)` · `Csc Sec Cot` ·
`Sinh Cosh Tanh` · `Asinh Acosh Atanh`

## Units
`Compatible(v1, v2)` → bool · `Magnitude(value)` → unitless · `Unit(value)` ·
`UnitConvert(value, targetUnit)`. In-formula conversion: `value to unit`.

## Rounding
`Round(v, digits)` · `RoundDown(v, digits)` · `RoundUp(v, digits)` ·
`RoundSigFigs(v, sig)` · `Int(v)` · `Truncate(v)` · `Even(v)` · `Odd(v)` ·
`Floor(v, multiple)` · `Ceiling(v, multiple)`

## Calculus / numeric solving
- `Derivative(function)` → `Derivative(x=>x^2+x) = 2*x + 1`
- `Integral(function, start, end)` → `Integral(x=>2*x+3, 1, 4) = 24`
- `Summation(function, start, end)` (sigma)
- `GoalSeek(function, desiredResult)` → `GoalSeek(x=>x^2+x, 6) = 2` — the built-in
  single-variable solver (use for guess-driven root finding; for systems use a
  solver section, see `solver-scripts.md`).

## Interpolation
`Interpolate(x, x1, x2, y1, y2)` → `Interpolate(2.5, 1, 5, 10, 50) = 25` ·
`VlookupInterpolate(lookup, array, col)` · `HlookupInterpolate(lookup, array, row)` ·
`Interpolate2D(rowLookup, colLookup, array)`

## Logic
`Not(b)` · `And(b1, b2, ...)` · `Or(...)` · `Xor(...)` ·
`If(cond, t, f)` → `If(0<1, "A", "B") = "A"` ·
`Ifs(c1, r1, c2, r2, ...)`

## Lookup
`Index(array, row, col)` · `Match(v, array)` · `MatchExact` · `MatchLessThan` ·
`MatchGreaterThan` · `Xlookup(v, lookupArr, valueArr)` ·
`Vlookup(v, table, colIndex, [exact])` · `VlookupApprox` · `VlookupExact` ·
`Hlookup(v, table, rowIndex, [exact])` · `HlookupApprox` · `HlookupExact`
Example: `Vlookup("B", Table1.A2:B4, 2) = 8 in`.

## Arrays — aggregate
`Max Min Sum Product Average` · `SumIf(array, criteria)` · `SumSq` ·
`AverageIf(array, criteria)` · `CountAll` · `CountIf(array, criteria)` ·
`Rows Columns` · `Any(array, [criteria])` · `All(array, [criteria])`
Criteria form is a bare comparison: `>2`, `==4`, `<= 15 kg`, `=="Toyota"`.

## Arrays — create / reshape / slice
`LinearSeries(start, end, [step])` · `Sequence(rows, [cols], [start], [step])` ·
`MakeArray(rows, cols, [fn])` · `Zeros(rows, cols)` · `Identity(size)` ·
`Take(array, rows, [cols])` · `Drop(array, rows, [cols])` ·
`Range(array, startRow, endRow, [startCol], [endCol])` (0-indexed) ·
`WholeRow(array, i)` · `WholeColumn(array, i)` (1-indexed) ·
`ConcatItems` · `ConcatRows` · `ConcatColumns` · `Transpose`

## Arrays — sort / filter / map
`Where(array, criteria)` · `First(array, [criteria])` · `Last(array, [criteria])` ·
`Sort(array, [col], [order])` · `Filter(array, colIndex, criteria)` ·
`UniqueItems(array)` · `Each(array, fn)` · `EachRow(array, fn)` ·
`EachColumn(array, fn)` · `Reduce(array, initial, (acc, item) => ...)`
Examples: `Each([2 m; 5 m], L => L^2) = [4 m^2; 25 m^2]` ·
`Reduce([5,2,9,7], 0, (acc,item) => acc + item^2) = 159`

## Matrix & vector
`CrossProduct(v1, v2)` · `DotProduct(v1, v2)` · `Determinant(matrix)` ·
`Inverse(matrix)` (or `M^-1`). Array literals: `[1, 2, 3]` (row),
`[1; 2; 3]` (column), `[1, 2; 3, 4]` (2×2; `,` = next col, `;` = next row).
Element access `M(row, col)`, whole column `M(*, c)`, whole row `M(r, *)`.

## Statistics & probability
`Rand()` · `RandBetween(min, max)` · `Median` · `Mode` · `ModeMulti` ·
`GeoMean` · `HarMean` · `PercentileInc(k, array)` · `PercentileExc` ·
`QuartileInc(q, array)` · `QuartileExc` · `Histogram(values, bins)` ·
`DevSq` · `Kurt` · `Skew` · `SkewP` · `StDevS` · `StDevP` · `VarianceS` ·
`VarianceP` · `Fact(n)` · `Gamma(v)` · `Multinomial(values)` ·
`Combin(n, k)` · `CombinA(n, k)`

## Text
`Concat(t1, t2, ...)` · `Left(count, text)` · `Right(count, text)` (argument order
as listed in Blockpad's docs — note it is the reverse of Excel; check in-app before
relying on it) ·
`Mid(text, start, count)` · `Len(text)` · `Text(value)` · `Value(text)` ·
`Trim` · `Upper` · `Lower` · `Replace(text, old, new)` ·
`Find(sub, text)` (case-sensitive) · `Search(sub, text)` (case-insensitive) ·
`TextJoin(delim, array)` · `TextJoin2(colDelim, rowDelim, array)` ·
`TextSplit(delim, text)` · `TextSplit2(colDelim, rowDelim, text)` ·
`Unicode(text)` · `Char(code)`

## Date / time
`Date(y, m, d)` · `DateValue(text)` · `Time(h, m, s)` · `Today()` · `Now()` ·
`Weekday(date)` (1=Sun … 7=Sat). Date literal: `2022.02.13`; with time
`2022.02.13.13.33.26`.

## Complex numbers
`Complex(real, imag)` → `3 + 4i` · `Argument(z)` · `Abs(z)` ·
`Polar(magnitude, angle)` · `Real(z)` · `Imaginary(z)`

## Geometry / plotting (drawings)
`PlotPoints(xArray, yArray)` · `PlotLines(xArray, yArray)` ·
`PlotFunction(x => expr, xStart, xEnd)` — generate drawing geometry from data.
Make arguments unitless by dividing (`Diams/1 in`). See `drawings.md`.

## Number systems / special
`Dec2Hex(n)` · `Hex2Dec(text)` · `Roman(n)` ·
`BesselJ/Y/I/K(x, n)`

## Type / info tests
`IsBlank` · `IsError` · `IsNumber` · `IsNonText` · `IsLogical` · `IsDateTime` ·
`IsEven` · `IsOdd` · `Sign(v)` · `SignificantFigures(v)` ·
`SignificantFigureDigits(v, sig)`

## Document / library helpers
`Library.Text.Headings(ReportName)` → headings array (for a TOC) ·
`Keys(object)` · `KeysAndValues(object)`. Object literal:
`{diam: 5 in, material: "steel"}`. Lookup-table region call:
`Region1("Steel", "Modulus")`.
