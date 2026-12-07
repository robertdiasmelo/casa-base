#!/usr/bin/env python3
"""Ilustração editorial da fachada para o herói do site."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from svgkit import SVG, INK, PAPER, DIM, LINE, ACCENT, GLASS, WOOD, GREEN, SERIF, MONO
from pranchas import Sec, glass_panel, block_texture, wood_slats, shrub, carro_rodas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "assets", "svg")


def main():
    svg = SVG(320, 185, bg="#f3ecdf")
    # sol e horizonte
    svg.circle(274, 42, 19, fill="#e7c9a8", stroke="none", opacity=0.65)
    svg.circle(274, 42, 15, fill="#d9a777", stroke="none", opacity=0.85)
    svg.line(0, 168, 320, 168, stroke=LINE, sw=0.4)
    # grade sutil
    for x in range(0, 321, 20):
        svg.line(x, 0, x, 185, stroke="#e4d8c6", sw=0.12)
    for y in range(0, 186, 20):
        svg.line(0, y, 320, y, stroke="#e4d8c6", sw=0.12)

    sec = Sec(svg, scale=26, ox=20, oy=30, xmin=-0.2, zmax=5.0)
    # chão / jardim
    sec.rect_m(-0.2, -0.25, 11.3, 0.25, fill="#dfe4d2", stroke="none")
    sec.line_m(-0.2, -0.02, 11.1, -0.02, stroke=INK, sw=0.4)
    # parede
    sec.rect_m(0, 0, 8.4, 3.2, fill="#ebe5d8", stroke=INK, sw=0.35)
    block_texture(sec, 0, 0, 8.4, 3.2, step=0.20)
    # sala: janela e porta
    glass_panel(sec, 0.40, 0.90, 1.70, 1.40, mullions=2)
    sec.rect_m(2.35, 0.0, 0.90, 2.10, fill=WOOD, stroke=INK, sw=0.3)
    sec.rect_m(2.42, 0.05, 0.76, 1.98, fill="none", stroke="#7a5a3e", sw=0.2)
    # painel de madeira no quarto 1
    wood_slats(sec, 5.35, 0.25, 1.55, 2.55, step=0.14)
    sec.rect_m(5.35, 0.25, 1.55, 2.55, fill="none", stroke=WOOD, sw=0.3)
    # carport
    sec.line_m(5.20, 2.80, 8.20, 2.80, stroke=INK, sw=0.6)
    sec.line_m(5.20, 2.72, 8.20, 2.72, stroke=DIM, sw=0.25)
    for px in (5.20, 8.20):
        sec.rect_m(px - 0.05, 0.0, 0.10, 2.80, fill=WOOD, stroke=INK, sw=0.25)
    # carro
    sec.rect_m(5.65, 0.10, 1.85, 1.20, fill="#f6f1e7", stroke=LINE, sw=0.25, rx=0.25)
    sec.rect_m(5.95, 0.72, 1.20, 0.48, fill="none", stroke=LINE, sw=0.22)
    carro_rodas(sec, 5.95, 7.15, 0.28)
    # piso da varanda
    sec.line_m(-0.2, 0.0, 5.2, 0.0, stroke=INK, sw=0.4)
    # pilares
    for px in (-0.10, 9.50):
        sec.rect_m(px - 0.06, 0.0, 0.12, 3.45, fill="#2c2b29", stroke=INK, sw=0.25)
    # telhado
    sec.poly_m([(-0.20, 3.45), (4.2, 4.80), (9.5, 3.45), (9.5, 3.58),
                (4.2, 4.93), (-0.20, 3.58)], fill="#cfc2ad", stroke=INK, sw=0.3)
    sec.line_m(-0.20, 3.45, 9.5, 3.45, stroke=INK, sw=0.6)
    # tímpano + ripado
    sec.poly_m([(-0.20, 3.45), (4.2, 4.80), (9.5, 3.45)], fill="#ebe5d8",
               stroke="none")
    for i in range(38):
        xx = -0.05 + i * 0.25
        if xx < 4.1:
            ztop = 3.45 + (xx + 0.2) / 4.4 * 1.35
            sec.line_m(xx, 3.47, xx, ztop - 0.04, stroke=WOOD, sw=0.22)
        xx2 = 4.3 + i * 0.25
        if xx2 < 9.4:
            ztop = 4.80 - (xx2 - 4.2) / 5.3 * 1.35
            sec.line_m(xx2, 3.47, xx2, ztop - 0.04, stroke=WOOD, sw=0.22)
    # janela alta
    glass_panel(sec, 2.65, 3.62, 1.10, 0.60, mullions=2)
    # treliça
    sec.line_m(-0.2, 3.45, 4.2, 4.80, stroke="#2c2b29", sw=0.3)
    sec.line_m(4.2, 4.80, 9.5, 3.45, stroke="#2c2b29", sw=0.3)
    sec.line_m(4.2, 3.45, 4.2, 4.80, stroke="#2c2b29", sw=0.25)
    sec.line_m(1.4, 3.45, 4.2, 4.25, stroke="#2c2b29", sw=0.18)
    sec.line_m(7.0, 3.45, 4.2, 4.25, stroke="#2c2b29", sw=0.18)
    # vegetação
    for x, r in [(-0.25, 0.28), (0.55, 0.22), (4.65, 0.26), (9.1, 0.24)]:
        shrub(sec, x, 0.0, r)
    # banco
    sec.rect_m(-0.05, 0.0, 0.42, 0.42, fill=WOOD, stroke=INK, sw=0.2)
    svg.save(os.path.join(OUT, "fachada-hero.svg"))
    print("ok fachada-hero.svg")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    main()
