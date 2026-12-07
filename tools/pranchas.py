#!/usr/bin/env python3
"""Pranchas complementares do anteprojeto Casa Base."""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from svgkit import (
    SVG, Plan, arrow, dim_h, dim_v, north_arrow, scale_bar, title_block,
    SANS, SERIF, MONO, INK, PAPER, WALL, ROOM, WET, VERANDA, CARPORT,
    DIM, LINE, ACCENT, GLASS, WOOD, GREEN,
)
import gerar_projeto as gp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "projeto")

ROOF = "#e9e0cf"
ROOF2 = "#f0e8d9"
ROOF3 = "#ded3bf"
SOIL = "#d8c9b4"


def roof_eave_detail(svg: SVG, x=22, y=418):
    """Detalhe esquemático de beiral/calha em 1:20 (1 m = 50 mm)."""
    s = 50.0
    svg.text(x, y, "DETALHE 1 — BEIRAL, CALHA E VENTILAÇÃO (1:20)", size=2.2,
             weight=700, ls=0.3)
    # parede
    svg.rect(x + 8, y + 12, 9, 38, fill="#d9d2c5", stroke=INK, sw=0.3)
    for yy in range(int(y + 14), int(y + 49), 3):
        svg.line(x + 8, yy, x + 17, yy, stroke=LINE, sw=0.18)
    svg.text(x + 12.5, y + 35, "PAREDE", size=1.35, anchor="middle", weight=700,
             fill=DIM, transform=f"rotate(-90 {x+12.5:.2f} {y+35:.2f})")
    # telha inclinada
    svg.poly([(x + 2, y + 12), (x + 100, y - 4), (x + 100, y + 1), (x + 2, y + 18)],
             fill="#d8cbb6", stroke=INK, sw=0.3)
    svg.poly([(x + 2, y + 18), (x + 100, y + 1), (x + 100, y + 4), (x + 2, y + 21)],
             fill="#b9ada0", stroke=INK, sw=0.25)
    svg.text(x + 58, y + 2, "TELHA METÁLICA TERMOACÚSTICA", size=1.3, fill=DIM,
             family=MONO)
    # terça
    svg.rect(x + 30, y + 9, 5, 4, fill=INK)
    svg.text(x + 37, y + 10, "TERÇA", size=1.25, fill=DIM, family=MONO)
    # calha
    svg.path(f"M {x+2:.2f} {y+10:.2f} L {x-2:.2f} {y+15:.2f} L {x-2:.2f} {y+21:.2f} "
             f"L {x+2:.2f} {y+21:.2f}", fill="none", stroke=GLASS, sw=1.0)
    svg.text(x - 4, y + 25, "CALHA", size=1.25, fill=GLASS, family=MONO)
    # condutor
    svg.line(x - 1.5, y + 21, x - 1.5, y + 42, stroke=GLASS, sw=1.0)
    svg.text(x - 7, y + 33, "CONDUTOR", size=1.25, fill=GLASS, family=MONO,
             transform=f"rotate(-90 {x-7:.2f} {y+33:.2f})")
    # forro
    svg.line(x + 17, y + 30, x + 100, y + 17, stroke=INK, sw=0.45)
    svg.text(x + 62, y + 20, "FORRO + ISOLAMENTO", size=1.25, fill=DIM, family=MONO)
    # tela antivoo / ventilação
    for i in range(7):
        svg.line(x + 19 + i * 1.2, y + 22, x + 19 + i * 1.2, y + 28, stroke=DIM, sw=0.2)
    svg.text(x + 22, y + 31, "TELA", size=1.2, fill=DIM, family=MONO)
    arrow(svg, x + 30, y + 25, x + 42, y + 22, color=GREEN, sw=0.45, head=2.0)
    svg.text(x + 44, y + 24, "VENTILAÇÃO", size=1.2, fill=GREEN, family=MONO)
    # cota
    svg.line(x - 6, y + 12, x - 6, y + 21, stroke=DIM, sw=0.25)
    svg.text(x - 8, y + 17, "0,40", size=1.2, anchor="middle", fill=DIM, family=MONO,
             transform=f"rotate(-90 {x-8:.2f} {y+17:.2f})")


class Sec:
    """Seção vertical: x = distância, z = altura (metros)."""
    def __init__(self, svg, scale=20, ox=30, oy=30, xmin=-2.4, zmax=5.4, zmin=-0.6):
        self.svg = svg
        self.scale = scale
        self.ox = ox
        self.oy = oy
        self.xmin = xmin
        self.zmax = zmax
        self.zmin = zmin

    def X(self, x):
        return self.ox + (x - self.xmin) * self.scale

    def Z(self, z):
        return self.oy + (self.zmax - z) * self.scale

    def sx(self, v):
        return v * self.scale

    def rect_m(self, x, z, w, h, **kw):
        self.svg.rect(self.X(x), self.Z(z + h), self.sx(w), self.sx(h), **kw)

    def line_m(self, x1, z1, x2, z2, **kw):
        self.svg.line(self.X(x1), self.Z(z1), self.X(x2), self.Z(z2), **kw)

    def poly_m(self, pts, **kw):
        self.svg.poly([(self.X(x), self.Z(z)) for x, z in pts], **kw)

    def text_m(self, x, z, s, size=2.2, **kw):
        self.svg.text(self.X(x), self.Z(z), s, size=size, **kw)

    def circle_m(self, x, z, r, **kw):
        self.svg.circle(self.X(x), self.Z(z), self.sx(r), **kw)


def sec_window(sec, x, z0, z1, t=0.14, glass=GLASS):
    """Janela em parede cortada (grossura t, altura z0..z1)."""
    sec.line_m(x, z0, x + t, z0, stroke=INK, sw=0.35)
    sec.line_m(x, z1, x + t, z1, stroke=INK, sw=0.35)
    sec.line_m(x + t / 2, z0, x + t / 2, z1, stroke=glass, sw=0.7)
    sec.line_m(x, z0, x, z1, stroke=glass, sw=0.3)
    sec.line_m(x + t, z0, x + t, z1, stroke=glass, sw=0.3)


def sec_wall_with_openings(sec, x, z_top, openings, t=0.14):
    """Parede cortada com aberturas [(z0,z1,tipo)]."""
    z = 0.0
    for z0, z1, kind in sorted(openings):
        if z0 > z:
            sec.rect_m(x, z, t, z0 - z, fill=WALL, stroke=WALL, sw=0.15)
        if kind == "window":
            sec_window(sec, x, z0, z1, t)
        else:
            # porta: batente e folha
            sec.line_m(x, z0, x, z1, stroke=DIM, sw=0.35)
            sec.line_m(x + t, z0, x + t, z1, stroke=DIM, sw=0.35)
            sec.line_m(x + 0.02, z0 + 0.02, x + 0.02, z1 - 0.02, stroke=WOOD, sw=0.5)
        z = z1
    if z < z_top:
        sec.rect_m(x, z, t, z_top - z, fill=WALL, stroke=WALL, sw=0.15)


def roof_band(sec, x1, z1, x2, z2, thickness=0.16):
    """Faixa de telhado inclinada com núcleo e faces."""
    dx, dz = x2 - x1, z2 - z1
    L = math.hypot(dx, dz) or 1
    nx, nz = -dz / L * thickness, dx / L * thickness
    sec.poly_m([(x1, z1), (x2, z2), (x2 + nx, z2 + nz), (x1 + nx, z1 + nz)],
               fill="#d9cbb7", stroke=INK, sw=0.3)
    sec.poly_m([(x1, z1), (x2, z2), (x2 + nx * 0.35, z2 + nz * 0.35),
                (x1 + nx * 0.35, z1 + nz * 0.35)],
               fill="#7d7469", stroke="none")


