"""Pequeno kit para desenhar pranchas técnicas em SVG.

Unidades do SVG em milímetros. O desenho é feito em metros e convertido
por uma escala (mm por metro), de modo que 1 m = 20 mm equivale a 1:50.
"""
from __future__ import annotations

from html import escape
from math import sqrt

SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'IBM Plex Mono', 'Courier New', monospace"

INK = "#211f1c"
PAPER = "#f6f1e7"
WALL = "#28241f"
ROOM = "#fbf8f1"
WET = "#eef0ea"
VERANDA = "#efe6d6"
CARPORT = "#e8dfd0"
DIM = "#6d6357"
LINE = "#8f8476"
ACCENT = "#b4552d"
GLASS = "#6d8992"
WOOD = "#a9744f"
GREEN = "#5b6650"


class SVG:
    def __init__(self, width: float, height: float, bg: str = PAPER):
        self.width = width
        self.height = height
        self.bg = bg
        self.parts: list[str] = []
        self.defs: list[str] = []
        self._pattern_id = 0
        self.add(f'<rect x="0" y="0" width="{width}" height="{height}" fill="{bg}"/>')

    # ------------------------------------------------------------------ base
    def add(self, s: str) -> None:
        self.parts.append(s)

    def line(self, x1, y1, x2, y2, stroke=INK, sw=0.3, dash=None, cap="butt", opacity=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(
            f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}"{d}{o}/>'
        )

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=0.3, dash=None,
             opacity=None, rx=0):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(
            f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>'
        )

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=0.3, opacity=None,
               dash=None):
        o = f' opacity="{opacity}"' if opacity is not None else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}{o}/>'
        )

    def poly(self, pts, fill="none", stroke="none", sw=0.3, dash=None,
             closed=True, opacity=None):
        p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        tag = "polygon" if closed else "polyline"
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(
            f'<{tag} points="{p}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}{o}/>'
        )

    def path(self, d, fill="none", stroke="none", sw=0.3, dash=None,
             opacity=None, cap="butt", join="miter"):
        s = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="{cap}" stroke-linejoin="{join}"{s}{o}/>'
        )

    def text(self, x, y, s, size=3, fill=INK, anchor="start", weight=400,
             family=SANS, ls=0, opacity=None, transform=None, baseline="middle",
             halo=False, halo_color=None, halo_width=1.0):
        s = escape(str(s))
        o = f' opacity="{opacity}"' if opacity is not None else ""
        t = f' transform="{transform}"' if transform else ""
        h = ""
        if halo:
            hc = halo_color or PAPER
            h = (f' stroke="{hc}" stroke-width="{halo_width}" '
                 f'paint-order="stroke" stroke-linejoin="round"')
        self.add(
            f'<text x="{x:.3f}" y="{y:.3f}" font-family="{family}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" '
            f'letter-spacing="{ls}" dominant-baseline="{baseline}"{h}{o}{t}>{s}</text>'
        )

    def text_lines(self, x, y, lines, size=3, leading=4.2, **kw):
        for i, s in enumerate(lines):
            self.text(x, y + i * leading, s, size=size, **kw)

    # --------------------------------------------------------------- patterns
    def pattern(self, kind="hatch", color="#d8cdbd", spacing=3.2):
        self._pattern_id += 1
        pid = f"p{self._pattern_id}"
        if kind == "hatch":
            body = (f'<line x1="0" y1="0" x2="0" y2="{spacing}" stroke="{color}" '
                    f'stroke-width="0.25"/>')
            pat = (f'<pattern id="{pid}" width="{spacing}" height="{spacing}" '
                   f'patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                   f'{body}</pattern>')
        elif kind == "grid":
            body = (f'<path d="M {spacing} 0 L 0 0 0 {spacing}" fill="none" '
                    f'stroke="{color}" stroke-width="0.25"/>')
            pat = (f'<pattern id="{pid}" width="{spacing}" height="{spacing}" '
                   f'patternUnits="userSpaceOnUse">{body}</pattern>')
        else:  # dots
            body = f'<circle cx="{spacing/2}" cy="{spacing/2}" r="0.35" fill="{color}"/>'
            pat = (f'<pattern id="{pid}" width="{spacing}" height="{spacing}" '
                   f'patternUnits="userSpaceOnUse">{body}</pattern>')
        self.defs.append(pat)
        return f"url(#{pid})"

    # ----------------------------------------------------------------- output
    def save(self, path):
        defs = ""
        if self.defs:
            defs = "<defs>" + "".join(self.defs) + "</defs>"
        body = "\n".join(self.parts)
        svg = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}mm" '
            f'height="{self.height}mm" viewBox="0 0 {self.width} {self.height}" '
            f'preserveAspectRatio="xMidYMid meet">\n'
            f'<style>text{{white-space:pre}} .dim{{font-family:{MONO}}}</style>\n'
            f'{defs}\n{body}\n</svg>\n'
        )
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)


