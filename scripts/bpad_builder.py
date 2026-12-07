#!/usr/bin/env python3
"""Tiny builder for Blockpad .bpad documents.

Handles the things that most often break generated files, so a build script
never has to think about them:
  * XML escaping (ElementTree does it for every attribute and text node)
  * non-breaking spaces at inline boundaries (fields, spans, links)
  * heading levels + numbering labels (1., 1.1., 1.1.1.)
  * UTF-8 + BOM + XML declaration on write
  * the default style rules / includes / page header from the template

Example:
    import sys; sys.path.insert(0, "<skill>/scripts")
    from bpad_builder import Doc, Eq, Field, Bold, Text, Num, Calc

    doc = Doc("Beam B-1 Flexure Check", name="BeamB1", project="Project 1234")
    r = doc.report
    r.heading("Design inputs")
    r.equations(Eq("L = 24 ft"), Eq("w_D = 1.0 kip/ft"), Eq("w_L = 1.5 kip/ft"))
    r.heading("Factored load")
    r.equations(Eq("w_u = 1.2*w_D + 1.6*w_L", result="3.6 kip/ft"))
    r.para("The factored load is ", Field("w_u", decimals=2), ".")
    r.check("M_u", "<=", "φM_n")          # DCR + OK/NG lines
    doc.write("beam.bpad")

Then run validate_bpad.py on the output and open it in Blockpad.
"""
import xml.etree.ElementTree as ET

NBSP = " "

DEFAULT_STYLERULES = [
    dict(type="link", textcolor="#034AC8"),
    dict(type="OutlineParagraph", spacingafter="1", spacingbefore="1"),
    dict(type="Heading5", fontsize="10", textdecoration="underline", spacingbefore="4"),
    dict(type="Heading3", fontsize="11", fontweight="regular"),
    dict(type="Heading2", fontsize="12"),
    dict(type="Heading1", fontsize="15",
         border='Border("Bottom", "Solid", 1, "#000000"); ', pagebreakbefore="50%"),
    dict(type="heading", spacingbefore="8", pagebreakbefore="15%"),
    dict(type="NonOutlineParagraph", spacingafter="4", spacingbefore="4",
         tabstops="Left 96, Left 192, Left 288"),
]
DEFAULT_LIBRARIES = ["DateTime", "Math", "Logic", "Lookup", "Statistics", "Text"]
PAPER = {"letter": ("816, 1056", 624), "a4": ("794, 1123", 602)}  # size, text width px


def fixed(decimals, unit=None):
    """valueformat string with fixed decimals and optional forced display unit."""
    pu = f"1 {unit}" if unit else ""
    return f"NumberWithFixedCountOfDecimalPlaces({decimals}, {{PriorityUnits: [{pu}]}})"


# ---------------------------------------------------------------- inline items
class Field:
    """Live inline value: <valuefield type="inline" formula=... showresult>."""
    def __init__(self, formula, cached=None, decimals=None, unit=None):
        self.formula, self.cached, self.decimals, self.unit = formula, cached, decimals, unit

    def element(self):
        a = dict(type="inline", formula=self.formula, showresult="True")
        if self.decimals is not None:
            a["valueformat"] = fixed(self.decimals, self.unit)
        el = ET.Element("valuefield", a)
        if self.cached is not None:
            ET.SubElement(el, "num").text = str(self.cached)
        return el


class Bold:
    def __init__(self, text, **style):
        self.text, self.style = text, {"fontweight": "bold", **style}

    def element(self):
        el = ET.Element("span", self.style)
        el.text = self.text
        return el


class Italic(Bold):
    def __init__(self, text):
        super().__init__(text, fontstyle="italic")
        self.style.pop("fontweight")


class Link:
    def __init__(self, text, address):
        self.text, self.address = text, address

    def element(self):
        el = ET.Element("link", address=self.address)
        el.text = self.text
        return el


class Tab:
    def element(self):
        return ET.Element("break", type="tab")


class Eq:
    """A live equation. `result` is the cached display value WITHOUT '= '."""
    def __init__(self, formula, result=None, math=True, valueformat=None):
        self.formula, self.result, self.math, self.valueformat = formula, result, math, valueformat

    def element(self):
        a = {}
        if self.math:
            a["mathlayout"] = "on"
        a["formula"] = self.formula
        if self.valueformat:
            a["valueformat"] = self.valueformat
        el = ET.Element("dynexp", a)
        ET.SubElement(el, "expbody").text = self.formula
        if self.result is not None:
            ET.SubElement(el, "expresult").text = f"{NBSP}= {self.result}"
        return el


