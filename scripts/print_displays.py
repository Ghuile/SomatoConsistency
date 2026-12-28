"""Build print-ready vector charts and two tables from saved summaries only.

The plotting interface is build(table1_bytes, levels_bytes). Source paths are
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
    g = Drawing(155)
    g.rect(0, 1, 85, 85, PALE)
    g.rect(0, 1, 2, 85, BLUE)
    g.text(7, 15, "Four inputs", 10, True, colour=BLUE)
    for j,s in enumerate(("Height", "Waist girth", "Upper-arm girth", "Recorded sex")):
        g.text(7, 33 + 13*j, s)
    for top, h, title, lines, model, body in [
        (1, 30, "Direct route", ("Use all four inputs",), "Numerical MLP", ("Predict body fat percentage",)),
        (37, 49, "Synthetic route", ("Fit meshes", "Render masks", "Add recorded sex"), "Frontal CNN", ("M0   Repeat the original", "M1   Include reconstructions", "M2   Add a variance penalty"))]:
        for x,w,head,entries in [(99,95,title,lines),(208,137,model,body)]:
            g.rect(x, top, w, h, PALE)
            g.rect(x, top, 2, h, BLUE)
            g.text(x+7, top+11, head, 9.5, True, colour=BLUE)
            for j,s in enumerate(entries):
                g.text(x+7, top+23+11*j, s)
        g.right(85, top+h/2, 98)
        g.right(194, top+h/2, 207)
    g.line(0, 93, 345, 93, LINE, 0.7)
    g.text(2, 106, "Training", 9.5, True, colour=BLUE)
    g.text(59, 106, "Both routes used DXA labels from 1,000 participants.")
    g.text(2, 121, "Evaluation", 9.5, True, colour=BLUE)
    g.text(59, 121, "Visual predictions were frozen before linkage to test DXA values.")
    g.rect(0, 131, 345, 23, INK)
    g.text(172.5, 146, "300 first fits     /     294 families     /     283 with all four operations", 9.5, True, "middle", WHITE)
    return g.bytes()


def rows(data):
    return list(csv.DictReader(StringIO(data.decode("utf-8-sig"))))


def scoring(table):
    g = Drawing(125)
    g.text(2, 11, "Change in MAE (pp)", 9.5, True)
    g.text(153, 11, "Lower with M2", 9, True, "middle", BLUE)
    g.text(254, 11, "Lower with M1", 9, True, "middle", BLUE)
    g.text(343, 11, "M2 − M1", 9.5, True, "end")
    g.line(0, 17, 345, 17, LINE, .7)
    g.rect(0, 58, 345, 41, PALE)
    # The main table displays the full intervals. Here, prioritise reading
    # the direction and distance to zero in the same physical units.
    def coord(v):
        return D(208) + D(385)*v
    for j in range(-2, 3):
        v = D(j)/10
        x = coord(v)
        g.line(x, 18, x, 100, INK if not j else LINE, 1 if not j else .45)
        label = f"{v:+.1f}".replace("-", "−") if j else "0"
        g.text(x, 110, label, 9, j==0, "middle")
    names = [("Original MAE, all", "First fit, all", "300"),
             ("Original MAE, families", "First fit, same", "294"),
             ("Mean of member errors", "Score each member", "294"),
             ("Error of family mean", "Average first", "294")]
    for j,(key,label,n) in enumerate(names):
        row, = [r for r in rows(table) if r["Endpoint"]==key and r["People"]==n]
        display = row["M2 − M1 [95% interval]"]
        p,lo,hi = [D(v) for v in re.findall(r"[+-]\d+\.\d+", display.replace("−","-"))]
        if not D("-.25") <= lo <= p <= hi <= D(".25"):
            raise ValueError("Out of bounds or invalid interval")
        y = 28 + 20*j
        g.text(2, y+3, f"{label}, {n}" if j>1 else f"{label} {n}", 9, j>1)
        g.text(343, y+3, display.split()[0], 9.5, True, "end")
        x, a, b = map(coord, (p,lo,hi))
        g.line(a, y, b, y, BLUE, 1.4)
        for edge in (a,b):
            g.line(edge, y-3.3, edge, y+3.3, BLUE, 1.05)
        g.polygon([(x,y-4),(x+4,y),(x,y+4),(x-4,y)], INK)
    g.text(172.5, 121.5, "Equal weight per person   ·   Three paired seeds   ·   Pointwise 95% intervals", 9, False, "middle")
    return g.bytes()


def omission(data):
    out = StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["Comparison","M1","M2","M2 − M1 [95% interval]"])
    for key, label in [("excluded_shift","Operation withheld"),
                        ("seen_shift","Operation represented"),
                        ("excluded_minus_seen","Extra shift with omission")]:
        r, = [r for r in rows(data) if r["endpoint"]==key and r["participants"]=="283"]
        value,low,high = [f"{D(r[f]):+.3f}".replace("-","−") for f in ("delta","lo","hi")]
        w.writerow([label, r["M1"], r["M2"], f"{value} [{low}, {high}]"])
    return out.getvalue().encode("utf-8")


def build(table1_bytes, levels_bytes):
    return {"routes.svg": routes(), "scoring.svg": scoring(table1_bytes),
            "Table_01.csv": table1_bytes, "Table_02.csv": omission(levels_bytes)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("table1", "levels", "output"):
        parser.add_argument(item, type=Path)
    a = parser.parse_args()
    files = build(a.table1.read_bytes(), a.levels.read_bytes())
    a.output.mkdir(exist_ok=True, parents=True)
    for name,data in files.items():
        with (a.output / name).open("xb") as stream:
            stream.write(data)
