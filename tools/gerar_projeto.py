#!/usr/bin/env python3
"""Gera as pranchas do anteprojeto Casa Base em SVG.

Uso: python3 tools/gerar_projeto.py
Saída: projeto/*.svg
"""
from __future__ import annotations

import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from svgkit import (  # noqa: E402
    SVG, Plan, arrow, dim_h, dim_v, north_arrow, scale_bar, title_block,
    SANS, SERIF, MONO, INK, PAPER, WALL, ROOM, WET, VERANDA, CARPORT,
    DIM, LINE, ACCENT, GLASS, WOOD, GREEN,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "projeto")

# ---------------------------------------------------------------------------
# Dados do projeto (metros)
# ---------------------------------------------------------------------------
HOUSE_W, HOUSE_D = 8.40, 11.20
WALL_T = 0.14
VER_FRONT, VER_SIDE, VER_BACK = 2.20, 1.20, 1.50
CAR_W, CAR_D = 3.00, 5.00
CAR_X, CAR_Y = 5.20, -5.00
ROOF_XMIN, ROOF_XMAX = -VER_SIDE, HOUSE_W + VER_SIDE
ROOF_YMIN, ROOF_YMAX = -VER_FRONT, HOUSE_D + VER_BACK
LOT_W, LOT_D = 12.0, 24.0

# Pátio de entrada rebaixado no centro da fachada
NOTCH_X1, NOTCH_X2, NOTCH_Y = 3.20, 5.20, 2.00

WALLS = [
    (0.00, 0.00, 3.20, 0.14),      # frente — sala
    (5.20, 0.00, 3.20, 0.14),      # frente — quarto 1
    (0.00, 11.06, 8.40, 0.14),     # fundos
    (0.00, 0.00, 0.14, 11.20),     # esquerda
    (8.26, 0.00, 0.14, 11.20),     # direita
    (0.14, 4.94, 3.30, 0.14),      # sala / cozinha
    (0.14, 8.28, 3.30, 0.14),      # cozinha / lavanderia
    (3.44, 2.00, 0.14, 9.06),      # sala-cozinha / circulação
    (4.48, 2.00, 0.14, 9.06),      # circulação / quartos
    (4.62, 3.04, 3.64, 0.14),      # Q1 / Q2
    (4.62, 5.78, 3.64, 0.14),      # Q2 / banho
    (4.62, 8.42, 3.64, 0.14),      # banho / Q3
    (3.20, 2.00, 2.00, 0.14),      # fundo do pátio
    (3.20, 0.00, 0.14, 2.00),      # lateral do pátio — sala
    (5.06, 0.00, 0.14, 2.00),      # lateral do pátio — Q1
]

# abertura: (parede, x, y, w, h, tipo, subtipo)
OPENINGS = [
    ("notch", 3.55, 2.00, 0.90, 0.14, "door", "swing"),   # porta de entrada
    ("front", 0.40, 0.00, 1.70, 0.14, "window", "low"),
    ("back", 0.60, 11.06, 0.90, 0.14, "door", "swing"),
    ("back", 1.80, 11.06, 1.20, 0.14, "window", "low"),
    ("back", 3.60, 11.06, 0.90, 0.14, "door", "swing"),
    ("back", 5.20, 11.06, 1.60, 0.14, "window", "low"),
    ("left", 0.00, 0.60, 0.14, 1.20, "window", "high"),
    ("left", 0.00, 5.80, 0.14, 1.50, "window", "low"),
    ("left", 0.00, 9.20, 0.14, 1.00, "window", "high"),
    ("right", 8.26, 0.60, 0.14, 1.60, "window", "low"),
    ("right", 8.26, 3.60, 0.14, 1.60, "window", "low"),
    ("right", 8.26, 6.30, 0.14, 1.00, "window", "high"),
    ("right", 8.26, 8.80, 0.14, 1.60, "window", "low"),
    ("A", 1.50, 4.94, 1.60, 0.14, "door", "sliding"),
    ("B", 2.40, 8.28, 0.80, 0.14, "door", "swing"),
    ("C", 3.44, 2.20, 0.14, 1.20, "door", "sliding"),
    ("D1", 4.48, 2.10, 0.14, 0.90, "door", "swing"),
    ("D2", 4.48, 3.80, 0.14, 0.90, "door", "swing"),
    ("D3", 4.48, 6.40, 0.14, 0.90, "door", "swing"),
    ("D4", 4.48, 8.90, 0.14, 0.90, "door", "swing"),
]