class Plan:
    """Converte metros do projeto em milímetros da prancha."""

    def __init__(self, svg: SVG, scale=20, ox=20, oy=20, xmin=-1.4, ymax=12.9):
        self.svg = svg
        self.scale = scale
        self.ox = ox
        self.oy = oy
        self.xmin = xmin
        self.ymax = ymax

    def X(self, x):
        return self.ox + (x - self.xmin) * self.scale

    def Y(self, y):
        return self.oy + (self.ymax - y) * self.scale

    def sx(self, v):
        return v * self.scale

    def rect_m(self, x, y, w, h, **kw):
        self.svg.rect(self.X(x), self.Y(y + h), self.sx(w), self.sx(h), **kw)

    def line_m(self, x1, y1, x2, y2, **kw):
        self.svg.line(self.X(x1), self.Y(y1), self.X(x2), self.Y(y2), **kw)

    def poly_m(self, pts, **kw):
        self.svg.poly([(self.X(x), self.Y(y)) for x, y in pts], **kw)

    def text_m(self, x, y, s, size=3, **kw):
        self.svg.text(self.X(x), self.Y(y), s, size=size, **kw)

    def circle_m(self, x, y, r, **kw):
        self.svg.circle(self.X(x), self.Y(y), self.sx(r), **kw)


# --------------------------------------------------------------------- helpers
def arrow(svg: SVG, x1, y1, x2, y2, color=INK, sw=0.25, head=2.2):
    """Seta simples em coordenadas de prancha (mm)."""
    svg.line(x1, y1, x2, y2, stroke=color, sw=sw)
    dx, dy = x2 - x1, y2 - y1
    L = sqrt(dx * dx + dy * dy) or 1
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x2 - ux * head, y2 - uy * head
    svg.poly([(x2, y2), (bx + px * head * 0.35, by + py * head * 0.35),
              (bx - px * head * 0.35, by - py * head * 0.35)],
             fill=color, stroke=color, sw=0.1)


def dim_h(plan: Plan, x1, x2, y, label, tick=1.6, color=DIM, size=2.1, above=1.1):
    """Cota horizontal em metros (y em metros)."""
    xa, xb, yy = plan.X(x1), plan.X(x2), plan.Y(y)
    plan.svg.line(xa, yy, xb, yy, stroke=color, sw=0.22)
    for xx in (xa, xb):
        plan.svg.line(xx - tick * 0.6, yy + tick * 0.6, xx + tick * 0.6, yy - tick * 0.6,
                      stroke=color, sw=0.35)
    plan.svg.text((xa + xb) / 2, yy - above, label, size=size, fill=color,
                  anchor="middle", family=MONO)


def dim_v(plan: Plan, y1, y2, x, label, tick=1.6, color=DIM, size=2.1, left=1.2):
    """Cota vertical em metros (x em metros)."""
    ya, yb, xx = plan.Y(y1), plan.Y(y2), plan.X(x)
    plan.svg.line(xx, ya, xx, yb, stroke=color, sw=0.22)
    for yy in (ya, yb):
        plan.svg.line(xx - tick * 0.6, yy - tick * 0.6, xx + tick * 0.6, yy + tick * 0.6,
                      stroke=color, sw=0.35)
    plan.svg.text(xx - left, (ya + yb) / 2, label, size=size, fill=color,
                  anchor="middle", family=MONO,
                  transform=f"rotate(-90 {xx - left:.3f} {(ya + yb) / 2:.3f})")