def _fill(parent, items):
    """Append text and inline items as mixed content, converting the ordinary
    spaces that touch an inline element into non-breaking spaces."""
    last = None
    seq = list(items)
    for k, it in enumerate(seq):
        if isinstance(it, str):
            s = it
            prev_inline = k > 0 and not isinstance(seq[k - 1], str)
            next_inline = k + 1 < len(seq) and not isinstance(seq[k + 1], str)
            if prev_inline and s[:1] == " ":
                s = NBSP + s[1:]
            if next_inline and s[-1:] == " ":
                s = s[:-1] + NBSP
            if last is None:
                parent.text = (parent.text or "") + s
            else:
                last.tail = (last.tail or "") + s
        else:
            el = it.element()
            parent.append(el)
            last = el
    return parent


# --------------------------------------------------------------- table cells
class Text:
    def __init__(self, v): self.v = v
    def element(self):
        c = ET.Element("c"); ET.SubElement(c, "textvalue").text = self.v; return c


class Num:
    def __init__(self, v, name=None): self.v, self.name = v, name
    def element(self):
        c = ET.Element("c", {"name": self.name} if self.name else {})
        ET.SubElement(c, "num").text = str(self.v); return c


class Calc:
    def __init__(self, formula, cached=None, name=None):
        self.formula, self.cached, self.name = formula, cached, name
    def element(self):
        a = {"name": self.name} if self.name else {}
        a["formula"] = self.formula
        c = ET.Element("c", a)
        if self.cached is not None:
            ET.SubElement(c, "num").text = str(self.cached)
        return c


def _cell(v):
    if v is None:
        return ET.Element("cell")
    if isinstance(v, str):
        return Text(v).element()
    if isinstance(v, (int, float)):
        return Num(v).element()
    return v.element()