ROOMS = [
    dict(id="sala", name="SALA", dims="3,30 × 4,80", area=15.39,
         x=0.14, y=0.14, w=3.30, h=4.80, fill=ROOM, label=(2.50, 2.75)),
    dict(id="cozinha", name="COZINHA", dims="3,30 × 3,20", area=10.56,
         x=0.14, y=5.08, w=3.30, h=3.20, fill=ROOM, label=(1.70, 6.55)),
    dict(id="lavanderia", name="LAVANDERIA", dims="3,30 × 2,64", area=8.71,
         x=0.14, y=8.42, w=3.30, h=2.64, fill=WET, label=(1.70, 9.75)),
    dict(id="circulacao", name="CIRCULAÇÃO", dims="0,90 × 9,06", area=8.33,
         x=3.58, y=2.00, w=0.90, h=9.06, fill=ROOM, label=(4.03, 6.35)),
    dict(id="q1", name="QUARTO 1", dims="3,64 × 2,90", area=9.20,
         x=4.62, y=2.14, w=3.64, h=0.90, fill=ROOM, label=(7.15, 1.30)),
    dict(id="q2", name="QUARTO 2", dims="3,64 × 2,60", area=9.46,
         x=4.62, y=3.18, w=3.64, h=2.60, fill=ROOM, label=(7.15, 4.55)),
    dict(id="banho", name="BANHEIRO", dims="3,64 × 2,50", area=9.10,
         x=4.62, y=5.92, w=3.64, h=2.50, fill=WET, label=(6.00, 7.00)),
    dict(id="q3", name="QUARTO 3", dims="3,64 × 2,50", area=9.10,
         x=4.62, y=8.56, w=3.64, h=2.50, fill=ROOM, label=(7.15, 9.75)),
]


# ---------------------------------------------------------------------------
# Elementos
# ---------------------------------------------------------------------------
def draw_room_fills(p: Plan):
    # varandas
    hatch_v = p.svg.pattern("hatch", "#d9cdb9", 3.4)
    hatch_c = p.svg.pattern("grid", "#d5c8b3", 3.2)
    for x, y, w, h in [
        (-VER_SIDE, -VER_FRONT, 6.40, VER_FRONT),
        (CAR_X + CAR_W, -VER_FRONT, ROOF_XMAX - (CAR_X + CAR_W), VER_FRONT),
        (-VER_SIDE, 0, VER_SIDE, HOUSE_D),
        (HOUSE_W, 0, VER_SIDE, HOUSE_D),
        (-VER_SIDE, HOUSE_D, ROOF_XMAX - ROOF_XMIN, VER_BACK),
    ]:
        p.rect_m(x, y, w, h, fill=hatch_v, opacity=0.55)
    p.rect_m(CAR_X, CAR_Y, CAR_W, CAR_D, fill=hatch_c, opacity=0.55)
    # casa
    p.rect_m(0, 0, HOUSE_W, HOUSE_D, fill=ROOM)
    # áreas molhadas
    for r in ROOMS:
        if r["fill"] == WET:
            p.rect_m(r["x"], r["y"], r["w"], r["h"], fill=WET)
    # pátio de entrada rebaixado (recorte da fachada)
    hatch_e = p.svg.pattern("hatch", "#c9bda9", 2.4)
    p.rect_m(NOTCH_X1, 0, NOTCH_X2 - NOTCH_X1, NOTCH_Y, fill=hatch_e, opacity=0.8)
    # contorno externo da casa e da varanda
    p.rect_m(0, 0, HOUSE_W, HOUSE_D, fill="none", stroke=INK, sw=0.25)
    p.rect_m(ROOF_XMIN, ROOF_YMIN, ROOF_XMAX - ROOF_XMIN,
             ROOF_YMAX - ROOF_YMIN, fill="none", stroke=DIM, sw=0.25, dash="2.4 1.6")
    p.rect_m(CAR_X, CAR_Y, CAR_W, CAR_D, fill="none", stroke=DIM, sw=0.25, dash="2.4 1.6")


def draw_walls(p: Plan):
    for x, y, w, h in WALLS:
        p.rect_m(x, y, w, h, fill=WALL, stroke=WALL, sw=0.15)
    # recortes
    for _, x, y, w, h, kind, sub in OPENINGS:
        p.rect_m(x, y, w, h, fill=PAPER)
    # jambs + símbolos
    for wall, x, y, w, h, kind, sub in OPENINGS:
        horizontal = w > h
        if horizontal:
            p.line_m(x, y, x, y + h, stroke=INK, sw=0.28)
            p.line_m(x + w, y, x + w, y + h, stroke=INK, sw=0.28)
        else:
            p.line_m(x, y, x + w, y, stroke=INK, sw=0.28)
            p.line_m(x, y + h, x + w, y + h, stroke=INK, sw=0.28)

        if kind == "window":
            n = 3
            for i in range(1, n + 1):
                off = h * i / (n + 1) if horizontal else w * i / (n + 1)
                if horizontal:
                    p.line_m(x, y + off, x + w, y + off, stroke=GLASS if i == 2 else DIM,
                             sw=0.38 if i == 2 else 0.25)
                else:
                    p.line_m(x + off, y, x + off, y + h, stroke=GLASS if i == 2 else DIM,
                             sw=0.38 if i == 2 else 0.25)
            # peitoril / linha de folha
            if horizontal:
                p.line_m(x + 0.08, y + h / 2, x + w - 0.08, y + h / 2,
                         stroke=GLASS, sw=0.18, dash="0.8 0.7")
            else:
                p.line_m(x + w / 2, y + 0.08, x + w / 2, y + h - 0.08,
                         stroke=GLASS, sw=0.18, dash="0.8 0.7")
        elif sub == "sliding":
            # duas folhas
            if horizontal:
                p.line_m(x + 0.05, y + h * 0.35, x + w * 0.52, y + h * 0.35,
                         stroke=DIM, sw=0.45)
                p.line_m(x + w * 0.48, y + h * 0.68, x + w - 0.05, y + h * 0.68,
                         stroke=DIM, sw=0.45)
            else:
                p.line_m(x + w * 0.35, y + 0.05, x + w * 0.35, y + h * 0.52,
                         stroke=DIM, sw=0.45)
                p.line_m(x + w * 0.68, y + h * 0.48, x + w * 0.68, y + h - 0.05,
                         stroke=DIM, sw=0.45)
        else:
            draw_swing_door(p, x, y, w, h, horizontal, wall)