def north_arrow(svg: SVG, x, y, size=12, color=INK):
    svg.circle(x, y, size * 0.62, fill="none", stroke=color, sw=0.25)
    svg.poly([(x, y - size * 0.55), (x - size * 0.20, y + size * 0.30),
              (x, y + size * 0.12), (x + size * 0.20, y + size * 0.30)],
             fill=color, stroke=color, sw=0.1)
    svg.text(x, y - size * 0.78, "N", size=2.6, anchor="middle", weight=700)


def scale_bar(svg: SVG, x, y, scale=20, meters=(0, 1, 2, 5), color=INK):
    """Barra de escala gráfica; scale = mm por metro."""
    h = 1.6
    svg.line(x, y, x + meters[-1] * scale, y, stroke=color, sw=0.3)
    for i in range(len(meters) - 1):
        xa = x + meters[i] * scale
        xb = x + meters[i + 1] * scale
        fill = color if i % 2 == 0 else "none"
        svg.rect(xa, y - h, xb - xa, h, fill=fill, stroke=color, sw=0.25)
    for m in meters:
        xx = x + m * scale
        svg.line(xx, y - h - 0.5, xx, y + 0.5, stroke=color, sw=0.25)
        svg.text(xx, y + 2.6, str(m).replace(".", ","), size=1.8, anchor="middle",
                 family=MONO, fill=color)
    svg.text(x + meters[-1] * scale + 3.2, y + 2.6, "m", size=1.8, fill=color,
             family=MONO)


def title_block(svg: SVG, x, y, w, h, prancha, titulo, escala, extra=None,
                area=None, rev="01 — DEZ/2026", projeto="CASA BASE"):
    """Bloco de título editorial, em mm."""
    svg.rect(x, y, w, h, fill="none", stroke=INK, sw=0.5)
    svg.line(x, y + 15, x + w, y + 15, stroke=INK, sw=0.3)
    svg.line(x + w * 0.62, y + 15, x + w * 0.62, y + h, stroke=INK, sw=0.25)
    svg.line(x, y + h - 15, x + w, y + h - 15, stroke=INK, sw=0.25)
    svg.text(x + 4, y + 6.2, projeto, size=7.2, family=SERIF, weight=700, ls=0.35)
    svg.text(x + 4, y + 11.4, "ARQUITETURA ESSENCIAL • CONSTRUÇÃO CONSCIENTE",
             size=1.85, fill=DIM, ls=0.35)
    svg.text(x + 4, y + 22, titulo.upper(), size=3.4, weight=700, ls=0.45)
    svg.text(x + 4, y + 28, f"ESCALA {escala}", size=2.3, fill=DIM, family=MONO)
    if area:
        svg.text(x + 4, y + 34, area, size=2.1, fill=DIM, family=MONO)
    if extra:
        svg.text(x + 4, y + 40, extra, size=1.9, fill=DIM, family=MONO)
    # carimbo à direita
    rx = x + w * 0.62 + 4
    svg.text(rx, y + 22, "PRANCHA", size=1.8, fill=DIM, ls=0.3)
    svg.text(rx, y + 29, prancha, size=4.6, weight=700, family=MONO)
    svg.text(rx, y + 36, rev, size=1.8, fill=DIM, family=MONO)
    # aviso
    svg.text(x + 4, y + h - 9.2,
             "ANTEPROJETO PARA ESTUDO. NÃO EXECUTAR SEM PROJETO EXECUTIVO, ESTRUTURAL E ART/RRT.",
             size=1.55, fill=ACCENT, weight=700, ls=0.15)
    svg.text(x + 4, y + h - 5.2,
             "Verifique recuos, taxas de ocupação e legislação municipal antes de construir.",
             size=1.55, fill=DIM)
    svg.text(x + 4, y + h - 2.6,
             "Desenho gerado para o manual Casa Base • dezembro/2026 • dimensões em metros.",
             size=1.45, fill=DIM)