def prancha_cortes():
    svg = SVG(594, 420)
    soil = svg.pattern("hatch", "#c9b9a5", 3.0)
    conc = svg.pattern("dots", "#a79f92", 2.8)

    # ------------------------------------------------------------------ A-A
    x0, y0 = 30, 28
    sec = Sec(svg, scale=20, ox=x0, oy=y0, xmin=-2.5, zmax=5.5)
    sec.rect_m(-2.5, -0.60, 16.0, 0.35, fill=soil, stroke="none")
    sec.line_m(-2.5, -0.25, 13.5, -0.25, stroke=INK, sw=0.4)
    sec.rect_m(0, -0.25, 11.2, 0.13, fill=conc, stroke=INK, sw=0.3)
    sec.rect_m(0, -0.45, 0.20, 0.33, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(11.0, -0.45, 0.20, 0.33, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(-2.2, -0.20, 2.2, 0.08, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(11.2, -0.20, 1.5, 0.08, fill=conc, stroke=INK, sw=0.25)
    sec.line_m(-2.2, 0, 13.0, 0, stroke=INK, sw=0.5)
    sec_wall_with_openings(sec, 0.00, 3.20, [(0.90, 2.30, "window")])
    sec_wall_with_openings(sec, 4.94, 3.20, [(0.00, 2.10, "door")])
    sec_wall_with_openings(sec, 8.28, 3.20, [])
    sec_wall_with_openings(sec, 11.06, 3.20, [(1.10, 2.10, "window")])
    sec.line_m(0.14, 3.20, 11.06, 3.20, stroke=INK, sw=0.6)
    sec.rect_m(0.14, 3.20, 10.92, 0.08, fill="#e1d6c3", stroke=INK, sw=0.25)
    roof_band(sec, -2.2, 4.25, 12.7, 4.25, 0.16)
    for ex, ez in [(-2.2, 4.25), (12.7, 4.25)]:
        sec.line_m(ex, ez - 0.18, ex, ez, stroke=ACCENT, sw=0.8)
        sec.circle_m(ex, ez - 0.28, 0.10, fill=GLASS, stroke=INK, sw=0.2)
    sec.rect_m(9.2, 4.30, 1.2, 0.06, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(9.2, 4.36, 1.2, 1.0, fill="#f7f2e7", stroke=INK, sw=0.35, dash="1.2 0.8")
    sec.text_m(9.8, 4.85, "1.000 L", size=1.4, anchor="middle", weight=700, family=MONO)
    sec.text_m(9.8, 4.55, "CAIXA D'ÁGUA", size=1.2, anchor="middle", fill=DIM)
    sec.rect_m(0.60, 2.20, 1.20, 0.60, fill=GLASS, stroke=GLASS, sw=0.2)
    sec.rect_m(5.80, 1.20, 1.50, 1.00, fill=GLASS, stroke=GLASS, sw=0.2)
    sec.rect_m(9.20, 1.40, 1.00, 0.60, fill=GLASS, stroke=GLASS, sw=0.2)
    sofá(sec, 1.05, 0.0, 2.10, 0.95, 3.15)
    mesa(sec, 3.30, 3.30, 4.10, 4.10)
    sec.rect_m(5.20, 0.0, 2.90, 0.90, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(5.20, 0.90, 2.90, 0.05, fill=INK, stroke=INK, sw=0.1)
    sec.rect_m(6.30, 0.80, 0.60, 0.10, fill=GLASS, stroke=GLASS, sw=0.2)
    sec.rect_m(8.55, 0.0, 0.60, 0.85, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(8.63, 0.25, 0.44, 0.44, fill="none", stroke=GLASS, sw=0.2)
    sec.rect_m(9.25, 0.0, 0.50, 0.75, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(10.25, 0.0, 0.65, 0.80, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(2.20, 2.45, 0.90, 0.28, fill="none", stroke=ACCENT, sw=0.35, dash="0.9 0.7")
    sec.text_m(2.65, 2.86, "AC 12k", size=1.2, fill=ACCENT, weight=700, halo=True)
    for z, label in [(-0.25, "-0,25"), (0.0, "0,00"), (3.20, "3,20"),
                     (4.25, "4,25"), (4.80, "4,80")]:
        sec.line_m(-2.4, z, -2.1, z, stroke=DIM, sw=0.2)
        sec.text_m(-2.55, z, label, size=1.5, anchor="end", fill=DIM, family=MONO)
    for xa, xb, label in [(-2.2, 0, "2,20"), (0, 4.80, "4,80"),
                          (4.80, 8.00, "3,20"), (8.00, 10.64, "2,64"),
                          (10.64, 12.14, "1,50")]:
        sec.line_m(xa, -0.55, xb, -0.55, stroke=DIM, sw=0.2)
        sec.line_m(xa, -0.70, xa, -0.40, stroke=DIM, sw=0.2)
        sec.line_m(xb, -0.70, xb, -0.40, stroke=DIM, sw=0.2)
        sec.text_m((xa + xb) / 2, -0.80, label, size=1.5, anchor="middle",
                   fill=DIM, family=MONO)
    sec.text_m(-2.4, 5.20, "CORTE A-A  •  SALA / COZINHA / LAVANDERIA  •  OLHANDO OESTE",
               size=2.4, weight=700, ls=0.3)
    sec.text_m(10.9, 5.20, "1:50", size=2.0, anchor="end", fill=DIM, family=MONO)

    # ------------------------------------------------------------------ B-B
    y0 = 158
    sec = Sec(svg, scale=20, ox=x0, oy=y0, xmin=-1.5, zmax=5.5)
    sec.rect_m(-1.5, -0.60, 11.3, 0.35, fill=soil, stroke="none")
    sec.line_m(-1.5, -0.25, 9.8, -0.25, stroke=INK, sw=0.4)
    sec.rect_m(0, -0.25, 8.4, 0.13, fill=conc, stroke=INK, sw=0.3)
    sec.rect_m(0, -0.45, 0.20, 0.33, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(8.2, -0.45, 0.20, 0.33, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(-1.2, -0.20, 1.2, 0.08, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(8.4, -0.20, 1.2, 0.08, fill=conc, stroke=INK, sw=0.25)
    sec.line_m(-1.2, 0, 9.6, 0, stroke=INK, sw=0.5)
    # pátio rebaixado + parede de fundo com a porta
    sec.rect_m(3.20, 0, 2.0, 0.08, fill=conc, stroke=INK, sw=0.2, dash="1.0 0.7")
    sec.rect_m(3.20, 0, 2.0, 3.20, fill="#e9e3d7", stroke="none")
    sec.rect_m(3.55, 0, 0.90, 2.10, fill=WOOD, stroke=INK, sw=0.3)
    sec.rect_m(4.45, 2.10, 0.55, 0.35, fill=GLASS, stroke=GLASS, sw=0.35)
    sec.text_m(4.72, 2.28, "JANELA", size=1.0, anchor="middle", fill=DIM, family=MONO)
    sec.text_m(4.25, 1.0, "PORTA", size=1.0, anchor="middle", fill=WOOD, family=MONO)
    # paredes
    sec_wall_with_openings(sec, 0.00, 3.20, [(2.20, 2.80, "window")])
    sec.rect_m(3.20, 0.0, 0.14, 3.20, fill=WALL, stroke=WALL, sw=0.15)
    sec.rect_m(5.06, 0.0, 0.14, 3.20, fill=WALL, stroke=WALL, sw=0.15)
    sec_wall_with_openings(sec, 8.26, 3.20, [(0.90, 2.20, "window")])
    sec.line_m(0.14, 3.20, 3.20, 3.20, stroke=INK, sw=0.6)
    sec.line_m(5.20, 3.20, 8.26, 3.20, stroke=INK, sw=0.6)
    # telhado e clarabóia
    roof_band(sec, -1.2, 3.45, 4.2, 4.80, 0.16)
    roof_band(sec, 4.2, 4.80, 9.6, 3.45, 0.16)
    sec.rect_m(3.80, 4.55, 1.0, 0.14, fill="#f7f2e7", stroke=ACCENT, sw=0.45)
    sec.text_m(4.30, 4.78, "CLARABÓIA", size=1.0, anchor="middle", fill=ACCENT,
               weight=700, family=MONO, halo=True)
    for ex, ez in [(-1.2, 3.45), (9.6, 3.45)]:
        sec.line_m(ex, ez - 0.18, ex, ez, stroke=ACCENT, sw=0.8)
        sec.circle_m(ex, ez - 0.28, 0.10, fill=GLASS, stroke=INK, sw=0.2)
    # solar
    sec.line_m(5.0, 4.60, 7.1, 4.13, stroke=GREEN, sw=0.6)
    sec.line_m(5.0, 4.66, 7.1, 4.19, stroke=GREEN, sw=0.3)
    sec.text_m(6.0, 4.72, "SOLAR", size=1.1, fill=GREEN, weight=700, family=MONO)
    # AC Q1
    sec.rect_m(8.06, 2.45, 0.18, 0.28, fill="none", stroke=ACCENT, sw=0.35, dash="0.9 0.7")
    sec.line_m(8.15, 2.73, 8.15, 3.15, stroke=ACCENT, sw=0.3, dash="0.7 0.5")
    sec.line_m(8.15, 3.15, 8.90, 3.15, stroke=ACCENT, sw=0.3, dash="0.7 0.5")
    sec.text_m(8.10, 2.86, "AC 9k", size=1.1, fill=ACCENT, weight=700, halo=True)
    # mobiliário / pátio
    cama(sec, 5.55, 0.0, 6.95, 0.65)
    sec.rect_m(7.05, 0.0, 1.15, 1.20, fill="#f2ece0", stroke=LINE, sw=0.25)
    sec.rect_m(3.38, 0.0, 0.22, 0.45, fill=WOOD, stroke=INK, sw=0.25)
    sec.circle_m(4.56, 1.05, 0.30, fill="#c9d6bd", stroke=GREEN, sw=0.3)
    sec.rect_m(4.30, 0.0, 0.52, 0.40, fill="none", stroke=GREEN, sw=0.25)
    sec.text_m(4.30, 1.42, "ÁRVORE", size=1.0, anchor="middle", fill=GREEN,
               family=MONO, halo=True)
    # cotas
    for z, label in [(-0.25, "-0,25"), (0.0, "0,00"), (3.20, "3,20"),
                     (3.45, "3,45"), (4.80, "4,80")]:
        sec.line_m(-1.45, z, -1.15, z, stroke=DIM, sw=0.2)
        sec.text_m(-1.60, z, label, size=1.5, anchor="end", fill=DIM, family=MONO)
    for xa, xb, label in [(-1.2, 0, "1,20"), (0, 3.20, "3,20"),
                          (3.20, 5.20, "2,00"), (5.20, 8.40, "3,20"),
                          (8.40, 9.60, "1,20")]:
        sec.line_m(xa, -0.55, xb, -0.55, stroke=DIM, sw=0.2)
        sec.line_m(xa, -0.70, xa, -0.40, stroke=DIM, sw=0.2)
        sec.line_m(xb, -0.70, xb, -0.40, stroke=DIM, sw=0.2)
        sec.text_m((xa + xb) / 2, -0.80, label, size=1.5, anchor="middle",
                   fill=DIM, family=MONO)
    sec.text_m(-1.45, 5.20, "CORTE B-B  •  ENTRADA / PÁTIO / QUARTO 1  •  OLHANDO NORTE",
               size=2.2, weight=700, ls=0.25)
    sec.text_m(9.4, 5.20, "1:50", size=1.8, anchor="end", fill=DIM, family=MONO)

    # ------------------------------------------------------------------ C-C
    y0 = 292
    sec = Sec(svg, scale=20, ox=x0, oy=y0, xmin=-1.5, zmax=5.5)
    sec.rect_m(-1.5, -0.60, 11.3, 0.35, fill=soil, stroke="none")
    sec.line_m(-1.5, -0.25, 9.8, -0.25, stroke=INK, sw=0.4)
    sec.rect_m(0, -0.25, 8.4, 0.13, fill=conc, stroke=INK, sw=0.3)
    sec.rect_m(0, -0.45, 0.20, 0.33, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(8.2, -0.45, 0.20, 0.33, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(-1.2, -0.20, 1.2, 0.08, fill=conc, stroke=INK, sw=0.25)
    sec.rect_m(8.4, -0.20, 1.2, 0.08, fill=conc, stroke=INK, sw=0.25)
    sec.line_m(-1.2, 0, 9.6, 0, stroke=INK, sw=0.5)
    sec_wall_with_openings(sec, 0.00, 3.20, [(1.20, 2.20, "window")])
    sec_wall_with_openings(sec, 3.44, 3.20, [])
    sec_wall_with_openings(sec, 4.48, 3.20, [(0.00, 2.10, "door")])
    sec_wall_with_openings(sec, 8.26, 3.20, [(1.80, 2.40, "window")])
    sec.line_m(0.14, 3.20, 3.44, 3.20, stroke=INK, sw=0.6)
    sec.line_m(3.58, 3.20, 4.48, 3.20, stroke=INK, sw=0.6)
    sec.line_m(4.62, 3.20, 8.26, 3.20, stroke=INK, sw=0.6)
    roof_band(sec, -1.2, 3.45, 4.2, 4.80, 0.16)
    roof_band(sec, 4.2, 4.80, 9.6, 3.45, 0.16)
    for ex, ez in [(-1.2, 3.45), (9.6, 3.45)]:
        sec.line_m(ex, ez - 0.18, ex, ez, stroke=ACCENT, sw=0.8)
        sec.circle_m(ex, ez - 0.28, 0.10, fill=GLASS, stroke=INK, sw=0.2)
    # cozinha
    sec.rect_m(0.14, 0.0, 0.60, 0.90, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(0.14, 0.90, 0.60, 0.05, fill=INK, stroke=INK, sw=0.1)
    sec.rect_m(0.30, 0.80, 0.35, 0.10, fill=GLASS, stroke=GLASS, sw=0.2)
    sec.text_m(0.45, 1.15, "BANCADA", size=0.95, fill=DIM, family=MONO, halo=True)
    # banheiro: box e banheira em corte
    sec.rect_m(7.00, 0.0, 1.20, 0.08, fill="#e8e0d0", stroke=INK, sw=0.2)
    sec.rect_m(7.00, 0.0, 0.06, 2.10, fill=GLASS, stroke=GLASS, sw=0.35)
    sec.text_m(7.10, 2.18, "BOX", size=1.0, fill=GLASS, family=MONO, halo=True)
    sec.rect_m(6.45, 0.0, 1.75, 0.55, fill="#f7f2e7", stroke=LINE, sw=0.3)
    sec.text_m(7.30, 0.35, "BANHEIRA", size=1.0, anchor="middle", fill=DIM,
               family=MONO, halo=True)
    # pia / vaso em elevação
    sec.rect_m(4.80, 0.0, 1.60, 0.85, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(4.80, 0.85, 1.60, 0.05, fill=INK, stroke=INK, sw=0.1)
    for cx in (5.20, 6.00):
        sec.circle_m(cx, 0.88, 0.13, fill="none", stroke=GLASS, sw=0.2)
    sec.text_m(5.60, 1.12, "BANCADA DUPLA", size=0.9, anchor="middle", fill=DIM,
               family=MONO, halo=True)
    # AC no forro
    sec.text_m(8.40, 3.30, "LINHA AC NO FORRO", size=0.95, fill=ACCENT,
               family=MONO, halo=True)
    # cotas
    for z, label in [(-0.25, "-0,25"), (0.0, "0,00"), (3.20, "3,20"),
                     (3.45, "3,45"), (4.80, "4,80")]:
        sec.line_m(-1.45, z, -1.15, z, stroke=DIM, sw=0.2)
        sec.text_m(-1.60, z, label, size=1.5, anchor="end", fill=DIM, family=MONO)
    for xa, xb, label in [(-1.2, 0, "1,20"), (0, 3.44, "3,44"),
                          (3.44, 4.48, "1,04"), (4.48, 8.40, "3,92"),
                          (8.40, 9.60, "1,20")]:
        sec.line_m(xa, -0.55, xb, -0.55, stroke=DIM, sw=0.2)
        sec.line_m(xa, -0.70, xa, -0.40, stroke=DIM, sw=0.2)
        sec.line_m(xb, -0.70, xb, -0.40, stroke=DIM, sw=0.2)
        sec.text_m((xa + xb) / 2, -0.80, label, size=1.5, anchor="middle",
                   fill=DIM, family=MONO)
    sec.text_m(-1.45, 5.20, "CORTE C-C  •  COZINHA / CIRCULAÇÃO / BANHEIRO  •  OLHANDO NORTE",
               size=2.2, weight=700, ls=0.25)
    sec.text_m(9.4, 5.20, "1:50", size=1.8, anchor="end", fill=DIM, family=MONO)

    # --------------------------------------------------------------- notas
    nx = 355
    svg.text(nx, 28, "QUADRO DE NÍVEIS", size=2.4, weight=700, ls=0.4)
    rows = [
        ("Terreno natural", "-0,25"),
        ("Piso acabado", "0,00"),
        ("Forro", "+3,20"),
        ("Beiral / eave", "+3,45"),
        ("Cumeeira", "+4,80"),
        ("Radier", "-0,12"),
        ("Fundação", "-0,45"),
    ]
    yy = 35
    for k, v in rows:
        svg.text(nx, yy, k, size=1.85, fill=DIM)
        svg.text(nx + 140, yy, v, size=1.85, anchor="end", family=MONO, weight=700)
        yy += 5.0
    svg.line(nx, yy - 2.4, nx + 140, yy - 2.4, stroke=LINE, sw=0.25)

    svg.text(nx, 85, "O QUE ESTES CORTES MOSTRAM", size=2.4, weight=700, ls=0.4)
    notes = [
        "Pé direito livre de 3,20 m — 50 cm acima do padrão de 2,70 m.",
        "Radier de 12 cm sobre base compactada, com impermeabilização",
        "nas áreas molhadas e acabamento polido.",
        "Alvenaria estrutural de 14 cm; cintas e vergas em concreto.",
        "Cobertura metálica em duas águas, telha sanduíche de 30 mm,",
        "beirais de 1,20 m nas laterais e 2,20 m na frente.",
        "Pátio de entrada de 2,00 × 2,00 m, recuado, com árvore,",
        "banco, porta de madeira e clarabóia de 1,00 × 1,00 m.",
        "Banheiro de 9,10 m² com banheira, box, vaso e bancada dupla.",
        "Forro com isolamento térmico e attic ventilado.",
        "Clarabóias sobre a circulação e sobre o pátio.",
        "Infra de ar-condicionado: evaporadora alta, linha frigorígena,",
        "dreno e circuito elétrico dedicado.",
        "",
        "Todas as alturas e espessuras são de anteprojeto.",
        "O projeto executivo e o cálculo estrutural prevalecem.",
    ]
    yy = 93
    for line in notes:
        if line == "":
            yy += 2.2
            continue
        svg.text(nx, yy, line, size=1.7, fill=DIM)
        yy += 4.4

    svg.text(nx, 205, "MATERIAIS / ACABAMENTOS", size=2.4, weight=700, ls=0.4)
    pal = [
        ("Piso", "concreto polido + porcelanato nas áreas molhadas"),
        ("Parede", "bloco de concreto aparente, pintura mineral"),
        ("Forro", "drywall + lã de PET; madeira na varanda"),
        ("Cobertura", "aço galvanizado + sanduíche PU/PVDF"),
        ("Esquadria", "alumínio preto + vidro laminado"),
    ]
    yy = 213
    for k, v in pal:
        svg.text(nx, yy, k.upper(), size=1.55, fill=ACCENT, weight=700, family=MONO)
        svg.text(nx + 25, yy, v, size=1.7, fill=DIM)
        yy += 6.0

    title_block(svg, 400, 330, 176, 72, "04/08", "Cortes A-A, B-B e C-C", "1:50",
                area="PÉ DIREITO 3,20 m • CUMEEIRA 4,80 m",
                extra="RADIER 12 cm • ALVENARIA 14 cm • COBERTURA METÁLICA")
    scale_bar(svg, 30, 410, scale=20, meters=(0, 1, 2, 5))
    svg.save(os.path.join(OUT, "cortes.svg"))
    print("ok cortes.svg")


def sofá(sec, x, z, w, h, y):
    # silhueta de sofá em corte (x, largura, altura)
    sec.rect_m(x, z + 0.18, w, 0.42, fill="#f7f2e7", stroke=LINE, sw=0.3)
    sec.rect_m(x, z + 0.60, 0.12, 0.35, fill="#f7f2e7", stroke=LINE, sw=0.25)


def mesa(sec, x1, y1, x2, y2):
    # mesa em corte: tampo e pernas
    sec.rect_m(x1, 0.72, x2 - x1, 0.05, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.line_m(x1 + 0.05, 0.0, x1 + 0.05, 0.72, stroke=LINE, sw=0.25)
    sec.line_m(x2 - 0.05, 0.0, x2 - 0.05, 0.72, stroke=LINE, sw=0.25)


def bancada(sec, x, z, x2, y2, h):
    sec.rect_m(x, h, x2 - x, 0.05, fill="#f7f2e7", stroke=LINE, sw=0.25)
    sec.rect_m(x, 0.0, x2 - x, h, fill="none", stroke=LINE, sw=0.2, dash="0.8 0.6")


def cama(sec, x, z, x2, h):
    sec.rect_m(x, 0.18, x2 - x, 0.35, fill="#f7f2e7", stroke=LINE, sw=0.3)
    sec.rect_m(x, 0.53, x2 - x, 0.12, fill="#e8dfd0", stroke=LINE, sw=0.2)


def block_texture(elev: Sec, x, z, w, h, step=0.20, color="#cfc6b8"):
    """Juntas de bloco aparente em elevação."""
    rows = max(1, int(h / step))
    cols = max(1, int(w / (step * 2)))
    for r in range(rows + 1):
        zz = z + r * step
        elev.line_m(x, zz, x + w, zz, stroke=color, sw=0.18)
        offset = 0 if r % 2 == 0 else step
        for c in range(cols + 1):
            xx = x + offset + c * step * 2
            if x + 0.02 < xx < x + w - 0.02:
                elev.line_m(xx, zz, xx, min(zz + step, z + h), stroke=color, sw=0.18)


def wood_slats(elev: Sec, x, z, w, h, step=0.12, color=WOOD):
    n = max(1, int(w / step))
    for i in range(n + 1):
        xx = x + i * step
        elev.line_m(xx, z, xx, z + h, stroke=color, sw=0.35)


def glass_panel(elev: Sec, x, z, w, h, mullions=3):
    elev.rect_m(x, z, w, h, fill="#c7d7d8", stroke=INK, sw=0.35)
    for i in range(1, mullions):
        xx = x + w * i / mullions
        elev.line_m(xx, z, xx, z + h, stroke="#40504f", sw=0.3)
    elev.line_m(x, z + h / 2, x + w, z + h / 2, stroke="#40504f", sw=0.25)


def shrub(elev: Sec, x, z, r=0.45, color=GREEN):
    elev.circle_m(x, z + r * 0.7, r, fill="#c9d6bd", stroke=color, sw=0.25)
    elev.circle_m(x, z + r * 1.3, r * 0.7, fill="#c9d6bd", stroke=color, sw=0.25)
    elev.line_m(x, z, x, z + r, stroke=color, sw=0.3)


def prancha_fachadas():
    svg = SVG(594, 420)

    # ---------------------------------------------------------- fachada frontal
    sec = Sec(svg, scale=20, ox=30, oy=28, xmin=-1.5, zmax=5.35)
    # terreno e piso
    sec.rect_m(-1.5, -0.30, 11.3, 0.30, fill="#e7eadb", stroke="none")
    sec.line_m(-1.5, -0.25, 9.8, -0.25, stroke=INK, sw=0.4)
    sec.rect_m(-1.2, -0.20, 10.8, 0.20, fill="#efe6d6", stroke="none")
    sec.line_m(-1.2, 0, 9.6, 0, stroke=INK, sw=0.55)
    # volumes: sala, pátio recuado e quarto 1
    sec.rect_m(0, 0, 3.20, 3.20, fill="#e9e3d7", stroke=INK, sw=0.4)
    block_texture(sec, 0, 0, 3.20, 3.20)
    glass_panel(sec, 0.40, 0.90, 1.70, 1.40, mullions=2)
    # pátio rebaixado: parede de fundo, door, sidelight, sombra
    sec.rect_m(3.20, 0, 2.00, 3.20, fill="#dfd7c9", stroke="none")
    sec.rect_m(3.20, 0, 2.00, 3.20, fill="#2b2722", stroke="none", opacity=0.13)
    sec.rect_m(3.55, 0, 0.90, 2.10, fill=WOOD, stroke=INK, sw=0.35)
    sec.rect_m(3.62, 0.05, 0.76, 1.98, fill="none", stroke="#7a5a3e", sw=0.22)
    glass_panel(sec, 4.50, 2.10, 0.50, 0.35, mullions=1)
    # paredes laterais do pátio
    sec.rect_m(3.20, 0, 0.14, 3.20, fill="#b9b0a2", stroke=INK, sw=0.25)
    sec.rect_m(5.06, 0, 0.14, 3.20, fill="#b9b0a2", stroke=INK, sw=0.25)
    # árvore e banco dentro do pátio
    sec.rect_m(4.33, 0.0, 0.52, 0.35, fill="#b9a58a", stroke=INK, sw=0.25)
    sec.circle_m(4.59, 1.05, 0.34, fill="#c9d6bd", stroke=GREEN, sw=0.3)
    sec.circle_m(4.59, 1.05, 0.04, fill=GREEN)
    sec.rect_m(3.38, 0.0, 0.22, 0.42, fill=WOOD, stroke=INK, sw=0.2)
    # quarto 1 + carport
    sec.rect_m(5.20, 0, 3.20, 3.20, fill="#e9e3d7", stroke=INK, sw=0.4)
    block_texture(sec, 5.20, 0, 3.20, 3.20)
    wood_slats(sec, 5.38, 0.22, 1.55, 2.55, step=0.14)
    sec.rect_m(5.38, 0.22, 1.55, 2.55, fill="none", stroke=WOOD, sw=0.35)
    # carport
    sec.line_m(5.20, 2.80, 8.20, 2.80, stroke=INK, sw=0.7)
    sec.line_m(5.20, 2.72, 8.20, 2.72, stroke=DIM, sw=0.3)
    for px in (5.20, 8.20):
        sec.rect_m(px - 0.06, 0.0, 0.12, 2.80, fill=WOOD, stroke=INK, sw=0.3)
    sec.rect_m(5.65, 0.10, 1.85, 1.20, fill="#f1ece1", stroke=LINE, sw=0.3, rx=0.3)
    sec.rect_m(5.95, 0.72, 1.20, 0.48, fill="none", stroke=LINE, sw=0.25)
    carro_rodas(sec, 5.95, 7.15, 0.28)
    # pilares principais
    for px in (-1.20, 9.60):
        sec.rect_m(px - 0.07, 0.0, 0.14, 3.45, fill="#2c2b29", stroke=INK, sw=0.3)
    # telhado em duas águas
    sec.poly_m([(-1.2, 3.45), (4.2, 4.80), (9.6, 3.45), (9.6, 3.58),
                (4.2, 4.93), (-1.2, 3.58)], fill="#cfc2ad", stroke=INK, sw=0.35)
    sec.line_m(-1.2, 3.45, 9.6, 3.45, stroke=INK, sw=0.7)
    # tímpano de madeira
    sec.poly_m([(-1.2, 3.45), (4.2, 4.80), (9.6, 3.45)], fill="#e9e3d7",
               stroke="none")
    for i in range(30):
        xx = -1.1 + i * 0.18
        if xx < 4.1:
            ztop = 3.45 + (xx + 1.2) / 5.4 * 1.35
            sec.line_m(xx, 3.47, xx, ztop - 0.04, stroke=WOOD, sw=0.3)
        xx2 = 4.3 + i * 0.18
        if xx2 < 9.5:
            ztop = 4.80 - (xx2 - 4.2) / 5.4 * 1.35
            sec.line_m(xx2, 3.47, xx2, ztop - 0.04, stroke=WOOD, sw=0.3)
    glass_panel(sec, 2.55, 3.62, 1.10, 0.60, mullions=2)
    # treliça aparente
    for x1, z1, x2, z2 in [(-1.2, 3.45, 4.2, 4.80), (4.2, 4.80, 9.6, 3.45),
                           (4.2, 3.45, 4.2, 4.80), (1.4, 3.45, 4.2, 4.25),
                           (7.0, 3.45, 4.2, 4.25)]:
        sec.line_m(x1, z1, x2, z2, stroke="#2c2b29", sw=0.3)
    for px in (-1.2, 9.6):
        sec.circle_m(px, 3.28, 0.10, fill=GLASS, stroke=INK, sw=0.2)
    # varanda: banco e vasos
    sec.rect_m(-0.95, 0.0, 0.42, 0.45, fill=WOOD, stroke=INK, sw=0.25)
    shrub(sec, -0.4, 0.0, 0.35)
    shrub(sec, 0.7, 0.0, 0.30)
    shrub(sec, 3.05, 0.0, 0.28)
    # textos / cotas
    sec.text_m(-1.4, 5.20, "FACHADA FRONTAL  •  SUL  •  1:50", size=2.4,
               weight=700, ls=0.3)
    sec.text_m(9.4, 5.20, "1:50", size=2.0, anchor="end", fill=DIM, family=MONO)
    for xa, xb, label in [(-1.2, 9.6, "10,80"), (0, 8.4, "8,40")]:
        sec.line_m(xa, 5.02, xb, 5.02, stroke=DIM, sw=0.2)
        sec.text_m((xa + xb) / 2, 5.10, label, size=1.7, anchor="middle",
                   fill=DIM, family=MONO)
    for z, label in [(0, "0,00"), (3.20, "3,20"), (4.80, "4,80")]:
        sec.line_m(-1.45, z, -1.15, z, stroke=DIM, sw=0.2)
        sec.text_m(-1.55, z, label, size=1.5, anchor="end", fill=DIM, family=MONO)
    sec.text_m(4.20, 3.02, "PÁTIO 2,00 × 2,00", size=1.3, anchor="middle",
               fill=ACCENT, weight=700, family=MONO, halo=True)
    # callouts
    callout(svg, sec, 1.2, 2.45, "bloco aparente", -0.1, 4.0)
    callout(svg, sec, 1.4, 1.55, "vidro laminado", 0.4, 3.05)
    callout(svg, sec, 3.9, 1.1, "porta madeira", 2.8, 2.55)
    callout(svg, sec, 4.6, 1.4, "árvore no pátio", 5.8, 1.9)
    callout(svg, sec, 6.2, 1.6, "ripado madeira", 7.0, 3.05)
    callout(svg, sec, 7.0, 2.85, "aço", 8.0, 3.7)

    # ---------------------------------------------------------- lateral leste
    sec = Sec(svg, scale=20, ox=30, oy=185, xmin=-2.5, zmax=5.35)
    sec.rect_m(-2.5, -0.30, 15.5, 0.30, fill="#e7eadb", stroke="none")
    sec.line_m(-2.5, -0.25, 13.0, -0.25, stroke=INK, sw=0.4)
    sec.rect_m(-2.2, -0.20, 14.9, 0.20, fill="#efe6d6", stroke="none")
    sec.line_m(-2.2, 0, 12.7, 0, stroke=INK, sw=0.55)
    sec.rect_m(0, 0, 11.2, 3.20, fill="#e9e3d7", stroke=INK, sw=0.4)
    block_texture(sec, 0, 0, 11.2, 3.20)
    # janelas do quarto 1, quarto 2, banheiro e quarto 3
    glass_panel(sec, 0.60, 0.90, 1.60, 1.40, mullions=3)
    glass_panel(sec, 3.60, 0.90, 1.60, 1.40, mullions=3)
    glass_panel(sec, 6.30, 1.80, 1.00, 0.60, mullions=2)
    glass_panel(sec, 8.80, 0.90, 1.60, 1.40, mullions=3)
    # ar-condicionado (evaporadoras sobre as janelas)
    for ax, ay in [(0.85, 2.45), (3.85, 2.45), (9.05, 2.45)]:
        sec.rect_m(ax, ay, 0.80, 0.28, fill="none", stroke=ACCENT, sw=0.35,
                   dash="0.9 0.7")
        sec.text_m(ax + 0.40, ay + 0.14, "AC", size=1.15, fill=ACCENT, weight=700,
                   anchor="middle")
    sec.text_m(7.6, 0.55, "CONDENSADORAS → ÁREA TÉCNICA (FUNDOS)", size=1.15,
               fill=ACCENT, family=MONO, halo=True)
    # telhado: plano leste (faixa) e beiral
    sec.poly_m([(-2.2, 3.45), (12.7, 3.45), (12.7, 4.80), (-2.2, 4.80)],
               fill="#e4d9c6", stroke=INK, sw=0.35)
    sec.line_m(-2.2, 3.45, 12.7, 3.45, stroke=INK, sw=0.7)
    sec.line_m(-2.2, 4.80, 12.7, 4.80, stroke=INK, sw=0.45)
    for px in (-2.2, 12.7, 5.6):
        sec.circle_m(px, 3.28, 0.10, fill=GLASS, stroke=INK, sw=0.2)
        sec.line_m(px, 3.28, px, 0.0, stroke=GLASS, sw=0.45)
    shrub(sec, -1.9, 0.0, 0.35)
    shrub(sec, 11.9, 0.0, 0.35)
    sec.text_m(-2.4, 5.20, "FACHADA LATERAL LESTE  •  1:50", size=2.4,
               weight=700, ls=0.3)
    sec.text_m(12.5, 5.20, "1:50", size=2.0, anchor="end", fill=DIM, family=MONO)
    for xa, xb, label in [(-2.2, 12.7, "14,90"), (0, 11.2, "11,20")]:
        sec.line_m(xa, 5.02, xb, 5.02, stroke=DIM, sw=0.2)
        sec.text_m((xa + xb) / 2, 5.10, label, size=1.7, anchor="middle",
                   fill=DIM, family=MONO)
    for z, label in [(0, "0,00"), (3.20, "3,20"), (4.80, "4,80")]:
        sec.line_m(-2.45, z, -2.15, z, stroke=DIM, sw=0.2)
        sec.text_m(-2.55, z, label, size=1.5, anchor="end", fill=DIM, family=MONO)
    callout(svg, sec, 1.4, 1.6, "vidro laminado", 2.8, 2.7)
    callout(svg, sec, 6.8, 2.1, "janela alta banho", 7.6, 2.85)

    # ------------------------------------------------------------- notas
    nx = 360
    svg.text(nx, 30, "MATERIAIS DA FACHADA", size=2.4, weight=700, ls=0.4)
    rows = [
        ("Parede", "bloco de concreto aparente"),
        ("Pintura", "mineral / acrílica premium off-white"),
        ("Madeira", "cumaru ou treated pine, stain natural"),
        ("Aço", "galvanizado, preto fosco"),
        ("Vidro", "laminado 6+6 mm, incolor"),
        ("Cobertura", "telha sanduíche PU 30 mm, PVDF"),
        ("Calha", "chapa galvanizada 25 cm"),
        ("Piso externo", "concreto polido / lajota"),
    ]
    yy = 38
    for k, v in rows:
        svg.text(nx, yy, k.upper(), size=1.55, fill=ACCENT, weight=700, family=MONO)
        svg.text(nx + 34, yy, v, size=1.65, fill=DIM)
        yy += 5.4
    svg.line(nx, yy - 2.2, nx + 200, yy - 2.2, stroke=LINE, sw=0.25)

    svg.text(nx, 92, "INTENÇÃO DO PROJETO", size=2.4, weight=700, ls=0.4)
    notes = [
        "A fachada deixa de ser uma caixa: um pátio de 2,00 × 2,00 m",
        "é recortado no centro, com árvore, banco, porta de madeira",
        "recuada e clarabóia. O vão cria sombra, privacidade e um",
        "lugar de chegada — não apenas um buraco na parede.",
        "",
        "A sala e o quarto 1 avançam como volumes; o carport baixo",
        "à direita e a empena de madeira marcam a casa.",
        "Materiais: bloco aparente, madeira, vidro laminado e aço.",
        "O banheiro de 9,10 m² tem banheira, box e bancada dupla.",
        "",
        "ATENÇÃO: medidas e materiais são de anteprojeto.",
        "O projeto executivo define perfis, fixações e detalhes.",
    ]
    yy = 100
    for line in notes:
        if line == "":
            yy += 2.0
            continue
        svg.text(nx, yy, line, size=1.65, fill=DIM)
        yy += 4.5

    svg.text(nx, 205, "PALETA", size=2.4, weight=700, ls=0.4)
    swatches = [
        ("#e9e3d7", "bloco / off-white"),
        (WOOD, "madeira"),
        ("#2c2b29", "aço"),
        ("#c7d7d8", "vidro"),
        (GREEN, "paisagismo"),
    ]
    yy = 213
    for color, label in swatches:
        svg.rect(nx, yy - 2.2, 14, 5.4, fill=color, stroke=INK, sw=0.2)
        svg.text(nx + 18, yy, label, size=1.6, fill=DIM)
        yy += 8.0

    title_block(svg, 400, 330, 176, 72, "05/08", "Fachadas frontal e lateral",
                "1:50", area="FRENTE SUL • LATERAL LESTE",
                extra="PÁTIO RECUADO • BLOCO • MADEIRA • VIDRO • AÇO")
    svg.save(os.path.join(OUT, "fachadas.svg"))
    print("ok fachadas.svg")


def carro_rodas(elev: Sec, x1, x2, z):
    for xx in (x1, x2):
        elev.circle_m(xx, z, 0.16, fill=INK, stroke=INK, sw=0.2)


def callout(svg: SVG, sec: Sec, x, z, text, tx, tz):
    """Chamada simples em coordenadas da elevação."""
    x1, z1 = sec.X(x), sec.Z(z)
    x2, z2 = sec.X(tx), sec.Z(tz)
    svg.line(x1, z1, x2, z2, stroke=ACCENT, sw=0.25)
    svg.circle(x1, z1, 0.45, fill=ACCENT, stroke="none")
    svg.text(x2 + 1.0, z2, text, size=1.5, fill=ACCENT, family=MONO,
             halo=True)


def elec_light(p, x, y, tag=""):
    p.circle_m(x, y, 0.16, fill="#f7e6b8", stroke="#8a6b1f", sw=0.35)
    p.line_m(x - 0.23, y, x + 0.23, y, stroke="#8a6b1f", sw=0.3)
    p.line_m(x, y - 0.23, x, y + 0.23, stroke="#8a6b1f", sw=0.3)
    if tag:
        p.text_m(x, y - 0.32, tag, size=1.15, anchor="middle", fill="#8a6b1f",
                 family=MONO, halo=True)


def elec_switch(p, x, y):
    p.circle_m(x, y, 0.13, fill=PAPER, stroke="#8a6b1f", sw=0.35)
    p.line_m(x, y, x + 0.22, y + 0.18, stroke="#8a6b1f", sw=0.4)


def elec_outlet(p, x, y, tag="", color="#2f6f7a"):
    p.rect_m(x - 0.15, y - 0.10, 0.30, 0.20, fill=PAPER, stroke=color, sw=0.35)
    p.line_m(x - 0.05, y - 0.10, x - 0.05, y + 0.10, stroke=color, sw=0.3)
    p.line_m(x + 0.05, y - 0.10, x + 0.05, y + 0.10, stroke=color, sw=0.3)
    if tag:
        p.text_m(x, y - 0.24, tag, size=1.05, anchor="middle", fill=color,
                 family=MONO, halo=True)


def elec_fan(p, x, y):
    p.circle_m(x, y, 0.20, fill="none", stroke="#8a6b1f", sw=0.3)
    for ang in (0, 120, 240):
        a = math.radians(ang)
        p.line_m(x, y, x + 0.22 * math.cos(a), y + 0.22 * math.sin(a),
                 stroke="#8a6b1f", sw=0.4)


def elec_qd(p, x, y, tag="QD"):
    p.rect_m(x - 0.20, y - 0.30, 0.40, 0.60, fill=PAPER, stroke=INK, sw=0.45)
    p.text_m(x, y, tag, size=1.4, anchor="middle", weight=700, family=MONO)


def prancha_eletrica():
    svg = SVG(420, 594)
    p = Plan(svg, scale=20, ox=20, oy=20, xmin=-1.4, ymax=12.9)
    gp.draw_room_fills(p)
    gp.draw_walls(p)
    gp.draw_ac(p)

    # pontos de iluminação / tomadas / interruptores
    lights = [
        (1.0, 1.8), (2.6, 4.2), (1.6, 6.1), (2.4, 7.6), (1.7, 9.8),
        (4.03, 3.4), (4.03, 6.2), (4.03, 9.0),
        (6.4, 1.4), (6.4, 4.5), (6.4, 9.8), (6.0, 7.1),
        (4.2, 1.0), (0.8, -1.2), (3.8, -1.2), (-0.6, 5.0), (9.0, 5.0),
        (4.0, 12.0), (6.7, -3.0), (1.2, 16.2), (8.6, 16.2),
    ]
    for lx, ly in lights:
        elec_light(p, lx, ly)
    for fx, fy in [(1.6, 2.7), (6.4, 1.4), (6.4, 4.5), (6.4, 9.8), (2.2, -1.1)]:
        elec_fan(p, fx, fy)
    switches = [
        (3.26, 1.05), (4.42, 2.35), (4.42, 3.20), (0.32, 5.15), (0.32, 8.30),
        (4.42, 6.20), (4.42, 9.00), (4.42, 7.40), (4.42, 5.60),
        (3.25, 8.35), (3.55, 9.10),
    ]
    for sx, sy in switches:
        elec_switch(p, sx, sy)

    outlets = [
        (0.30, 2.60, "T"), (3.30, 3.40, "T"), (0.30, 4.60, "T"),
        (0.30, 5.60, "T"), (0.30, 7.40, "T"), (2.86, 5.65, "T"),
        (2.86, 6.90, "T"), (3.10, 5.50, "G"), (2.55, 8.02, "F"),
        (0.35, 9.00, "T"), (1.05, 9.00, "T"), (2.85, 10.55, "F"),
        (3.20, 8.90, "T"), (4.80, 6.60, "T"), (7.90, 6.60, "CH"),
        (4.80, 8.00, "T"),
        (4.75, 0.55, "T"), (7.95, 2.55, "T"), (4.75, 2.60, "T"),
        (4.75, 3.70, "T"), (7.95, 5.00, "T"), (4.75, 9.00, "T"),
        (7.95, 10.50, "T"),
        (0.05, 4.55, "EX"), (9.25, 5.80, "EX"), (4.00, 11.95, "EX"),
        (3.45, 1.20, "EX"), (5.35, -0.35, "EV"), (6.70, -0.45, "PO"),
    ]
    for ox, oy, tag in outlets:
        color = "#2f6f7a"
        if tag in ("CH", "F", "EV"):
            color = ACCENT
        elif tag == "G":
            color = GREEN
        elif tag in ("EX", "PO"):
            color = "#8a6b1f"
        elec_outlet(p, ox, oy, tag, color)

    # quadro de distribuição e ramal
    elec_qd(p, 3.52, 9.55)
    p.line_m(3.72, 9.55, 4.35, 9.55, stroke="#8a6b1f", sw=0.35, dash="1.2 0.8")
    p.text_m(4.42, 9.55, "RAMAL", size=1.2, fill="#8a6b1f", family=MONO, halo=True)
    # medidor na fachada
    p.rect_m(7.90, 0.02, 0.30, 0.18, fill=PAPER, stroke=INK, sw=0.35)
    p.text_m(8.05, -0.22, "MEDIDOR", size=1.1, anchor="middle", fill=DIM,
             family=MONO, halo=True)

    # labels de ambientes (deslocados para não cobrir os pontos)
    label_pos = {
        "sala": (2.50, 2.75), "cozinha": (2.60, 6.90),
        "lavanderia": (2.55, 9.50), "circulacao": (4.03, 8.00),
        "q1": (5.20, 2.70), "q2": (5.20, 5.55), "banho": (6.90, 7.20),
        "q3": (5.20, 10.55),
    }
    for r in gp.ROOMS:
        lx, ly = label_pos.get(r["id"], r["label"])
        p.text_m(lx, ly, r["name"], size=2.1 if r["id"] != "hall" else 1.7,
                 anchor="middle", weight=700, ls=0.25, halo=True)
    p.text_m(2.0, -1.9, "VARANDA", size=1.6, anchor="middle", fill=DIM,
             weight=700, halo=True)
    p.text_m(7.3, -3.0, "CARPORT", size=1.5, anchor="middle", fill=DIM,
             weight=700, halo=True,
             transform=f"rotate(-90 {p.X(7.3):.3f} {p.Y(-3.0):.3f})")

    # quadros
    x, y, w = 262, 28, 138
    svg.text(x, y, "QUADRO DE CARGAS (PREVISÃO)", size=2.3, weight=700, ls=0.3)
    rows = [
        ("L1", "Iluminação social", "10 A", "1,5"),
        ("L2", "Iluminação quartos", "10 A", "1,5"),
        ("T1", "Tomadas sala / hall", "16 A", "2,5"),
        ("T2", "Tomadas cozinha", "16 A", "2,5"),
        ("T3", "Lavanderia", "16 A", "2,5"),
        ("T4", "Banho", "16 A", "2,5"),
        ("T5", "Quartos", "16 A", "2,5"),
        ("AC-01", "Sala 12.000 BTU", "16 A", "2,5"),
        ("AC-02", "Q1 9.000 BTU", "16 A", "2,5"),
        ("AC-03", "Q2 9.000 BTU", "16 A", "2,5"),
        ("AC-04", "Q3 9.000 BTU", "16 A", "2,5"),
        ("CH", "Chuveiro (backup)", "32 A", "6,0"),
        ("PU", "Pressurizador", "16 A", "2,5"),
        ("PO", "Portão / externas", "16 A", "2,5"),
        ("SOL", "Solar / inversor", "20 A", "4,0"),
    ]
    yy = y + 7
    svg.line(x, yy - 3, x + w, yy - 3, stroke=INK, sw=0.35)
    for tag, desc, br, wire in rows:
        svg.text(x, yy, tag, size=1.55, family=MONO, weight=700, fill=ACCENT)
        svg.text(x + 17, yy, desc, size=1.55, fill=DIM)
        svg.text(x + 108, yy, br, size=1.5, anchor="end", family=MONO)
        svg.text(x + 128, yy, wire, size=1.5, anchor="end", family=MONO)
        yy += 4.5
    svg.line(x, yy - 2.5, x + w, yy - 2.5, stroke=INK, sw=0.35)
    svg.text(x, yy + 1.0, "Disjuntor geral 63 A • DR 40 A/30 mA • DPS • aterramento",
             size=1.35, fill=DIM)
    svg.text(x, yy + 4.6, "Carga instalada ≈ 14,5 kW • demanda ≈ 9,0 kW",
             size=1.35, fill=DIM)

    # AC schedule
    y2 = yy + 14
    svg.text(x, y2, "CLIMATIZAÇÃO — PRÉ-INSTALAÇÃO", size=2.3, weight=700, ls=0.3)
    ac_rows = [
        ("AC-01", "Sala", "12.000", "Varanda oeste"),
        ("AC-02", "Quarto 1", "9.000", "Área técnica"),
        ("AC-03", "Quarto 2", "9.000", "Área técnica"),
        ("AC-04", "Quarto 3", "9.000", "Área técnica"),
    ]
    yy = y2 + 7
    svg.line(x, yy - 3, x + w, yy - 3, stroke=LINE, sw=0.25)
    for tag, room, btu, cond in ac_rows:
        svg.text(x, yy, tag, size=1.5, family=MONO, weight=700, fill=ACCENT)
        svg.text(x + 17, yy, room, size=1.5, fill=DIM)
        svg.text(x + 72, yy, btu, size=1.5, anchor="end", family=MONO)
        svg.text(x + 92, yy, cond, size=1.45, fill=DIM)
        yy += 4.8
    svg.line(x, yy - 2.5, x + w, yy - 2.5, stroke=LINE, sw=0.25)
    svg.text(x, yy + 1.0, "Linha 1/4\" + 3/8\" • dreno 25 mm • sleeve 70 mm",
             size=1.35, fill=DIM)
    svg.text(x, yy + 4.6, "Circuito dedicado 220 V • DR • disjuntor 16 A",
             size=1.35, fill=DIM)

    # legend
    ly = yy + 15
    svg.text(x, ly, "LEGENDA", size=2.3, weight=700, ls=0.3)
    items = [
        ("light", "Ponto de luz"),
        ("fan", "Ventilador de teto"),
        ("switch", "Interruptor"),
        ("outlet", "Tomada 2P+T"),
        ("ac", "AC — previsão / infra"),
        ("qd", "Quadro de distribuição"),
    ]
    yy = ly + 7
    for kind, label in items:
        if kind == "light":
            svg.circle(x + 3, yy, 1.2, fill="#f7e6b8", stroke="#8a6b1f", sw=0.3)
            svg.line(x + 1.8, yy, x + 4.2, yy, stroke="#8a6b1f", sw=0.25)
            svg.line(x + 3, yy - 1.2, x + 3, yy + 1.2, stroke="#8a6b1f", sw=0.25)
        elif kind == "fan":
            svg.circle(x + 3, yy, 1.2, fill="none", stroke="#8a6b1f", sw=0.3)
            svg.line(x + 1.9, yy - 1.0, x + 4.1, yy + 1.0, stroke="#8a6b1f", sw=0.3)
            svg.line(x + 1.9, yy + 1.0, x + 4.1, yy - 1.0, stroke="#8a6b1f", sw=0.3)
        elif kind == "switch":
            svg.circle(x + 3, yy, 0.8, fill=PAPER, stroke="#8a6b1f", sw=0.3)
            svg.line(x + 3, yy, x + 4.4, yy + 1.0, stroke="#8a6b1f", sw=0.35)
        elif kind == "outlet":
            svg.rect(x + 1.5, yy - 1.2, 3.0, 2.4, fill=PAPER, stroke="#2f6f7a", sw=0.3)
            svg.line(x + 2.6, yy - 1.2, x + 2.6, yy + 1.2, stroke="#2f6f7a", sw=0.25)
        elif kind == "ac":
            svg.rect(x + 1.2, yy - 1.2, 3.6, 2.4, fill="none", stroke=ACCENT, sw=0.35,
                     dash="0.9 0.7")
        else:
            svg.rect(x + 1.5, yy - 1.2, 3.0, 2.4, fill=PAPER, stroke=INK, sw=0.3)
        svg.text(x + 8, yy, label, size=1.55, fill=DIM)
        yy += 6.0

    # diagrama unifilar simplificado
    dy = 300
    svg.text(x, dy, "DIAGRAMA UNIFILAR (SIMPLIFICADO)", size=2.3, weight=700, ls=0.3)
    bx, by = x + 10, dy + 10
    svg.rect(bx, by, 44, 10, fill=PAPER, stroke=INK, sw=0.35)
    svg.text(bx + 22, by + 5, "RAMAL 63 A", size=1.6, anchor="middle", weight=700,
             family=MONO)
    svg.line(bx + 22, by + 10, bx + 22, by + 18, stroke=INK, sw=0.4)
    svg.rect(bx, by + 18, 44, 14, fill=PAPER, stroke=INK, sw=0.45)
    svg.text(bx + 22, by + 25, "QD 24/32", size=1.7, anchor="middle", weight=700,
             family=MONO)
    svg.line(bx + 22, by + 32, bx + 22, by + 40, stroke=INK, sw=0.4)
    svg.rect(bx + 4, by + 40, 36, 9, fill=PAPER, stroke=ACCENT, sw=0.35)
    svg.text(bx + 22, by + 44.5, "DR 40A / DPS", size=1.5, anchor="middle",
             family=MONO, fill=ACCENT)
    svg.line(bx + 22, by + 49, bx + 22, by + 57, stroke=INK, sw=0.4)
    svg.line(bx + 4, by + 57, bx + 40, by + 57, stroke=INK, sw=0.6)
    for i, lab in enumerate(["L", "T", "AC", "CH", "PU"]):
        xx = bx + 4 + i * 9
        svg.line(xx, by + 57, xx, by + 65, stroke=INK, sw=0.35)
        svg.text(xx, by + 69, lab, size=1.4, anchor="middle", family=MONO,
                 weight=700, fill=ACCENT if lab == "AC" else DIM)
    svg.text(x, dy + 92, "AC: 4 circuitos dedicados 220 V; condensadoras na área técnica.",
             size=1.35, fill=DIM)

    # notes
    ny = 390
    svg.text(x, ny, "NOTAS DE EXECUÇÃO", size=2.3, weight=700, ls=0.3)
    notes = [
        "1. A infraestrutura de AC deve ser executada antes do forro:",
        "   eletroduto, linha frigorígena, dreno e sleeve de 70 mm.",
        "2. Cada evaporadora tem circuito dedicado 220 V, DR e",
        "   disjuntor; a condensadora é alimentada pela evaporadora.",
        "3. A linha frigorígena sobe para o forro e corre até a área",
        "   técnica nos fundos; não cortar parede estrutural na horizontal.",
        "4. Dreno com caimento mínimo de 1% e sifão; nunca deixar",
        "   pingar na parede ou no piso.",
        "5. Condensadoras em local ventilado, com 30 cm de folga,",
        "   longe de janelas e com acesso para manutenção.",
        "6. Prever aterramento, DPS e DR; conferir carga total.",
        "7. Projeto elétrico executivo e instalação por profissional",
        "   habilitado, com ART e teste de continuidade.",
    ]
    yy = ny + 8
    for line in notes:
        svg.text(x, yy, line, size=1.45, fill=DIM)
        yy += 4.2

    title_block(svg, 232, 486, 176, 94, "06/08",
                "Elétrica e climatização — previsão", "1:50",
                area="AC EM SALA + 3 QUARTOS • INFRA COMPLETA",
                extra="CARGAS E CIRCUITOS INDICATIVOS • PROJETO EXECUTIVO OBRIGATÓRIO")
    svg.save(os.path.join(OUT, "planta-eletrica.svg"))
    print("ok planta-eletrica.svg")


WATER = "#2f6f7a"
HOT = "#b4552d"
SEWER = "#7a5a3e"
RAIN = "#4a7fa5"
ACD = "#7b5ea7"
GAS = "#b58b2a"


def prancha_hidraulica():
    svg = SVG(420, 594)
    p = Plan(svg, scale=20, ox=20, oy=20, xmin=-1.4, ymax=12.9)
    gp.draw_room_fills(p)
    gp.draw_walls(p)

    # água fria
    p.circle_m(1.6, 9.8, 0.52, fill="#e3eef0", stroke=WATER, sw=0.5)
    p.text_m(1.6, 9.8, "1.000 L", size=1.4, anchor="middle", weight=700,
             family=MONO, fill=WATER)
    p.text_m(1.6, 9.0, "CAIXA D'ÁGUA", size=1.2, anchor="middle", fill=WATER,
             halo=True)
    # solar térmico (previsão)
    p.rect_m(2.4, 9.4, 0.9, 0.6, fill="none", stroke=HOT, sw=0.35, dash="1.0 0.7")
    p.text_m(2.85, 9.7, "SOLAR", size=1.1, anchor="middle", fill=HOT,
             weight=700, family=MONO)
    # linhas de água fria
    for pts in [
        [(1.6, 9.8), (3.2, 9.2), (3.2, 8.1), (2.9, 8.1), (2.9, 7.7)],
        [(3.2, 9.2), (3.2, 7.2), (4.6, 7.2), (4.6, 7.0)],
        [(3.2, 9.2), (1.1, 9.2), (1.1, 8.8)],
        [(3.2, 9.2), (3.2, 10.4), (0.4, 10.4)],
    ]:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            p.line_m(x1, y1, x2, y2, stroke=WATER, sw=0.55)
    p.circle_m(2.9, 7.7, 0.10, fill=WATER)
    p.circle_m(4.6, 7.0, 0.10, fill=WATER)
    p.circle_m(1.1, 8.8, 0.10, fill=WATER)
    p.circle_m(0.4, 10.4, 0.10, fill=WATER)
    p.text_m(0.8, 10.55, "TORNEIRA EXT.", size=1.0, fill=WATER, family=MONO,
             halo=True)

    # água quente
    for pts in [
        [(2.85, 9.4), (3.2, 9.2), (3.2, 7.2), (4.6, 7.2), (4.6, 7.0)],
        [(3.2, 8.1), (2.9, 8.1), (2.9, 7.7)],
    ]:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            p.line_m(x1, y1, x2, y2, stroke=HOT, sw=0.45, dash="1.4 0.9")
    p.text_m(3.35, 8.35, "AQ", size=1.0, fill=HOT, family=MONO, halo=True)

    # esgoto
    sewage = [
        [(6.11, 6.35), (5.0, 6.35), (4.3, 8.5), (4.0, 11.5)],
        [(7.70, 6.80), (6.4, 6.80), (6.4, 6.35)],
        [(5.60, 8.05), (5.0, 8.05), (5.0, 6.35)],
        [(0.5, 6.7), (0.3, 6.7), (0.3, 11.5), (2.0, 11.5)],
        [(0.6, 8.9), (0.3, 8.9), (0.3, 11.5)],
        [(1.5, 10.5), (1.5, 11.5)],
        [(6.0, 7.9), (6.0, 8.2), (6.0, 8.6)],
        [(7.6, 7.8), (7.6, 8.2), (6.0, 8.2)],
    ]
    for pts in sewage:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            p.line_m(x1, y1, x2, y2, stroke=SEWER, sw=0.55)
    for x, y in [(0.5, 11.5), (1.5, 11.5), (4.0, 11.5)]:
        p.circle_m(x, y, 0.26, fill="#f0e6d6", stroke=SEWER, sw=0.4)
        p.text_m(x, y, "CI" if x == 4.0 else "C", size=1.0, anchor="middle",
                 fill=SEWER, weight=700, family=MONO)
    p.text_m(2.0, 11.1, "GORDURA", size=0.95, anchor="middle", fill=SEWER,
             family=MONO, halo=True)
    p.text_m(0.55, 11.1, "SABÃO", size=0.95, anchor="middle", fill=SEWER,
             family=MONO, halo=True)
    p.text_m(4.0, 11.1, "INSPEÇÃO", size=0.95, anchor="middle", fill=SEWER,
             family=MONO, halo=True)
    p.text_m(4.3, 10.2, "→ FOSSA / FILTRO (IMPLANTAÇÃO)", size=1.05, fill=SEWER,
             family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(4.3):.3f} {p.Y(10.2):.3f})")

    # dreno de AC
    for y in (0.8, 3.7, 8.9):
        p.line_m(8.05, y, 8.75, y, stroke=ACD, sw=0.45, dash="1.0 0.7")
    p.line_m(8.75, 0.8, 8.75, 11.4, stroke=ACD, sw=0.45, dash="1.0 0.7")
    p.circle_m(8.75, 11.6, 0.22, fill="#eee6f4", stroke=ACD, sw=0.4)
    p.text_m(8.75, 11.6, "CD", size=0.95, anchor="middle", fill=ACD, weight=700,
             family=MONO)
    p.text_m(8.45, 6.5, "DRENO AC 25 mm — 1%", size=1.0, fill=ACD, family=MONO,
             halo=True,
             transform=f"rotate(-90 {p.X(8.45):.3f} {p.Y(6.5):.3f})")
    p.text_m(8.96, 11.35, "CAIXA DE CONDENSADO", size=0.95, fill=ACD,
             family=MONO, halo=True)

    # gás
    p.rect_m(4.95, 11.2, 0.35, 0.35, fill="none", stroke=GAS, sw=0.35, dash="0.9 0.6")
    p.text_m(5.12, 11.75, "GÁS", size=1.05, anchor="middle", fill=GAS,
             weight=700, family=MONO, halo=True)
    for pts in [[(5.12, 11.2), (5.12, 10.4), (3.2, 10.4), (3.2, 8.1), (2.6, 8.1), (2.6, 7.95)]]:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            p.line_m(x1, y1, x2, y2, stroke=GAS, sw=0.4, dash="1.2 0.8")

    # pluvial (condutores)
    for x, y in [(0.1, 0.1), (8.3, 0.1), (0.1, 11.1), (8.3, 11.1)]:
        p.circle_m(x, y, 0.16, fill="#dce8ef", stroke=RAIN, sw=0.4)
    p.text_m(0.35, 10.85, "PLUVIAL → CISTERNA", size=1.0, fill=RAIN,
             family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(0.35):.3f} {p.Y(10.85):.3f})")

    # labels
    label_pos = {
        "sala": (2.50, 2.75), "cozinha": (2.6, 6.6),
        "lavanderia": (2.55, 8.75), "circulacao": (4.03, 8.0),
        "q1": (6.8, 1.4), "q2": (6.8, 4.6), "banho": (6.9, 7.2),
        "q3": (6.8, 10.0),
    }
    for r in gp.ROOMS:
        lx, ly = label_pos.get(r["id"], r["label"])
        p.text_m(lx, ly, r["name"], size=2.0 if r["id"] != "hall" else 1.6,
                 anchor="middle", weight=700, ls=0.22, halo=True)

    # right column
    x, y, w = 262, 28, 138
    svg.text(x, y, "QUADRO DE PONTOS", size=2.3, weight=700, ls=0.3)
    rows = [
        ("Água fria", "cozinha, banho, lavanderia, torneira externa"),
        ("Água quente", "cozinha e banho (solar + backup)"),
        ("Esgoto", "vaso, lavatório, box, banheira, pia, tanque, máquina"),
        ("Pluvial", "4 condutores → cisterna 5.000 L"),
        ("AC", "4 drenos 25 mm → caixa de condensado"),
        ("Gás", "fogão; abrigo ventilado na varanda"),
    ]
    yy = y + 7
    for k, v in rows:
        svg.text(x, yy, k, size=1.6, weight=700, fill=ACCENT)
        svg.text(x + 24, yy, v, size=1.55, fill=DIM)
        yy += 6.5
    svg.line(x, yy - 2.5, x + w, yy - 2.5, stroke=LINE, sw=0.25)

    svg.text(x, 88, "MATERIAIS", size=2.3, weight=700, ls=0.3)
    mats = [
        ("Água fria", "PVC soldável 25/32 mm ou PEX"),
        ("Água quente", "PPR / PEX com isolamento"),
        ("Esgoto", "PVC 40/50/100 mm, caimento 2%"),
        ("Pluvial", "PVC 100 mm; calha galvanizada"),
        ("Gás", "tubo de cobre ou aço, abrigo ventilado"),
        ("Reserva", "cisterna 5.000 L + filtro + bomba"),
    ]
    yy = 96
    for k, v in mats:
        svg.text(x, yy, k, size=1.55, weight=700, fill=DIM)
        svg.text(x + 27, yy, v, size=1.55, fill=DIM)
        yy += 5.4
    svg.line(x, yy - 2.3, x + w, yy - 2.3, stroke=LINE, sw=0.25)

    svg.text(x, 140, "DETALHE — DRENO DE AR-CONDICIONADO", size=2.3, weight=700,
             ls=0.3)
    # detalhe simples
    dx, dy = x + 8, 150
    svg.rect(dx, dy, 8, 30, fill="#e9e3d7", stroke=INK, sw=0.3)
    svg.rect(dx - 14, dy + 6, 14, 12, fill=PAPER, stroke=ACCENT, sw=0.35, dash="0.9 0.7")
    svg.line(dx - 14, dy + 12, dx, dy + 18, stroke=ACD, sw=0.6)
    svg.circle(dx - 7, dy + 10, 2.8, fill="none", stroke=ACD, sw=0.3)
    svg.text(dx + 11, dy + 4, "evaporadora", size=1.3, fill=DIM)
    svg.text(dx + 11, dy + 18, "dreno 25 mm", size=1.3, fill=ACD)
    svg.text(dx + 11, dy + 22, "caimento 1%", size=1.3, fill=DIM)
    svg.text(dx + 11, dy + 26, "sleeve 70 mm", size=1.3, fill=DIM)
    svg.text(dx + 11, dy + 30, "não pingar na fachada", size=1.3, fill=ACCENT)
    svg.line(dx, dy + 30, dx + 30, dy + 30, stroke=INK, sw=0.3)

    svg.text(x, 205, "NOTAS DE EXECUÇÃO", size=2.3, weight=700, ls=0.3)
    notes = [
        "1. Teste de estanqueidade de 24 h antes de fechar paredes.",
        "2. Não cortar parede estrutural na horizontal: tubos no",
        "   radier, no forro ou em parede de vedação/shaft.",
        "3. Caixa de gordura na cozinha e caixa de sabão na lavanderia.",
        "4. Fossa séptica + filtro anaeróbio + sumidouro (sem rede).",
        "5. Cisterna com filtro, descarte das primeiras chuvas e bomba.",
        "6. Solar térmico com boiler 200 L e backup elétrico.",
        "7. Dreno de AC com sifão, caimento e caixa de condensado.",
        "8. Gás: abrigo ventilado, sem botijão dentro de casa.",
        "9. Registros e caixas de inspeção acessíveis.",
        "10. Projeto executivo e execução por profissional habilitado.",
    ]
    yy = 213
    for line in notes:
        svg.text(x, yy, line, size=1.45, fill=DIM)
        yy += 4.5

    # legenda de linhas
    ly = 268
    svg.text(x, ly, "LEGENDA", size=2.3, weight=700, ls=0.3)
    legs = [
        (WATER, "Água fria", "solid"),
        (HOT, "Água quente", "dash"),
        (SEWER, "Esgoto", "solid"),
        (RAIN, "Pluvial", "dash"),
        (ACD, "Dreno de AC", "dash"),
        (GAS, "Gás", "dash"),
    ]
    yy = ly + 8
    for color, label, kind in legs:
        svg.line(x, yy, x + 10, yy, stroke=color, sw=0.7,
                 dash="1.4 0.9" if kind == "dash" else None)
        svg.text(x + 14, yy, label, size=1.6, fill=DIM)
        yy += 5.6

    title_block(svg, 232, 486, 176, 94, "07/08",
                "Hidráulica, sanitário e climatização", "1:50",
                area="ÁGUA FRIA / QUENTE • ESGOTO • PLUVIAL • AC • GÁS",
                extra="CISTERNA 5.000 L • FOSSA + FILTRO • DRENO DE AC")
    svg.save(os.path.join(OUT, "planta-hidraulica.svg"))
    print("ok planta-hidraulica.svg")


def detail_frame(svg, x, y, w, h, num, title, scale="1:10"):
    svg.rect(x, y, w, h, fill="none", stroke=INK, sw=0.5)
    svg.line(x, y + 12, x + w, y + 12, stroke=INK, sw=0.3)
    svg.text(x + 5, y + 6.2, num, size=4.2, fill=ACCENT, weight=700, family=MONO)
    svg.text(x + 14, y + 6.0, title.upper(), size=2.1, weight=700, ls=0.3)
    svg.text(x + w - 5, y + 6.0, scale, size=1.6, anchor="end", fill=DIM,
             family=MONO)


def prancha_detalhes():
    svg = SVG(420, 594)
    soil = svg.pattern("hatch", "#c9b9a5", 3.0)
    conc = svg.pattern("dots", "#a79f92", 2.8)

    # ---------------------------------------------------------- 1. radier
    x, y, w, h = 20, 20, 190, 210
    detail_frame(svg, x, y, w, h, "1", "Radier + impermeabilização", "1:10")
    sec = Sec(svg, scale=100, ox=x + 15, oy=y + 28, xmin=-0.15, zmax=1.05)
    sec.rect_m(-0.15, -0.55, 1.55, 0.30, fill=soil, stroke="none")
    sec.line_m(-0.15, -0.25, 1.4, -0.25, stroke=INK, sw=0.3)
    sec.rect_m(0, -0.25, 1.2, 0.10, fill="#d8cbb6", stroke=INK, sw=0.25)
    sec.rect_m(0, -0.15, 1.2, 0.02, fill="#c9bda9", stroke=INK, sw=0.2)
    sec.rect_m(0, -0.13, 1.2, 0.13, fill=conc, stroke=INK, sw=0.3)
    sec.rect_m(0, -0.45, 0.20, 0.32, fill=conc, stroke=INK, sw=0.3)
    sec.line_m(0.05, -0.06, 1.15, -0.06, stroke="#7d7469", sw=0.25, dash="1.0 0.7")
    sec.line_m(0.8, 0.0, 1.2, 0.0, stroke=ACCENT, sw=0.9)
    sec.rect_m(0.55, -0.14, 0.06, 0.16, fill="#f7f2e7", stroke=INK, sw=0.25)
    sec.text_m(0.60, 0.10, "sleeve", size=1.3, fill=DIM, family=MONO, halo=True)
    # camadas com chamadas
    layers = [
        (-0.36, "solo compactado", "#d8c9b4"),
        (-0.20, "brita 10 cm", "#c9bda9"),
        (-0.14, "lona 200 µm", "#b9ada0"),
        (-0.06, "radier 12 cm / tela Q-138", "#cfc6b8"),
        (0.02, "piso polido", "#e9e3d7"),
    ]
    lx = x + 135
    ly = y + 18
    for lz, label, col in layers:
        svg.rect(lx, ly - 2, 6, 3.2, fill=col, stroke=INK, sw=0.2)
        svg.text(lx + 8, ly, label, size=1.25, fill=DIM)
        ly += 5.2
    svg.text(lx, ly + 1, "manta / impermeab. nas áreas molhadas", size=1.2,
             fill=ACCENT)
    # cotas
    for z, lab in [(-0.45, "0,30"), (-0.25, "0,10"), (-0.12, "0,12")]:
        sec.line_m(-0.35, z, -0.20, z, stroke=DIM, sw=0.2)
        sec.text_m(-0.40, z, lab, size=1.15, anchor="end", fill=DIM, family=MONO)
    notes = [
        "Radier = fundação + contrapiso. Concreto 25 MPa, cura 7 dias.",
        "Impermeabilizar banho, cozinha e lavanderia antes do piso.",
        "Juntas de retração a cada 3 m; piso polido após 28 dias.",
    ]
    yy = y + 145
    for line in notes:
        svg.text(x + 8, yy, line, size=1.3, fill=DIM)
        yy += 4.0

    # ------------------------------------------------- 2. janela + AC
    x, y = 210, 20
    detail_frame(svg, x, y, w, h, "2", "Janela + infra de ar-condicionado", "1:10")
    sec = Sec(svg, scale=72, ox=x + 22, oy=y + 26, xmin=-0.15, zmax=2.55)
    # parede em elevação
    sec.rect_m(0, 0, 1.80, 2.55, fill="#e9e3d7", stroke=INK, sw=0.35)
    block_texture(sec, 0, 0, 1.80, 2.55, step=0.20)
    # janela
    glass_panel(sec, 0.30, 0.90, 1.20, 1.40, mullions=2)
    sec.rect_m(0.25, 0.85, 1.30, 0.05, fill="#cfc2ad", stroke=INK, sw=0.25)
    sec.rect_m(0.25, 2.30, 1.30, 0.05, fill="#cfc2ad", stroke=INK, sw=0.25)
    # evaporadora acima da janela
    sec.rect_m(0.45, 2.40, 0.90, 0.28, fill="none", stroke=ACCENT, sw=0.4, dash="0.9 0.7")
    sec.text_m(0.90, 2.54, "AC 9k", size=1.3, anchor="middle", fill=ACCENT,
               weight=700, family=MONO)
    # sleeve / linha / dreno
    sec.circle_m(1.62, 2.20, 0.10, fill=PAPER, stroke=ACCENT, sw=0.4)
    sec.line_m(1.35, 2.48, 1.62, 2.48, stroke=ACCENT, sw=0.4, dash="0.9 0.6")
    sec.line_m(1.62, 2.48, 1.62, 2.20, stroke=ACCENT, sw=0.4, dash="0.9 0.6")
    sec.line_m(1.35, 2.36, 1.62, 2.36, stroke=ACCENT, sw=0.3, dash="0.9 0.6")
    sec.line_m(1.62, 2.20, 1.62, 1.55, stroke=ACCENT, sw=0.4, dash="0.9 0.6")
    sec.text_m(1.68, 2.05, "sleeve 70", size=1.2, fill=ACCENT, family=MONO)
    sec.text_m(1.68, 1.82, "linha 1/4+3/8", size=1.2, fill=ACCENT, family=MONO)
    sec.text_m(1.68, 1.62, "dreno 25", size=1.2, fill=ACCENT, family=MONO)
    # eletroduto
    sec.line_m(0.45, 2.40, 0.25, 2.40, stroke="#2f6f7a", sw=0.4, dash="0.9 0.6")
    sec.text_m(0.05, 2.30, "eletroduto", size=1.15, fill="#2f6f7a", family=MONO)
    # cotas
    for z, lab in [(0.90, "0,90"), (2.30, "2,30"), (2.55, "2,55")]:
        sec.line_m(-0.08, z, -0.01, z, stroke=DIM, sw=0.2)
        sec.text_m(-0.12, z, lab, size=1.15, anchor="end", fill=DIM, family=MONO)
    # seção horizontal do sleeve (canto)
    sx, sz = 1.35, 0.55
    sec.rect_m(sx, sz, 0.14, 0.55, fill="#e9e3d7", stroke=INK, sw=0.3)
    sec.rect_m(sx - 0.02, sz + 0.22, 0.18, 0.10, fill=PAPER, stroke=ACCENT, sw=0.35)
    sec.text_m(sx + 0.20, sz + 0.27, "corte do sleeve", size=1.1, fill=ACCENT,
               family=MONO)
    notes = [
        "Sleeve de 70 mm com caimento para fora; selar com espuma",
        "e silicone. Dreno 25 mm independente, com sifão.",
        "Evaporadora acima da janela, a 2,45 m; circuito 220 V",
        "dedicado, DR e disjuntor 16 A. Não cortar a cinta.",
    ]
    yy = y + 160
    for line in notes:
        svg.text(x + 8, yy, line, size=1.3, fill=DIM)
        yy += 4.0

    # ------------------------------------------------------- 3. banheiro
    x, y = 20, 240
    detail_frame(svg, x, y, w, h, "3", "Banheiro + impermeabilização", "1:25")
    pp = Plan(svg, scale=40, ox=x + 20, oy=y + 30, xmin=-0.05, ymax=2.58)
    # piso e paredes 3,64 x 2,50
    pp.rect_m(0, 0, 3.64, 2.50, fill="#eef0ea", stroke=INK, sw=0.4)
    for xx, yy2, ww, hh in [(0, 0, 3.64, 0.14), (0, 2.36, 3.64, 0.14),
                            (0, 0, 0.14, 2.50), (3.50, 0, 0.14, 2.50)]:
        pp.rect_m(xx, yy2, ww, hh, fill=WALL, stroke=WALL, sw=0.1)
    # banheira 1,75 x 0,80
    pp.rect_m(1.55, 1.55, 1.75, 0.80, fill="#f7f2e7", stroke=LINE, sw=0.35)
    pp.rect_m(1.60, 1.60, 1.65, 0.70, fill="none", stroke=GLASS, sw=0.22)
    # box 1,20 x 1,20
    pp.rect_m(2.30, 0.20, 1.20, 1.20, fill="none", stroke=GLASS, sw=0.5)
    pp.line_m(2.30, 0.20, 3.50, 1.40, stroke=GLASS, sw=0.2, dash="0.8 0.6")
    # vaso
    pp.rect_m(1.82, 0.20, 0.42, 0.60, fill="#f7f2e7", stroke=LINE, sw=0.3)
    pp.circle_m(2.03, 0.38, 0.14, fill="none", stroke=LINE, sw=0.25)
    # bancada dupla
    pp.rect_m(0.20, 0.15, 1.55, 0.45, fill="#f7f2e7", stroke=LINE, sw=0.3)
    pp.circle_m(0.55, 0.37, 0.13, fill="none", stroke=GLASS, sw=0.25)
    pp.circle_m(1.30, 0.37, 0.13, fill="none", stroke=GLASS, sw=0.25)
    # porta e janela alta
    pp.rect_m(0.0, 1.00, 0.14, 0.90, fill=PAPER, stroke=INK, sw=0.25)
    pp.line_m(0.14, 1.00, 0.90, 1.45, stroke=DIM, sw=0.35)
    pp.line_m(0.14, 1.90, 0.90, 1.90, stroke=DIM, sw=0.2, dash="0.8 0.6")
    pp.rect_m(3.50, 1.55, 0.14, 0.70, fill=GLASS, stroke=INK, sw=0.22)
    # caimento
    for sx, sy in [(0.9, 0.9), (1.5, 0.8), (2.0, 0.7)]:
        pp.line_m(sx, sy, 3.20, 0.45, stroke=RAIN, sw=0.2)
    pp.text_m(2.10, 1.15, "1%", size=1.3, fill=RAIN, family=MONO, halo=True)
    pp.text_m(2.42, 1.95, "BANHEIRA 1,75 x 0,80", size=1.05, anchor="middle",
              fill=DIM, family=MONO, halo=True)
    pp.text_m(2.90, 1.05, "BOX", size=1.2, anchor="middle", fill=GLASS,
              weight=700, halo=True)
    pp.text_m(2.03, 0.86, "VASO", size=1.05, anchor="middle", fill=DIM,
              family=MONO, halo=True)
    pp.text_m(0.98, 0.68, "BANCADA DUPLA", size=1.0, anchor="middle", fill=DIM,
              family=MONO, halo=True)
    pp.text_m(3.25, 2.05, "JANELA", size=1.0, anchor="end", fill=GLASS,
              family=MONO, halo=True)
    pp.text_m(0.55, 1.75, "PORTA", size=1.0, fill=DIM, family=MONO, halo=True)
    notes = [
        "Impermeabilização: piso inteiro, 1,80 m no box e 30 cm",
        "atrás da bancada. Teste de lâmina de água por 72 h.",
        "Porcelanato antiderrapante, ralo sifonado, caimento 1%.",
        "Banheira com dreno e transbordador; box de vidro laminado.",
    ]
    yy = y + 158
    for line in notes:
        svg.text(x + 8, yy, line, size=1.25, fill=DIM)
        yy += 4.0

    # --------------------------------------------------------- 4. beiral
    x, y = 210, 240
    detail_frame(svg, x, y, w, h, "4", "Beiral, calha e ventilação", "1:20")
    sec = Sec(svg, scale=85, ox=x + 10, oy=y + 26, xmin=-1.2, zmax=2.0)
    sec.rect_m(0, 0, 0.14, 1.80, fill="#e9e3d7", stroke=INK, sw=0.3)
    block_texture(sec, 0, 0, 0.14, 1.80, step=0.20)
    sec.poly_m([(-1.1, 1.55), (0.14, 1.80), (0.14, 1.98), (-1.1, 1.73)],
               fill="#cfc2ad", stroke=INK, sw=0.3)
    sec.line_m(-1.1, 1.55, -1.1, 1.73, stroke=ACCENT, sw=0.6)
    sec.circle_m(-1.1, 1.48, 0.08, fill=GLASS, stroke=INK, sw=0.2)
    sec.line_m(-1.1, 1.48, -1.1, 0.55, stroke=GLASS, sw=0.6)
    sec.line_m(-1.1, 1.38, 0.14, 1.62, stroke=INK, sw=0.35)
    sec.line_m(-1.1, 1.30, 0.14, 1.54, stroke=LINE, sw=0.2, dash="1.0 0.7")
    for i in range(10):
        sec.line_m(-0.95 + i * 0.07, 1.38, -0.95 + i * 0.07, 1.55, stroke=DIM, sw=0.2)
    sec.text_m(-0.75, 1.20, "tela antivoo", size=1.2, fill=DIM, family=MONO)
    sec.rect_m(0, 1.55, 0.14, 0.12, fill=conc, stroke=INK, sw=0.25)
    sec.text_m(0.22, 1.62, "cinta", size=1.15, fill=DIM, family=MONO)
    sec.rect_m(-0.45, 1.62, 0.10, 0.06, fill=INK)
    sec.text_m(-0.40, 1.72, "terça", size=1.15, fill=DIM, family=MONO)
    sec.text_m(-1.05, 1.86, "calha 25", size=1.15, fill=GLASS, family=MONO)
    sec.text_m(-0.95, 0.95, "forro + lã PET", size=1.15, fill=DIM, family=MONO,
               transform=f"rotate(-90 {sec.X(-0.95):.3f} {sec.Z(0.95):.3f})")
    notes = [
        "Beiral de 1,20 m protege a parede da chuva.",
        "Calha 25 cm + condutor 100 mm; tela antivoo.",
        "Forro com lã de PET e câmara ventilada.",
        "Nunca fechar o beiral: a ventilação evita mofo.",
    ]
    yy = y + 166
    for line in notes:
        svg.text(x + 8, yy, line, size=1.3, fill=DIM)
        yy += 4.0

    # notas gerais
    svg.text(20, 468, "NOTAS GERAIS DOS DETALHES", size=2.3, weight=700, ls=0.3)
    general = [
        "Detalhes de anteprojeto para orientar a execução de qualidade.",
        "O projeto executivo define armaduras, fixações, impermeabilizantes e espessuras.",
        "Toda alteração em alvenaria estrutural deve ser aprovada pelo engenheiro.",
    ]
    yy = 478
    for line in general:
        svg.text(20, yy, line, size=1.5, fill=DIM)
        yy += 5.0

    title_block(svg, 232, 486, 176, 94, "08/08", "Detalhes construtivos",
                "1:10 / 1:20", area="RADIER • JANELA + AC • BANHO • BEIRAL",
                extra="DETALHES-CHAVE PARA OBRA DURÁVEL E ECONÔMICA")
    svg.save(os.path.join(OUT, "detalhes.svg"))
    print("ok detalhes.svg")


def prancha_cobertura():
    svg = SVG(420, 594)
    p = Plan(svg, scale=20, ox=20, oy=20, xmin=-1.4, ymax=13.0)

    # duas águas
    p.poly_m([(-1.2, -2.2), (4.2, -2.2), (4.2, 12.7), (-1.2, 12.7)],
             fill=ROOF, stroke=INK, sw=0.3)
    p.poly_m([(4.2, -2.2), (9.6, -2.2), (9.6, 12.7), (4.2, 12.7)],
             fill=ROOF2, stroke=INK, sw=0.3)
    # carport (telheiro independente)
    p.poly_m([(5.2, -5.0), (8.2, -5.0), (8.2, -2.2), (5.2, -2.2)],
             fill=ROOF3, stroke=INK, sw=0.3)
    # cumeeira
    p.line_m(4.2, -2.2, 4.2, 12.7, stroke=ACCENT, sw=1.1)
    # linhas de água / setas
    for y in (0.2, 3.5, 6.8, 10.1):
        arrow(svg, p.X(4.2), p.Y(y), p.X(-0.9), p.Y(y), color=DIM, sw=0.55, head=3.0)
        arrow(svg, p.X(4.2), p.Y(y), p.X(9.3), p.Y(y), color=DIM, sw=0.55, head=3.0)
    # estrutura: tesouras e terças
    for y in (-2.2, 0.0, 3.7, 7.5, 11.2, 12.7):
        p.line_m(-1.2, y, 9.6, y, stroke=LINE, sw=0.3, dash="2.0 1.2")
    for x in (-0.6, 0.0, 0.6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.2, 4.8, 5.4, 6.0, 6.6, 7.2, 7.8, 8.4, 9.0, 9.6):
        p.line_m(x, -2.2, x, 12.7, stroke=LINE, sw=0.18, opacity=0.55)
    # calhas
    p.line_m(-1.14, -2.2, -1.14, 12.7, stroke=GLASS, sw=0.9)
    p.line_m(9.54, -2.2, 9.54, 12.7, stroke=GLASS, sw=0.9)
    p.text_m(-1.05, 5.6, "CALHA", size=1.55, fill=GLASS, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(-1.05):.3f} {p.Y(5.6):.3f})")
    p.text_m(9.45, 5.6, "CALHA", size=1.55, fill=GLASS, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(9.45):.3f} {p.Y(5.6):.3f})")
    # condutores
    for x, y in [(-1.2, -2.2), (9.6, -2.2), (-1.2, 12.7), (9.6, 12.7),
                 (-1.2, 5.6), (9.6, 5.6)]:
        p.circle_m(x, y, 0.11, fill=GLASS, stroke=INK, sw=0.2)
    # clarabóia
    p.rect_m(3.45, 5.2, 0.60, 0.80, fill="#f7f2e7", stroke=ACCENT, sw=0.45)
    p.line_m(3.45, 5.2, 4.05, 6.0, stroke=ACCENT, sw=0.25)
    p.line_m(3.45, 6.0, 4.05, 5.2, stroke=ACCENT, sw=0.25)
    p.text_m(4.15, 5.45, "CLARABÓIA", size=1.5, fill=ACCENT, weight=700, halo=True)
    p.text_m(4.15, 5.85, "0,60 × 0,80", size=1.35, fill=ACCENT, family=MONO, halo=True)
    # clarabóia sobre o pátio de entrada
    p.rect_m(3.35, 0.5, 0.80, 1.0, fill="#f7f2e7", stroke=ACCENT, sw=0.45)
    p.line_m(3.35, 0.5, 4.15, 1.5, stroke=ACCENT, sw=0.25)
    p.line_m(3.35, 1.5, 4.15, 0.5, stroke=ACCENT, sw=0.25)
    p.text_m(4.30, 0.78, "CLARABÓIA", size=1.35, fill=ACCENT, weight=700, halo=True)
    p.text_m(4.30, 1.08, "PÁTIO 0,80 × 1,00", size=1.2, fill=ACCENT, family=MONO, halo=True)
    # solar (previsão no plano leste)
    solar = [(5.1, 1.2), (6.25, 1.2), (5.1, 3.0), (6.25, 3.0),
             (5.1, 4.8), (6.25, 4.8), (5.1, 6.6), (6.25, 6.6)]
    for sx, sy in solar:
        p.rect_m(sx, sy, 1.05, 1.65, fill="none", stroke=GREEN, sw=0.3, dash="1.2 0.8")
        p.line_m(sx + 0.08, sy + 0.08, sx + 0.97, sy + 1.57, stroke=GREEN, sw=0.18)
        p.line_m(sx + 0.08, sy + 1.57, sx + 0.97, sy + 0.08, stroke=GREEN, sw=0.18)
    p.text_m(7.55, 4.0, "PREVISÃO SOLAR", size=1.55, fill=GREEN, weight=700, halo=True)
    p.text_m(7.55, 4.4, "4 a 6 kWp", size=1.4, fill=GREEN, family=MONO, halo=True)
    # caixa d'água
    p.circle_m(1.6, 9.8, 0.62, fill="#f7f2e7", stroke=INK, sw=0.35)
    p.text_m(1.6, 9.8, "1.000 L", size=1.5, anchor="middle", weight=700, family=MONO)
    p.text_m(1.6, 8.85, "CAIXA D'ÁGUA", size=1.4, anchor="middle", fill=DIM, halo=True)
    # cumeeira ventilada
    p.text_m(4.42, 11.95, "CUMEEIRA VENTILADA", size=1.35, fill=ACCENT,
             weight=700, halo=True,
             transform=f"rotate(-90 {p.X(4.42):.3f} {p.Y(11.95):.3f})")
    # rufos / encontros
    p.text_m(5.3, -2.45, "Rufo / encontro", size=1.25, fill=DIM, family=MONO)
    # cotas
    dim_h(p, -1.2, 4.2, 13.0, "5,40", size=1.9)
    dim_h(p, 4.2, 9.6, 13.0, "5,40", size=1.9)
    dim_h(p, -1.2, 9.6, 12.92, "10,80", size=2.1)
    dim_v(p, -2.2, 12.7, 10.15, "14,90", size=2.1, left=0.4)
    dim_v(p, -5.0, -2.2, 10.15, "2,80", size=1.7, left=0.4)
    # textos
    p.text_m(2.0, 6.7, "ÁGUA OESTE", size=2.2, weight=700, fill=DIM, halo=True)
    p.text_m(2.0, 6.25, "25%", size=1.9, fill=DIM, family=MONO, halo=True)
    p.text_m(7.2, 8.9, "ÁGUA LESTE", size=2.2, weight=700, fill=DIM, halo=True)
    p.text_m(7.2, 8.45, "25%", size=1.9, fill=DIM, family=MONO, halo=True)
    p.text_m(6.7, -3.6, "TELHEIRO CARPORT", size=1.6, weight=700, fill=DIM, halo=True,
             transform=f"rotate(-90 {p.X(6.7):.3f} {p.Y(-3.6):.3f})")
    p.text_m(6.7, -4.4, "25% → frente", size=1.3, fill=DIM, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(6.7):.3f} {p.Y(-4.4):.3f})")

    # notas / quadro
    svg.text(262, 28, "QUADRO DE COBERTURA", size=2.4, weight=700, ls=0.4)
    rows = [
        ("Área coberta total", "169,32 m²"),
        ("Área do telhado (incl. inclinação)", "≈ 174 m²"),
        ("Estrutura", "aço galvanizado"),
        ("Telha", "metálica termoacústica 30 mm"),
        ("Acabamento", "PVDF — alta durabilidade"),
        ("Inclinação", "25%"),
        ("Beiral frontal", "2,20 m"),
        ("Beirais laterais", "1,20 m"),
        ("Beiral fundos", "1,50 m"),
        ("Calhas", "chapa galv. 25 cm"),
        ("Condutores", "PVC 100 mm"),
        ("Clarabóias", "0,60 × 0,80 + 0,80 × 1,00 m"),
        ("Solar (previsão)", "4 a 6 kWp"),
        ("Reserva de água", "1.000 L + cisterna 5.000 L"),
    ]
    yy = 35
    for k, v in rows:
        svg.text(262, yy, k, size=1.9, fill=DIM)
        svg.text(398, yy, v, size=1.9, anchor="end", family=MONO, weight=700)
        yy += 5.0
    svg.line(262, yy - 2.5, 398, yy - 2.5, stroke=LINE, sw=0.25)

    svg.text(262, 120, "MEMÓRIA DA COBERTURA", size=2.4, weight=700, ls=0.4)
    notes = [
        "Telha metálica sanduíche (aço + núcleo de poliuretano + aço),",
        "face superior com pintura PVDF. Não acumula musgo como a telha",
        "de concreto; a superfície lisa facilita a limpeza e a chuva lava.",
        "A estrutura de aço galvanizado permite vãos maiores, beirais",
        "generosos e alinhamento perfeito — o telhado aparente é parte",
        "da arquitetura, não um esconderijo.",
        "",
        "Ventilação: beirais com tela, cumeeira ventilada e clarabóia",
        "sobre a circulação. O forro com isolamento térmico mantém o",
        "pé direito de 3,20 m fresco no verão.",
        "",
        "Águas pluviais: calhas nas duas águas, condutores nos cantos e",
        "desvio para cisterna de 5.000 L (irrigação e lavagem).",
        "",
        "Solar: o plano leste recebe sol da manhã; o plano oeste, o sol",
        "da tarde. Para máxima geração, avalie painéis no telheiro do",
        "carport ou uma estrutura no quintal voltada para o norte.",
        "",
        "ATENÇÃO: o projeto estrutural da cobertura (vento, fixação,",
        "flechas e contraventamento) deve ser assinado por engenheiro.",
    ]
    yy = 128
    for line in notes:
        if line == "":
            yy += 2.2
            continue
        svg.text(262, yy, line, size=1.8, fill=DIM)
        yy += 4.5

    # legenda
    lx, ly = 262, 292
    svg.text(lx, ly, "LEGENDA", size=2.4, weight=700, ls=0.4)
    items = [
        (ROOF, "Água oeste"),
        (ROOF2, "Água leste"),
        (ROOF3, "Telheiro do carport"),
        ("ridge", "Cumeeira / linha de água"),
        ("gutter", "Calha e condutor"),
        ("solar", "Previsão solar"),
    ]
    yy = ly + 7
    for kind, label in items:
        if kind == "ridge":
            svg.line(lx, yy, lx + 7, yy, stroke=ACCENT, sw=1.1)
        elif kind == "gutter":
            svg.circle(lx + 3.5, yy, 1.1, fill=GLASS, stroke=INK, sw=0.2)
        elif kind == "solar":
            svg.rect(lx, yy - 1.3, 7, 2.6, fill="none", stroke=GREEN, sw=0.3,
                     dash="1.0 0.8")
        else:
            svg.rect(lx, yy - 1.6, 7, 3.2, fill=kind, stroke="none")
        svg.text(lx + 10, yy, label, size=1.75, fill=DIM)
        yy += 6.0

    # norte / escala
    north_arrow(svg, 215, 401, size=10)
    scale_bar(svg, 20, 405, scale=20, meters=(0, 1, 2, 5))
    roof_eave_detail(svg, 22, 428)

    title_block(svg, 232, 486, 176, 94, "02/08", "Planta de cobertura",
                "1:50", area="ÁREA COBERTA 169,32 m² • INCLINAÇÃO 25%",
                extra="TELHA METÁLICA TERMOACÚSTICA • ESTRUTURA DE AÇO")
    svg.save(os.path.join(OUT, "planta-cobertura.svg"))
    print("ok planta-cobertura.svg")


def prancha_implantacao():
    svg = SVG(420, 594)
    scale = 13.0
    p = Plan(svg, scale=scale, ox=28, oy=28, xmin=-1.0, ymax=25.2)

    # rua e calçada
    p.rect_m(-1.0, -1.4, 14.0, 1.4, fill="#ddd5c7")
    p.line_m(-1.0, 0, 13.0, 0, stroke=INK, sw=0.6)
    p.text_m(6.0, -0.7, "RUA", size=2.2, anchor="middle", weight=700, ls=1.2,
             fill=DIM, halo=True)
    # lote
    p.rect_m(0, 0, 12, 24, fill="#f2eadb", stroke=INK, sw=0.55)
    # jardim / grama
    p.rect_m(0.2, 0.2, 11.6, 23.6, fill="#e7eadb", stroke="none", opacity=0.5)
    # varanda
    p.rect_m(0.6, 3.3, 6.4, 2.2, fill="#e8ddca", stroke=LINE, sw=0.25)
    p.rect_m(10.0, 3.3, 1.4, 2.2, fill="#e8ddca", stroke=LINE, sw=0.25)
    p.rect_m(0.6, 5.5, 1.2, 11.2, fill="#e8ddca", stroke=LINE, sw=0.25)
    p.rect_m(10.2, 5.5, 1.2, 11.2, fill="#e8ddca", stroke=LINE, sw=0.25)
    p.rect_m(0.6, 16.7, 10.8, 1.5, fill="#e8ddca", stroke=LINE, sw=0.25)
    # casa — volume da cobertura
    p.rect_m(1.8, 5.5, 8.4, 11.2, fill=ROOF, stroke=INK, sw=0.55)
    p.line_m(6.0, 5.5, 6.0, 16.7, stroke=ACCENT, sw=0.8)
    for yy in (7.0, 9.8, 12.6, 15.4):
        arrow(svg, p.X(6.0), p.Y(yy), p.X(2.4), p.Y(yy), color=DIM, sw=0.35, head=2.2)
        arrow(svg, p.X(6.0), p.Y(yy), p.X(9.6), p.Y(yy), color=DIM, sw=0.35, head=2.2)
    p.text_m(4.0, 6.2, "CASA", size=2.2, weight=700, ls=0.5, fill=DIM, halo=True)
    p.text_m(4.0, 11.9, "COBERTURA", size=1.5, fill=DIM, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(4.0):.3f} {p.Y(11.9):.3f})")
    p.text_m(2.4, 4.2, "VARANDA", size=1.5, weight=700, fill=DIM, halo=True)
    p.text_m(10.9, 8.2, "VARANDA", size=1.4, weight=700, fill=DIM, halo=True,
             transform=f"rotate(-90 {p.X(10.9):.3f} {p.Y(8.2):.3f})")
    p.text_m(2.4, 17.3, "VARANDA", size=1.5, weight=700, fill=DIM, halo=True)
    # pátio de entrada rebaixado (recorte da fachada)
    p.rect_m(5.0, 5.5, 2.0, 2.0, fill="#e7ddcb", stroke=INK, sw=0.3)
    p.line_m(5.35, 7.5, 6.25, 7.5, stroke=WOOD, sw=0.65)
    p.circle_m(6.55, 6.85, 0.26, fill="#c9d6bd", stroke=GREEN, sw=0.3)
    p.circle_m(6.55, 6.85, 0.04, fill=GREEN)
    p.rect_m(5.15, 6.0, 0.18, 1.15, fill="#f7f2e7", stroke=LINE, sw=0.22)
    p.text_m(6.0, 6.15, "PÁTIO", size=1.35, anchor="middle", fill=ACCENT, weight=700,
             halo=True)
    p.text_m(6.0, 6.45, "2,00 × 2,00", size=1.0, anchor="middle", fill=ACCENT,
             family=MONO, halo=True)
    # carport
    p.rect_m(7.0, 0.5, 3.0, 5.0, fill="#e6dccb", stroke=LINE, sw=0.3)
    p.text_m(8.5, 2.7, "CARPORT", size=1.8, anchor="middle", weight=700,
             fill=DIM, halo=True,
             transform=f"rotate(-90 {p.X(8.5):.3f} {p.Y(2.7):.3f})")
    # portões / muro
    p.line_m(0, 0, 12, 0, stroke=INK, sw=1.4)
    p.line_m(5.20, 0, 6.20, 0, stroke=PAPER, sw=1.8)
    p.line_m(7.0, 0, 10.0, 0, stroke=PAPER, sw=1.8)
    p.rect_m(5.10, -0.18, 1.20, 0.36, fill="none", stroke=INK, sw=0.3)
    p.rect_m(6.88, -0.18, 3.24, 0.36, fill="none", stroke=INK, sw=0.3)
    p.text_m(5.70, -0.55, "PORTÃO SOCIAL", size=1.2, anchor="middle", fill=DIM,
             family=MONO, halo=True)
    p.text_m(8.5, -0.55, "PORTÃO VEICULAR 3,00", size=1.2, anchor="middle",
             fill=DIM, family=MONO, halo=True)
    # muros laterais e fundos
    p.line_m(0, 0, 0, 24, stroke=INK, sw=0.9)
    p.line_m(12, 0, 12, 24, stroke=INK, sw=0.9)
    p.line_m(0, 24, 12, 24, stroke=INK, sw=0.9)
    # caminho de pedestres
    p.rect_m(5.35, 0.3, 1.0, 3.0, fill="#ded3c1", stroke="none")
    p.rect_m(5.35, 3.3, 1.0, 2.2, fill="#d9cdbb", stroke="none")
    # jardim de chuva
    p.poly_m([(0.5, 0.5), (3.0, 0.5), (3.3, 2.9), (0.5, 3.0)],
             fill="#dbe4d2", stroke=GREEN, sw=0.3, dash="1.4 0.9")
    p.text_m(1.75, 1.4, "JARDIM", size=1.35, anchor="middle", fill=GREEN,
             weight=700, halo=True)
    p.text_m(1.75, 1.85, "DE CHUVA", size=1.3, anchor="middle", fill=GREEN,
             weight=700, halo=True)
    # árvores
    for tx, ty, r in [(1.4, 21.6, 1.2), (10.6, 21.8, 1.0), (11.0, 4.3, 0.7)]:
        p.circle_m(tx, ty, r, fill="#c9d6bd", stroke=GREEN, sw=0.3)
        p.circle_m(tx, ty, 0.15, fill=GREEN)
    # cisterna
    p.rect_m(1.2, 18.9, 1.7, 1.5, fill="#d6e0e2", stroke=GLASS, sw=0.35)
    p.text_m(2.05, 19.65, "CISTERNA", size=1.2, anchor="middle", fill=GLASS,
             weight=700, halo=True)
    p.text_m(2.05, 20.1, "5.000 L", size=1.15, anchor="middle", fill=GLASS,
             family=MONO, halo=True)
    # fossa
    p.rect_m(8.4, 18.9, 2.0, 2.6, fill="#e3d9cb", stroke=LINE, sw=0.3)
    p.text_m(9.4, 19.9, "FOSSA +", size=1.2, anchor="middle", weight=700, halo=True)
    p.text_m(9.4, 20.3, "FILTRO", size=1.2, anchor="middle", weight=700, halo=True)
    p.text_m(9.4, 20.7, "SUMIDOURO", size=1.1, anchor="middle", family=MONO, halo=True)
    # varal
    p.line_m(4.3, 17.4, 6.8, 17.4, stroke=DIM, sw=0.25, dash="1.0 0.8")
    p.line_m(4.3, 17.6, 6.8, 17.6, stroke=DIM, sw=0.25, dash="1.0 0.8")
    p.text_m(5.55, 17.0, "VARAL", size=1.15, anchor="middle", fill=DIM, family=MONO)
    # AC: condensadora da sala na varanda oeste
    p.rect_m(0.85, 7.6, 0.38, 0.85, fill="none", stroke=ACCENT, sw=0.35, dash="1.0 0.7")
    # área técnica de climatização nos fundos (3 condensadoras + muxarabi)
    p.rect_m(10.4, 18.4, 1.2, 1.2, fill="#e6dccb", stroke=LINE, sw=0.3)
    for xx in (10.45, 10.80, 11.15):
        p.rect_m(xx, 18.50, 0.32, 0.90, fill="none", stroke=ACCENT, sw=0.35, dash="0.9 0.7")
    for yy in (18.55, 18.85, 19.15, 19.45):
        p.line_m(11.62, yy, 11.62, yy + 0.20, stroke=WOOD, sw=0.5)
    p.text_m(11.0, 19.85, "ÁREA TÉCNICA AC", size=1.15, anchor="middle",
             fill=ACCENT, weight=700, halo=True)
    p.text_m(11.0, 20.20, "3 CONDENSADORAS", size=1.05, anchor="middle",
             fill=ACCENT, family=MONO, halo=True)
    p.line_m(10.2, 16.7, 10.6, 18.4, stroke=ACCENT, sw=0.25, dash="1.0 0.7")
    p.text_m(10.85, 17.7, "LINHA FRIGORÍGENA", size=1.0, fill=ACCENT,
             family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(10.85):.3f} {p.Y(17.7):.3f})")
    # muxarabi de proteção da área técnica
    p.line_m(11.62, 18.35, 11.62, 19.65, stroke=WOOD, sw=0.5)
    p.text_m(11.80, 19.0, "MUXARABI", size=1.0, fill=WOOD, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(11.80):.3f} {p.Y(19.0):.3f})")
    # caixa d'água (sobre laje)
    p.circle_m(3.2, 15.0, 0.55, fill="#f7f2e7", stroke=INK, sw=0.25, dash="0.8 0.7")
    p.text_m(3.2, 15.0, "1.000", size=1.0, anchor="middle", family=MONO)
    # cotas gerais
    dim_h(p, 0, 12, 25.0, "12,00", size=2.2)
    dim_v(p, 0, 24, 12.35, "24,00", size=2.2, left=0.35)
    dim_h(p, 0, 1.8, 4.35, "1,80", size=1.5)
    dim_h(p, 10.2, 12, 4.35, "1,80", size=1.5)
    dim_v(p, 0, 5.5, 12.85, "5,50", size=1.5, left=0.3)
    dim_v(p, 16.7, 24, 12.85, "7,30", size=1.5, left=0.3)
    # norte
    north_arrow(svg, 207, 50, size=9)
    scale_bar(svg, 28, 388, scale=scale, meters=(0, 1, 2, 5))

    # quadro
    x, y, w = 225, 28, 183
    svg.text(x, y, "IMPLANTAÇÃO — LOTE 12 × 24 m", size=2.6, weight=700, ls=0.3)
    svg.text(x, y + 5, "Estudo para terreno plano de 288 m². Ajuste os recuos à legislação local.",
             size=1.7, fill=DIM)
    rows = [
        ("Área do terreno", "288,00 m²"),
        ("Área construída (casa)", "90,08 m²"),
        ("Varanda perimetral", "60,24 m²"),
        ("Pátio de entrada", "4,00 m²"),
        ("Carport", "15,00 m²"),
        ("Área coberta total", "169,32 m²"),
        ("Taxa de ocupação", "32,7%"),
        ("Área livre / jardim", "118,68 m²"),
        ("Recuo frontal (muro → casa)", "5,50 m"),
        ("Recuos laterais (muro → parede)", "1,80 m"),
        ("Recuo de fundos", "7,30 m"),
        ("Frente do lote", "12,00 m"),
        ("Profundidade", "24,00 m"),
    ]
    yy = y + 12
    for k, v in rows:
        svg.text(x, yy, k, size=1.85, fill=DIM)
        svg.text(x + w, yy, v, size=1.85, anchor="end", family=MONO, weight=700)
        yy += 5.0
    svg.line(x, yy - 2.4, x + w, yy - 2.4, stroke=LINE, sw=0.25)

    # checklist
    svg.text(x, yy + 4, "CHECKLIST DE IMPLANTAÇÃO", size=2.4, weight=700, ls=0.4)
    checks = [
        "Recuos, taxa de ocupação e permeabilidade conferidos na prefeitura.",
        "Orientação solar: frente sul; quartos a leste; varanda protege a sala.",
        "Cota do piso 0,30–0,45 m acima da rua; caimento do terreno para a rua.",
        "Cisterna com filtro e descarte das primeiras chuvas.",
        "Fossa séptica + filtro anaeróbio + sumidouro longe do poço.",
        "Condensadores de ar-condicionado em local ventilado e com dreno.",
        "Portão veicular de 3,00 m; portão social de 1,00 m; acesso de materiais.",
        "Árvores a 2 m da fundação; espécies sem raiz agressiva.",
    ]
    yy += 12
    for c in checks:
        svg.text(x, yy, "□", size=2.2, fill=ACCENT)
        svg.text(x + 6, yy, c, size=1.7, fill=DIM)
        yy += 5.0

    # notas
    svg.text(x, 330, "NOTAS", size=2.4, weight=700, ls=0.4)
    notes = [
        "O telhado da casa cobre toda a varanda; o carport tem telheiro",
        "independente, mais baixo, para não competir com a empena frontal.",
        "A varanda de 1,20 m nas laterais é uma faixa de circulação e",
        "proteção; se a legislação exigir recuo maior, reduza para 0,90 m",
        "ou mantenha apenas o beiral. O importante é proteger a parede.",
        "A caixa d'água de 1.000 L fica sobre a lavanderia, com base",
        "estrutural; a cisterna enterrada recebe as águas do telhado.",
        "O muxarabi na varanda leste esconde os condensadores e filtra",
        "o sol da tarde, sem fechar a ventilação.",
    ]
    yy = 338
    for n in notes:
        svg.text(x, yy, n, size=1.7, fill=DIM)
        yy += 4.2

    title_block(svg, 232, 486, 176, 94, "03/08", "Planta de implantação",
                "1:75", area="TERRENO 288,00 m² • OCUPAÇÃO 32,7%",
                extra="LOTE 12,00 × 24,00 m • FRENTE SUL")
    svg.save(os.path.join(OUT, "planta-implantacao.svg"))
    print("ok planta-implantacao.svg")


if __name__ == "__main__":
    prancha_cobertura()
    prancha_implantacao()
    prancha_cortes()
    prancha_fachadas()
    prancha_eletrica()
    prancha_hidraulica()
    prancha_detalhes()