def draw_swing_door(p: Plan, x, y, w, h, horizontal, wall):
    """Desenha folha e arco de 90°."""
    d = 0.82
    if horizontal:
        # porta abre para o interior (para cima no desenho => y + h)
        hinge_x = x + 0.04
        hinge_y = y + h
        end_x = hinge_x
        end_y = hinge_y + d
        p.line_m(hinge_x, hinge_y, end_x, end_y, stroke=DIM, sw=0.45)
        p.svg.path(
            f"M {p.X(hinge_x + d):.3f} {p.Y(hinge_y):.3f} "
            f"A {p.sx(d):.3f} {p.sx(d):.3f} 0 0 0 {p.X(hinge_x):.3f} {p.Y(hinge_y + d):.3f}",
            stroke=DIM, sw=0.22, fill="none", dash="1.1 1.0")
    else:
        # porta abre para leste (quarto) ou oeste (corredor), conforme o lado
        if wall.startswith("D"):
            hinge_x = x + w
            hinge_y = y + 0.04
            end_x = hinge_x + d
            end_y = hinge_y
            p.line_m(hinge_x, hinge_y, end_x, end_y, stroke=DIM, sw=0.45)
            p.svg.path(
                f"M {p.X(hinge_x):.3f} {p.Y(hinge_y + d):.3f} "
                f"A {p.sx(d):.3f} {p.sx(d):.3f} 0 0 1 {p.X(hinge_x + d):.3f} {p.Y(hinge_y):.3f}",
                stroke=DIM, sw=0.22, fill="none", dash="1.1 1.0")
        else:
            hinge_x = x
            hinge_y = y + h - 0.04
            end_x = hinge_x - d
            end_y = hinge_y
            p.line_m(hinge_x, hinge_y, end_x, end_y, stroke=DIM, sw=0.45)
            p.svg.path(
                f"M {p.X(hinge_x):.3f} {p.Y(hinge_y - d):.3f} "
                f"A {p.sx(d):.3f} {p.sx(d):.3f} 0 0 0 {p.X(hinge_x - d):.3f} {p.Y(hinge_y):.3f}",
                stroke=DIM, sw=0.22, fill="none", dash="1.1 1.0")