def _col(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# -------------------------------------------------------------------- report
class Report:
    def __init__(self, el, text_width):
        self.el, self.text_width = el, text_width
        self.counters = [0] * 6
        self._ids = set()

    def _uid(self, base):
        base = "".join(ch if ch.isalnum() else "-" for ch in base.lower()).strip("-")[:30] or "h"
        uid, n = f"heading-{base}", 2
        while uid in self._ids:
            uid, n = f"heading-{base}-{n}", n + 1
        self._ids.add(uid)
        return uid

    def title(self, text):
        ET.SubElement(self.el, "title").text = text

    def heading(self, text, level=1, numbered=True):
        """level=1 -> Heading 1 (no level attr, '1.'); level=2 -> '1.1.' ..."""
        if not 1 <= level <= 5:
            raise ValueError("heading level must be 1..5")
        a = {"id": self._uid(text)}
        if level > 1:
            a["level"] = str(level - 1)
        h = ET.SubElement(self.el, "heading", a)
        if numbered and level <= 3:
            self.counters[level - 1] += 1
            for k in range(level, len(self.counters)):
                self.counters[k] = 0
            label = ".".join(str(n) for n in self.counters[:level]) + "."
            ET.SubElement(h, "paragraphlabel", numbergroup="heading").text = label
            h[-1].tail = text
        else:
            h.text = text
        return a["id"]

    def para(self, *items, **attrs):
        return _fill(ET.SubElement(self.el, "paragraph", attrs), items)

    def bullet(self, *items, level=1):
        p = ET.SubElement(self.el, "paragraph", level=str(level))
        ET.SubElement(p, "paragraphlabel").text = "•"
        p[-1].tail = ""
        return _fill(p, items)

    def equations(self, *eqs, cols=None):
        """One row of equations separated by tab stops (default: up to 3 per row)."""
        cols = cols or [132, 288, 444][: max(len(eqs) - 1, 1)]
        p = ET.SubElement(self.el, "paragraph",
                          tabstops=", ".join(f"Left {c}" for c in cols) if len(eqs) > 1 else None)
        if p.get("tabstops") is None:
            del p.attrib["tabstops"]
        items = []
        for k, e in enumerate(eqs):
            if k:
                items.append(Tab())
            items.append(e)
        return _fill(p, items)

    def check(self, demand, op, capacity, name=None, dcr=True,
              ok="OK", ng="NG", dcr_result=None):
        """Demand/capacity check: optional ratio line + OK/NG text result."""
        tag = name or f"{demand}"
        eqs = []
        if dcr:
            eqs.append(Eq(f"DCR_{tag} = {demand}/{capacity}", result=dcr_result,
                          valueformat=fixed(2)))
        eqs.append(Eq(f'Check_{tag} = If({demand} {op} {capacity}, "{ok}", "{ng}")', math=False))
        return self.equations(*eqs)

    def spacer(self):
        ET.SubElement(self.el, "paragraph")

    def table(self, name, rows, title=None, colwidths=None, decimals=None,
              header=True, center=True):
        """rows: list of lists of str | number | Text | Num | Calc | None.
        decimals: {"C": 2, "D": 1} -> valueformat on those columns (data rows)."""
        self.spacer()
        emb = ET.SubElement(self.el, "embed", horzalign="Center") if center \
            else ET.SubElement(self.el, "embed")
        a = dict(title=title or name, name=name)
        if colwidths:
            a["colwidths"] = ", ".join(f"{i + 1}: {w}" for i, w in enumerate(colwidths))
        t = ET.SubElement(emb, "table", a)
        ncol, nrow = max(len(r) for r in rows), len(rows)
        last = _col(ncol - 1)
        line = lambda side: f'Border("{side}", "Solid", 1, "#000000"); '
        ET.SubElement(t, "stylerule", range=f"A1:{last}{nrow}", horzalign="Center")
        if header:
            ET.SubElement(t, "stylerule", range=f"A1:{last}1", fontweight="bold",
                          border=line("Top") + line("Bottom"))
        ET.SubElement(t, "stylerule", range=f"A{nrow}:{last}{nrow}", border=line("Bottom"))
        for colname, d in (decimals or {}).items():
            ET.SubElement(t, "stylerule", range=f"{colname}{2 if header else 1}:{colname}{nrow}",
                          valueformat=fixed(d))
        for r in rows:
            row = ET.SubElement(t, "row")
            for v in r:
                row.append(_cell(v))
        self.spacer()
        return t

    def raw(self, element):
        """Escape hatch: append any ET.Element (canvas embed, section, ...)."""
        self.el.append(element)
        return element


# ------------------------------------------------------------------ document
class Doc:
    def __init__(self, title, name, project="", paper="letter", header=True):
        if " " in name:
            raise ValueError("report name is an identifier: no spaces")
        self.root = ET.Element("document", version="1.8", language="en-us")
        for sr in DEFAULT_STYLERULES:
            ET.SubElement(self.root, "stylerule", {"applytoall": "True", **sr})
        for lib in DEFAULT_LIBRARIES:
            ET.SubElement(self.root, "include", target=f"Library.{lib}")
        size, width = PAPER[paper]
        rep = ET.SubElement(self.root, "report", title=title, name=name,
                            unit="in" if paper == "letter" else "cm", pagesize=size,
                            margin="96, 96, 96, 96", collapsemargins="False")
        if header:
            self._header(rep, project or title, title, width)
        self.report = Report(rep, width)
        self.report.title(title)

    @staticmethod
    def _header(rep, left, center, width):
        pt = ET.SubElement(rep, "pagetemplate", target="all", margin="96, 76.8, 96, 76.8")
        p = ET.SubElement(ET.SubElement(pt, "header"), "paragraph", lineheight="1",
                          spacingbefore="6 pt", spacingafter="0",
                          tabstops=f"Center {width // 2} auto, Right {width} auto")
        _fill(p, [left, Tab(), center, Tab(), "Page ",
                  _Raw("valuefield", type="inline", formula="&[Page]"), " of ",
                  _Raw("valuefield", type="inline", formula="&[PageCount]")])
        ET.SubElement(ET.SubElement(pt, "footer"), "paragraph", lineheight="1",
                      spacingbefore="6 pt", spacingafter="0")

    def tostring(self):
        _indent(self.root)
        return ET.tostring(self.root, encoding="unicode")

    def write(self, path):
        xml = '<?xml version="1.0" encoding="utf-8"?>\n' + self.tostring()
        with open(path, "wb") as f:
            f.write(b"\xef\xbb\xbf" + xml.encode("utf-8"))
        return path


class _Raw:
    def __init__(self, tag, **attrs):
        self.tag, self.attrs = tag, attrs

    def element(self):
        return ET.Element(self.tag, self.attrs)


# Elements whose content is text flow: never add indentation inside them.
# (ET.indent would, and it also treats a lone NBSP tail as blank and replaces it.)
_MIXED = {"paragraph", "heading", "title", "span", "link", "expbody", "expresult",
          "textvalue", "num", "resultitem", "paragraphlabel", "c", "cell", "dynexp",
          "valuefield", "planecontainer", "lineardim"}


def _indent(el, level=0):
    pad = "\n" + "  " * (level + 1)
    kids = list(el)
    if not kids or el.tag in _MIXED:
        return
    if el.text is None or el.text == "" or (not el.text.strip() and NBSP not in el.text):
        el.text = pad
    for k in kids:
        _indent(k, level + 1)
        if k.tail is None or k.tail == "" or (not k.tail.strip() and NBSP not in k.tail):
            k.tail = pad
    kids[-1].tail = "\n" + "  " * level if (kids[-1].tail is None or NBSP not in kids[-1].tail) else kids[-1].tail
