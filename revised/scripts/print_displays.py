"""Draw the vector charts and copy supplied print tables from aggregate summaries.

The plotting interface is build(table1_bytes, table2_bytes). Source paths are
illustrative CLI arguments. All output coordinates are in print points.
"""
import argparse
import csv
from decimal import Decimal as D
from html import escape
from io import StringIO
from pathlib import Path
import re

INK = "#142E40"
BLUE = "#005D78"
PALE = "#EAF2F5"
LINE = "#A6BCC6"
WHITE = "#FFFFFF"


class Drawing:
    def __init__(self, h):
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="345pt" height="{h}pt" viewBox="0 0 345 {h}">']
        self.rect(0, 0, 345, h, WHITE)

    def text(self, x, y, s, size=9, bold=False, anchor="start", colour=INK):
        self.items.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial" font-size="{size}" font-weight="{700 if bold else 400}" fill="{colour}">{escape(str(s))}</text>')

    def line(self, x, y, u, v, colour=INK, weight=1):
        self.items.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{colour}" stroke-width="{weight}"/>')

    def rect(self, x, y, w, h, colour):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>')

    def polygon(self, points, colour):
        p = " ".join(f"{x},{y}" for x, y in points)
        self.items.append(f'<polygon points="{p}" fill="{colour}"/>')

    def right(self, x, y, u):
        self.line(x, y, u-3, y)
        self.polygon([(u-4,y-2.6),(u,y),(u-4,y+2.6)], INK)

    def bytes(self):
        return ("\n".join(self.items + ["</svg>"]) + "\n").encode("utf-8")


def routes():
    g = Drawing(192)
    g.rect(0, 1, 87, 94, PALE)
    g.rect(0, 1, 2, 94, BLUE)
    g.text(7, 16, "Four inputs", 10.5, True, colour=BLUE)
    for j, s in enumerate(("Height", "Waist girth", "Upper-arm girth", "Recorded sex")):
        g.text(7, 35 + 15*j, s, 10)
    for top, h, title, lines, model, body in [
        (1, 33, "Direct route", ("All four inputs",), "Numerical MLP", ("Predict body fat (%)",)),
        (40, 55, "Synthetic route", ("Fit meshes", "Render masks", "Add recorded sex"), "Frontal CNN",
         ("M0   Repeat original fits", "M1   Add alternatives", "M2   Add penalty to M1"))]:
        for x,w,head,entries in [(102,96,title,lines),(213,132,model,body)]:
            g.rect(x, top, w, h, PALE)
            g.rect(x, top, 2, h, BLUE)
            g.text(x+7, top+13, head, 10.5, True, colour=BLUE)
            for j,s in enumerate(entries):
                g.text(x+7, top+26+12*j, s, 10)
        g.right(87, top+h/2, 101)
        g.right(198, top+h/2, 212)
    g.line(0, 102, 345, 102, LINE, .8)
    g.text(2, 116, "Development", 10, True, colour=BLUE)
    g.text(80, 116, "Both routes drew on a shared pool of 1,000 adults.", 10)
    g.text(2, 131, "Initial study", 10, True, colour=BLUE)
    g.text(80, 131, "Visual predictions were frozen before DXA linkage.", 10)
    g.text(2, 146, "Retrospective", 10, True, colour=BLUE)
    g.text(80, 146, "Matched and omission analyses reused the same", 10)
    g.text(80, 158, "300 adults after the initial results were known.", 10)
    g.rect(0, 166, 345, 25, INK)
    g.text(172.5, 182, "300 original fits    /    294 families    /    283 complete families", 10.5, True, "middle", WHITE)
    return g.bytes()


def scoring(table):
    g = Drawing(146)
    g.text(2, 12, "Per-fit MAE", 10, True)
    g.text(89, 12, "n", 10, True, "middle")
    g.text(154, 12, "Lower with M2", 10, True, "middle", BLUE)
    g.text(250, 12, "Lower with M1", 10, True, "middle", BLUE)
    g.text(343, 12, "M2 − M1", 10, True, "end")
    g.line(0, 19, 345, 19, LINE, .8)
    g.rect(0, 67, 345, 48, PALE)
    # The range is symmetric in percentage points. A common scale preserves
    # the distances to zero, including the lower limit for member-level MAE.
    def coord(v):
        return D(202) + D(372)*v
    for j in (-25, -10, 0, 10, 25):
        v = D(j)/100
        x = coord(v)
        g.line(x, 20, x, 115, INK if not j else LINE, 1 if not j else .55)
        label = f"{v:+.2f}".replace("-", "−") if j else "0"
        g.text(x, 126, label, 9.5, j==0, "middle")
    rows = list(csv.reader(StringIO(table.decode("utf-8-sig"))))
    if rows[0] != ["Per fit","n","M0","M1","M2","M2 − M1 [95% interval]"]:
        raise ValueError("Wrong table or direction")
    divider, = [i for i, r in enumerate(rows) if r[0] == "Fixed ensemble"]
    names = [("Original fit MAE", "Original fit", "300"),
             ("Original fit MAE", "Original fit", "294"),
             ("Member MAE (A)", "Member (A)", "294"),
             ("MAE of mean (B)", "Mean (B)", "294")]
    for j,(key,label,n) in enumerate(names):
        row, = [r for r in rows[1:divider] if r[:2]==[key,n]]
        display = row[-1]
        if not re.fullmatch(r"[+−]\d+\.\d{3} \[[+−]\d+\.\d{3}, [+−]\d+\.\d{3}\]",display):
            raise ValueError("Expected signed estimates and limits")
        p,lo,hi = [D(v) for v in re.findall(r"[+-]\d+\.\d+", display.replace("−","-"))]
        if not D("-.25") <= lo <= p <= hi <= D(".25"):
            raise ValueError("Out of bounds or invalid interval")
        y = 31 + 24*j
        g.text(2, y+3.5, label, 10, j>1)
        g.text(89, y+3.5, n, 10, False, "middle")
        g.text(343, y+3.5, display.split()[0], 10.5, True, "end")
        x, a, b = map(coord, (p,lo,hi))
        g.line(a, y, b, y, BLUE, 1.6)
        for edge in (a,b):
            g.line(edge, y-4, edge, y+4, BLUE, 1.25)
        g.polygon([(x,y-5),(x+5,y),(x,y+5),(x-5,y)], INK)
    g.text(172.5, 141, "M2 minus M1 (pp)    ·    Three paired seeds    ·    Pointwise 95% intervals", 9.5, False, "middle")
    return g.bytes()


def build(table1_bytes, table2_bytes):
    return {"routes.svg": routes(), "scoring.svg": scoring(table1_bytes),
            "Table_01.csv": table1_bytes, "Table_02.csv": table2_bytes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("table1", "table2", "output"):
        parser.add_argument(item, type=Path)
    a = parser.parse_args()
    files = build(a.table1.read_bytes(), a.table2.read_bytes())
    a.output.mkdir(exist_ok=True, parents=True)
    for name,data in files.items():
        with (a.output / name).open("xb") as stream:
            stream.write(data)