def draw_furniture(p: Plan):
    # ---------------- sala
    p.rect_m(0.28, 1.05, 0.78, 2.10, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.line_m(0.92, 1.05, 0.92, 3.15, stroke=LINE, sw=0.3)
    p.line_m(0.28, 1.55, 0.92, 1.55, stroke=LINE, sw=0.22)
    p.line_m(0.28, 2.10, 0.92, 2.10, stroke=LINE, sw=0.22)
    p.line_m(0.28, 2.65, 0.92, 2.65, stroke=LINE, sw=0.22)
    p.rect_m(1.35, 1.72, 0.95, 0.48, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.rect_m(1.43, 1.79, 0.79, 0.34, fill="none", stroke=LINE, sw=0.18)
    p.line_m(3.39, 2.10, 3.39, 3.50, stroke=INK, sw=0.55)
    p.rect_m(3.28, 2.20, 0.08, 1.20, fill="#fdfaf3", stroke=LINE, sw=0.22)
    p.rect_m(1.55, 3.35, 1.20, 0.80, fill="#fdfaf3", stroke=LINE, sw=0.3)
    for cx, cy in [(1.75, 3.15), (2.55, 3.15), (1.75, 4.23), (2.55, 4.23)]:
        p.rect_m(cx, cy, 0.35, 0.30, fill="#fdfaf3", stroke=LINE, sw=0.22)
    p.rect_m(0.30, 4.48, 1.15, 0.36, fill="#fdfaf3", stroke=LINE, sw=0.24)

    # ---------------- cozinha
    p.rect_m(0.14, 5.20, 0.60, 2.90, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.line_m(0.14, 6.15, 0.74, 6.15, stroke=LINE, sw=0.2)
    p.line_m(0.14, 7.20, 0.74, 7.20, stroke=LINE, sw=0.2)
    p.rect_m(0.23, 6.35, 0.40, 0.60, fill="none", stroke=GLASS, sw=0.3)
    p.circle_m(0.43, 6.65, 0.05, fill=GLASS)
    p.rect_m(0.74, 7.68, 1.55, 0.60, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.rect_m(1.12, 7.76, 0.58, 0.46, fill="none", stroke=INK, sw=0.28)
    for bx in (1.18, 1.35, 1.52, 1.69):
        p.circle_m(bx, 7.86, 0.035, fill=INK)
    p.rect_m(2.82, 5.20, 0.60, 0.70, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.line_m(2.82, 5.55, 3.42, 5.55, stroke=LINE, sw=0.2)
    p.rect_m(2.82, 6.05, 0.60, 0.55, fill="none", stroke=LINE, sw=0.2, dash="0.8 0.7")

    # ---------------- lavanderia
    p.rect_m(0.28, 8.55, 0.60, 0.65, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.circle_m(0.58, 8.87, 0.18, fill="none", stroke=GLASS, sw=0.3)
    p.rect_m(0.98, 8.55, 0.50, 0.60, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.rect_m(1.02, 8.61, 0.42, 0.48, fill="none", stroke=GLASS, sw=0.22)
    p.rect_m(2.55, 10.25, 0.70, 0.68, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.line_m(2.55, 10.58, 3.25, 10.58, stroke=LINE, sw=0.2)
    p.rect_m(0.28, 10.35, 1.10, 0.50, fill="none", stroke=LINE, sw=0.22, dash="0.8 0.7")

    # ---------------- quarto 1 (recorte do pátio à esquerda)
    bed(p, 5.55, 0.30, 1.40, 1.95, head="front")
    p.rect_m(7.05, 2.45, 1.15, 0.55, fill="#fdfaf3", stroke=LINE, sw=0.25)
    for xx in (7.17, 7.57, 7.97):
        p.line_m(xx, 2.45, xx, 3.00, stroke=LINE, sw=0.18)

    # ---------------- quarto 2
    bed(p, 5.55, 3.35, 1.40, 1.95, head="front")
    p.rect_m(7.05, 5.25, 1.15, 0.55, fill="#fdfaf3", stroke=LINE, sw=0.25)
    for xx in (7.17, 7.57, 7.97):
        p.line_m(xx, 5.25, xx, 5.80, stroke=LINE, sw=0.18)

    # ---------------- banheiro ampliado 9,10 m²
    # banheira
    p.rect_m(6.45, 7.55, 1.75, 0.80, fill="#fdfaf3", stroke=LINE, sw=0.3, rx=0.18)
    p.rect_m(6.57, 7.67, 1.51, 0.56, fill="none", stroke=GLASS, sw=0.22, rx=0.14)
    # box
    p.rect_m(7.00, 6.10, 1.20, 1.20, fill="none", stroke=GLASS, sw=0.35)
    p.line_m(7.00, 6.10, 8.20, 7.30, stroke=GLASS, sw=0.2, dash="0.8 0.7")
    p.circle_m(8.00, 6.30, 0.10, fill="none", stroke=GLASS, sw=0.25)
    # vaso
    p.rect_m(5.90, 6.10, 0.42, 0.60, fill="#fdfaf3", stroke=LINE, sw=0.28)
    p.circle_m(6.11, 6.26, 0.16, fill="none", stroke=LINE, sw=0.25)
    # bancada dupla
    p.rect_m(4.80, 7.90, 1.60, 0.45, fill="#fdfaf3", stroke=LINE, sw=0.28)
    for cx in (5.20, 6.00):
        p.circle_m(cx, 8.12, 0.14, fill="none", stroke=GLASS, sw=0.28)

    # ---------------- quarto 3
    bed(p, 5.55, 8.70, 1.40, 1.95, head="front")
    p.rect_m(7.05, 10.45, 1.15, 0.55, fill="#fdfaf3", stroke=LINE, sw=0.25)
    for xx in (7.17, 7.57, 7.97):
        p.line_m(xx, 10.45, xx, 11.00, stroke=LINE, sw=0.18)

    # ---------------- pátio de entrada
    # banco e árvore em vaso
    p.rect_m(3.38, 0.45, 0.22, 1.25, fill="#fdfaf3", stroke=LINE, sw=0.25)
    p.rect_m(4.25, 0.80, 0.62, 0.62, fill="none", stroke=GREEN, sw=0.3)
    p.circle_m(4.56, 1.11, 0.28, fill="#c9d6bd", stroke=GREEN, sw=0.3)
    p.circle_m(4.56, 1.11, 0.04, fill=GREEN)
    p.text_m(4.56, 1.60, "ÁRVORE", size=1.05, anchor="middle", fill=GREEN,
             family=MONO, halo=True)

    # ---------------- varanda
    p.rect_m(0.35, -1.65, 0.75, 0.75, fill="#fdfaf3", stroke=LINE, sw=0.25)
    p.circle_m(0.72, -1.27, 0.26, fill="none", stroke=LINE, sw=0.22)
    p.rect_m(-0.05, -1.72, 0.32, 0.32, fill="none", stroke=LINE, sw=0.2)
    p.rect_m(1.18, -1.72, 0.32, 0.32, fill="none", stroke=LINE, sw=0.2)
    p.rect_m(-0.95, 3.10, 0.42, 1.55, fill="#fdfaf3", stroke=LINE, sw=0.25)
    car(p, 6.00, -4.55, 1.80, 4.35)


def bed(p: Plan, x, y, w, h, head="front"):
    p.rect_m(x, y, w, h, fill="#fdfaf3", stroke=LINE, sw=0.3)
    p.line_m(x + 0.06, y + h - 0.45, x + w - 0.06, y + h - 0.45, stroke=LINE, sw=0.2)
    if head == "front":
        p.rect_m(x + 0.12, y + 0.12, w * 0.38, 0.28, fill="none", stroke=LINE, sw=0.2)
        p.rect_m(x + w * 0.50, y + 0.12, w * 0.38, 0.28, fill="none", stroke=LINE, sw=0.2)
        p.line_m(x + 0.06, y + 0.48, x + w - 0.06, y + 0.48, stroke=LINE, sw=0.18)
    else:
        p.rect_m(x + 0.12, y + h - 0.40, w * 0.38, 0.28, fill="none", stroke=LINE, sw=0.2)
        p.rect_m(x + w * 0.50, y + h - 0.40, w * 0.38, 0.28, fill="none", stroke=LINE, sw=0.2)


def car(p: Plan, x, y, w, h):
    p.rect_m(x, y, w, h, fill="#f3eee4", stroke=LINE, sw=0.3, rx=0.25)
    p.rect_m(x + 0.18, y + 0.55, w - 0.36, 1.30, fill="none", stroke=LINE, sw=0.22)
    p.rect_m(x + 0.18, y + h - 1.05, w - 0.36, 0.70, fill="none", stroke=LINE, sw=0.22)
    p.line_m(x + 0.18, y + 1.98, x + w - 0.18, y + 1.98, stroke=LINE, sw=0.2)
    for cx in (x + 0.05, x + w - 0.05):
        for cy in (y + 0.55, y + h - 0.55):
            p.circle_m(cx, cy, 0.12, fill=INK)


def draw_ac(p: Plan):
    """Previsão de ar-condicionado.

    Evaporadoras na sala e nos quartos; condensadoras da sala na varanda
    oeste e as dos quartos na área técnica aos fundos (ver implantação).
    A linha frigorígena sobe para o forro e corre até a área técnica.
    """
    # sala: evaporadora na parede oeste e condensadora na varanda oeste
    p.rect_m(0.15, 2.20, 0.20, 0.90, fill="none", stroke=ACCENT, sw=0.35, dash="1.2 0.9")
    p.rect_m(-1.05, 2.20, 0.40, 0.90, fill="none", stroke=ACCENT, sw=0.35, dash="1.2 0.9")
    p.line_m(0.25, 2.65, -0.85, 2.65, stroke=ACCENT, sw=0.28, dash="1.1 0.8")
    p.text_m(0.25, 2.47, "AC", size=1.5, fill=ACCENT, anchor="middle", weight=700)
    p.text_m(-0.85, 2.47, "COND.", size=1.15, fill=ACCENT, anchor="middle", weight=700)

    # quartos: evaporadoras sobre as janelas leste
    for yy in (0.80, 3.70, 8.90):
        p.rect_m(8.05, yy, 0.20, 0.80, fill="none", stroke=ACCENT, sw=0.35, dash="1.2 0.9")
        p.text_m(8.15, yy + 0.40, "AC", size=1.4, fill=ACCENT, anchor="middle",
                 weight=700, transform=f"rotate(-90 {p.X(8.15):.3f} {p.Y(yy+0.40):.3f})")
        # ramal até a linha frigorígena no forro
        p.line_m(8.25, yy + 0.40, 8.36, yy + 0.40, stroke=ACCENT, sw=0.28, dash="1.0 0.7")

    # linha frigorígena no forro, subindo até a área técnica nos fundos
    p.line_m(8.36, 0.80, 8.36, 11.00, stroke=ACCENT, sw=0.30, dash="1.2 0.8")
    p.line_m(8.36, 11.00, 8.30, 11.00, stroke=ACCENT, sw=0.30, dash="1.2 0.8")
    p.text_m(8.30, 6.10, "LINHA FRIGORÍGENA NO FORRO → ÁREA TÉCNICA",
             size=1.35, fill=ACCENT, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(8.30):.3f} {p.Y(6.10):.3f})")
    p.text_m(8.30, 11.28, "→ FUNDOS", size=1.2, fill=ACCENT, family=MONO, halo=True)


def draw_labels(p: Plan):
    for r in ROOMS:
        lx, ly = r["label"]
        if r["id"] == "circulacao":
            p.svg.text(p.X(lx), p.Y(ly), r["name"], size=2.3, anchor="middle",
                       weight=700, ls=0.28, halo=True,
                       transform=f"rotate(-90 {p.X(lx):.3f} {p.Y(ly):.3f})")
            p.svg.text(p.X(lx), p.Y(ly - 1.2), f'{r["dims"]}  •  {r["area"]:.2f} m²',
                       size=1.75, anchor="middle", fill=DIM, family=MONO, halo=True,
                       transform=f"rotate(-90 {p.X(lx):.3f} {p.Y(ly - 1.2):.3f})")
        elif r["id"] == "hall":
            p.text_m(lx, ly, r["name"], size=2.0, anchor="middle", weight=700,
                     ls=0.3, halo=True)
        elif r["id"] in ("q1", "q2", "q3"):
            p.text_m(lx, ly + 0.36, r["name"], size=2.55, anchor="middle",
                     weight=700, ls=0.26, halo=True, halo_width=1.15)
            p.text_m(lx, ly - 0.22, f'{r["dims"]}  •  {r["area"]:.2f} m²',
                     size=1.7, anchor="middle", fill=DIM, family=MONO, halo=True,
                     halo_width=1.0)
        else:
            p.text_m(lx, ly + 0.38, r["name"], size=2.9, anchor="middle",
                     weight=700, ls=0.34, halo=True, halo_width=1.15)
            p.text_m(lx, ly - 0.22, f'{r["dims"]}  •  {r["area"]:.2f} m²',
                     size=1.85, anchor="middle", fill=DIM, family=MONO, halo=True)

    p.text_m(4.20, 1.78, "PÁTIO", size=1.9, anchor="middle", weight=700,
             ls=0.35, fill=ACCENT, halo=True)
    p.text_m(4.20, 1.45, "2,00 × 2,00", size=1.45, anchor="middle", fill=ACCENT,
             family=MONO, halo=True)
    p.text_m(3.55, -1.05, "VARANDA", size=2.4, anchor="middle", weight=700,
             ls=0.45, fill=DIM, halo=True)
    p.text_m(3.55, -1.52, "2,20 m", size=1.8, anchor="middle", fill=DIM, family=MONO,
             halo=True)
    p.text_m(5.62, -3.10, "CARPORT", size=2.2, anchor="middle", weight=700,
             ls=0.35, fill=DIM, halo=True,
             transform=f"rotate(-90 {p.X(5.62):.3f} {p.Y(-3.10):.3f})")
    p.text_m(5.62, -3.80, "3,00 × 5,00", size=1.75, anchor="middle", fill=DIM,
             family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(5.62):.3f} {p.Y(-3.80):.3f})")
    p.text_m(-0.60, 5.60, "VARANDA 1,20", size=1.65, anchor="middle", fill=DIM,
             family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(-0.60):.3f} {p.Y(5.60):.3f})")
    p.text_m(9.00, 5.60, "VARANDA 1,20", size=1.65, anchor="middle", fill=DIM,
             family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(9.00):.3f} {p.Y(5.60):.3f})")
    p.text_m(4.20, 12.05, "VARANDA 1,50", size=1.65, anchor="middle", fill=DIM,
             family=MONO, halo=True)


def draw_section_markers(p: Plan):
    # Corte A-A: vertical em x=2,00, olhando oeste
    ax = 2.00
    p.line_m(ax, -2.20, ax, 12.70, stroke=ACCENT, sw=0.55, dash="4.0 1.4 0.8 1.4")
    for yy, ang in [(-2.55, 180), (13.05, 180)]:
        p.circle_m(ax, yy, 0.22, fill=PAPER, stroke=ACCENT, sw=0.45)
        p.text_m(ax, yy, "A", size=1.8, anchor="middle", weight=700, fill=ACCENT)
        p.line_m(ax, yy, ax - 0.65, yy, stroke=ACCENT, sw=0.35)
        p.poly_m([(ax - 0.65, yy), (ax - 0.48, yy + 0.12), (ax - 0.48, yy - 0.12)],
                 fill=ACCENT, stroke=ACCENT, sw=0.1)
    # Corte B-B: horizontal em y=1,00, olhando norte (entrada/pátio)
    for by, letter in [(1.00, "B"), (7.00, "C")]:
        p.line_m(-1.20, by, 9.60, by, stroke=ACCENT, sw=0.55, dash="4.0 1.4 0.8 1.4")
        for xx in (-1.55, 9.95):
            p.circle_m(xx, by, 0.22, fill=PAPER, stroke=ACCENT, sw=0.45)
            p.text_m(xx, by, letter, size=1.8, anchor="middle", weight=700, fill=ACCENT)
            p.line_m(xx, by, xx, by + 0.65, stroke=ACCENT, sw=0.35)
            p.poly_m([(xx, by + 0.65), (xx + 0.12, by + 0.48), (xx - 0.12, by + 0.48)],
                     fill=ACCENT, stroke=ACCENT, sw=0.1)
    p.text_m(2.08, 6.2, "CORTE A-A", size=1.4, fill=ACCENT, family=MONO, halo=True,
             transform=f"rotate(-90 {p.X(2.08):.3f} {p.Y(6.2):.3f})")
    p.text_m(7.4, 1.12, "CORTE B-B", size=1.4, fill=ACCENT, family=MONO, halo=True)
    p.text_m(7.4, 7.12, "CORTE C-C", size=1.4, fill=ACCENT, family=MONO, halo=True)


def draw_dimensions(p: Plan):
    # largura total
    dim_h(p, ROOF_XMIN, ROOF_XMAX, 12.92, "10,80", size=2.3)
    dim_h(p, 0, HOUSE_W, 12.42, "8,40", size=2.1)
    # profundidade total
    dim_v(p, ROOF_YMIN, ROOF_YMAX, 10.15, "14,90", size=2.3, left=0.4)
    dim_v(p, 0, HOUSE_D, 9.36, "11,20", size=2.1)
    # varandas
    dim_v(p, -VER_FRONT, 0, -1.36, "2,20", size=1.9)
    dim_v(p, HOUSE_D, ROOF_YMAX, 9.76, "1,50", size=1.9)
    # carport
    dim_h(p, CAR_X, CAR_X + CAR_W, -5.18, "3,00", size=1.9)
    dim_v(p, CAR_Y, 0, 9.02, "5,00", size=1.9)
    # ambientes principais
    dim_h(p, 0.14, 3.44, 4.72, "3,30", size=1.8)
    dim_h(p, 4.62, 8.26, 6.02, "3,64", size=1.8)
    dim_v(p, 0.14, 3.04, 4.30, "2,90", size=1.8)
    dim_v(p, 8.56, 11.06, 4.30, "2,50", size=1.8)
    dim_h(p, NOTCH_X1, NOTCH_X2, 2.28, "2,00", size=1.55)
    dim_v(p, 0, NOTCH_Y, 3.06, "2,00", size=1.55, left=0.9)


def draw_legend(svg: SVG, x, y):
    svg.text(x, y, "LEGENDA", size=2.4, weight=700, ls=0.4)
    items = [
        ("wall", "Parede estrutural — bloco de concreto 14×19×39"),
        ("glass", "Esquadria / vidro laminado"),
        ("ac", "Previsão de ar-condicionado (infra)"),
        ("veranda", "Varanda / piso externo"),
        ("carport", "Carport"),
        ("dim", "Cota em metros"),
    ]
    yy = y + 6
    for kind, label in items:
        if kind == "wall":
            svg.rect(x, yy - 1.8, 5, 3.2, fill=WALL)
        elif kind == "glass":
            svg.rect(x, yy - 1.2, 5, 2.4, fill="none", stroke=GLASS, sw=0.4)
            svg.line(x, yy, x + 5, yy, stroke=GLASS, sw=0.3)
        elif kind == "ac":
            svg.rect(x, yy - 1.4, 5, 2.6, fill="none", stroke=ACCENT, sw=0.4,
                     dash="1.0 0.8")
        elif kind == "veranda":
            svg.rect(x, yy - 1.4, 5, 2.6, fill="#e8ddcb", stroke="none")
        elif kind == "carport":
            svg.rect(x, yy - 1.4, 5, 2.6, fill="#e8dfd0", stroke="none")
        else:
            svg.line(x, yy, x + 5, yy, stroke=DIM, sw=0.35)
        svg.text(x + 7, yy, label, size=1.75, fill=DIM)
        yy += 6.2


def area_table(svg: SVG, x, y, w):
    rows = [
        ("Sala", "15,39"),
        ("Cozinha", "10,56"),
        ("Lavanderia", "8,71"),
        ("Circulação", "8,33"),
        ("Quarto 1", "9,20"),
        ("Quarto 2", "9,46"),
        ("Banheiro", "9,10"),
        ("Quarto 3", "9,10"),
        ("Área útil", "79,85"),
        ("Paredes", "10,23"),
        ("ÁREA CONSTRUÍDA", "90,08"),
        ("Varanda", "60,24"),
        ("Pátio de entrada", "4,00"),
        ("Carport", "15,00"),
        ("ÁREA COBERTA", "169,32"),
        ("Terreno 12 × 24", "288,00"),
    ]
    svg.text(x, y, "QUADRO DE ÁREAS", size=2.4, weight=700, ls=0.4)
    yy = y + 6.5
    svg.line(x, yy - 3.2, x + w, yy - 3.2, stroke=INK, sw=0.35)
    for i, (label, val) in enumerate(rows):
        bold = label.isupper()
        if bold:
            svg.line(x, yy - 3.0, x + w, yy - 3.0, stroke=LINE, sw=0.2)
        svg.text(x, yy, label, size=1.95 if not bold else 2.1,
                 weight=700 if bold else 400)
        svg.text(x + w - 1.5, yy, val, size=1.95 if not bold else 2.1,
                 anchor="end", family=MONO, weight=700 if bold else 400)
        yy += 4.9
    svg.line(x, yy - 3.0, x + w, yy - 3.0, stroke=INK, sw=0.35)
    svg.text(x, yy + 1.0, "m²", size=1.7, fill=DIM, family=MONO)


def notes_block(svg: SVG, x, y, w):
    svg.text(x, y, "NOTAS DO PROJETO", size=2.4, weight=700, ls=0.4)
    lines = [
        ("01", "Alvenaria estrutural em blocos de concreto 14×19×39, fbk ≥ 6 MPa."),
        ("02", "Radier em concreto armado 25 MPa, 12 cm, com acabamento polido."),
        ("03", "Pé direito de 3,20 m; cinta superior e forro com isolamento térmico."),
        ("04", "Cobertura metálica em duas águas, telha termoacústica com PVDF."),
        ("05", "Varanda perimetral: 2,20 m na frente, 1,20 m nas laterais e 1,50 m no fundo."),
        ("06", "Pátio de entrada de 2,00 × 2,00 m com árvore, banco e clarabóia."),
        ("07", "Banheiro de 9,10 m² com banheira, box, vaso e bancada dupla."),
        ("08", "Previsão de AC em sala e 3 quartos; condensadoras na área técnica aos fundos."),
        ("09", "Esquadrias em alumínio preto, vidro laminado; portas internas 0,80/0,90 m."),
        ("10", "Reserva de 10% do orçamento e execução em fases; ver manual Casa Base."),
    ]
    yy = y + 6.5
    for num, text in lines:
        svg.text(x, yy, num, size=1.65, fill=ACCENT, weight=700, family=MONO)
        svg.text(x + 6, yy, text, size=1.65, fill=DIM)
        yy += 4.7


def palette_block(svg: SVG, x, y, w):
    svg.text(x, y, "PALETA DE MATERIAIS", size=2.4, weight=700, ls=0.4)
    swatches = [
        ("BLOCO DE CONCRETO", "#c9c3b7", "pintura mineral off-white"),
        ("MADEIRA", WOOD, "pergolado, forro e brises"),
        ("AÇO", "#2c2b29", "estrutura aparente, preto fosco"),
        ("VIDRO", "#a9c0c4", "laminado, frames pretos"),
        ("PAISAGISMO", GREEN, "nativas, baixa manutenção"),
    ]
    yy = y + 7
    for name, color, desc in swatches:
        svg.rect(x, yy - 2.4, 13, 6.2, fill=color, stroke=INK, sw=0.2)
        svg.text(x + 16, yy, name, size=1.85, weight=700, ls=0.2)
        svg.text(x + 16, yy + 3.8, desc, size=1.55, fill=DIM)
        yy += 12.0


def sun_diagram(svg: SVG, x, y, w=70, h=54):
    svg.text(x, y, "ORIENTAÇÃO E VENTILAÇÃO", size=2.4, weight=700, ls=0.4)
    cx, cy = x + w / 2, y + 9 + h / 2
    r = 15
    svg.circle(cx, cy, r, fill="none", stroke=LINE, sw=0.3, dash="1.2 1.0")
    # sol: arco leste-norte-oeste
    svg.path(f"M {cx-r:.2f} {cy:.2f} A {r:.2f} {r:.2f} 0 0 1 {cx+r:.2f} {cy:.2f}",
             stroke=ACCENT, sw=0.55, dash="2.2 1.2")
    svg.circle(cx, cy - r - 2.0, 1.7, fill=ACCENT, stroke=ACCENT)
    svg.text(cx, cy - r - 5.4, "SOL", size=1.55, fill=ACCENT, anchor="middle",
             weight=700, family=MONO)
    # pontos cardeais
    svg.text(cx, y + 5.6, "N", size=2.0, anchor="middle", weight=700,
             family=MONO)
    svg.text(cx, y + h + 1.2, "S", size=2.0, anchor="middle", weight=700,
             family=MONO)
    svg.text(x + 5, cy, "O", size=2.0, anchor="middle", weight=700, family=MONO)
    svg.text(x + w - 5, cy, "L", size=2.0, anchor="middle", weight=700,
             family=MONO)
    # casa esquemática
    svg.rect(cx - 10, cy - 7, 20, 14, fill=ROOM, stroke=INK, sw=0.3)
    svg.line(cx - 10, cy, cx + 10, cy, stroke=LINE, sw=0.2, dash="0.8 0.8")
    svg.text(cx - 6.5, cy - 3.1, "QUARTOS", size=1.25, anchor="middle", fill=DIM,
             family=MONO)
    svg.text(cx + 6.2, cy + 3.1, "SALA", size=1.25, anchor="middle", fill=DIM,
             family=MONO)
    # setas de ventilação
    arrow(svg, cx + r + 3, cy - 5, cx + 11, cy - 5, color=GREEN, sw=0.45, head=2.2)
    arrow(svg, cx - r - 3, cy + 4, cx - 11, cy + 4, color=GREEN, sw=0.45, head=2.2)
    svg.text(x, y + h + 12,
             "Quartos a leste: sol da manhã. Sala protegida pela varanda.",
             size=1.55, fill=DIM)
    svg.text(x, y + h + 16,
             "Ventilação cruzada + clarabóia sobre a circulação + cumeeira ventilada.",
             size=1.55, fill=DIM)


# ---------------------------------------------------------------------------
# Prancha 01 — planta baixa
# ---------------------------------------------------------------------------
def prancha_planta():
    svg = SVG(420, 594)
    p = Plan(svg, scale=20, ox=20, oy=20, xmin=-1.4, ymax=12.9)
    draw_room_fills(p)
    draw_walls(p)
    draw_furniture(p)
    draw_ac(p)
    draw_section_markers(p)
    draw_labels(p)
    draw_dimensions(p)

    # norte, escala, notas
    north_arrow(svg, 211, 401, size=10)
    scale_bar(svg, 20, 405, scale=20, meters=(0, 1, 2, 5))

    area_table(svg, 262, 28, 138)
    draw_legend(svg, 262, 118)
    notes_block(svg, 262, 182, 138)
    sun_diagram(svg, 268, 252, w=72, h=52)
    palette_block(svg, 262, 350, 138)

    title_block(svg, 232, 486, 176, 94, "01/08", "Planta baixa — térreo",
                "1:50", area="CASA 90,08 m² • COBERTA 169,32 m²",
                extra="TERRENO 288,00 m² • 12,00 × 24,00 m")
    svg.save(os.path.join(OUT, "planta-baixa.svg"))
    print("ok planta-baixa.svg")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    prancha_planta()
