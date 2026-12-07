#!/usr/bin/env python3
"""Perspectiva 3D vetorial da Casa Base — câmera de rua em três quartos.

Desenho construído com projeção perspectiva real (câmera, alvo, focal),
materiais, sombras e paisagismo. Saída: site/assets/svg/perspectiva-3d.svg
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from svgkit import SVG, INK, DIM, ACCENT, MONO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "assets", "svg")

# ---------------------------------------------------------------------------
# câmera
# ---------------------------------------------------------------------------
CAM = (10.4, -16.6, 2.45)
TARGET = (4.0, 3.4, 1.65)
FOCAL = 510.0
CX, CY = 210.0, 155.0

W, H = 420.0, 300.0

def _norm(v):
    L = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / L for c in v)

def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])

FWD = _norm(_sub(TARGET, CAM))
RIGHT = _norm(_cross(FWD, (0, 0, 1)))
UP = _cross(RIGHT, FWD)

def P(x, y, z):
    d = (x - CAM[0], y - CAM[1], z - CAM[2])
    xc = _dot(d, RIGHT)
    yc = _dot(d, UP)
    zc = _dot(d, FWD)
    zc = max(zc, 0.08)
    return (CX + FOCAL * xc / zc, CY - FOCAL * yc / zc)

def depth(x, y, z):
    return _dot((x - CAM[0], y - CAM[1], z - CAM[2]), FWD)

# ---------------------------------------------------------------------------
# primitivas
# ---------------------------------------------------------------------------
def poly(svg, pts, fill, stroke="none", sw=0.25, opacity=None, dash=None):
    p = [P(*q) for q in pts]
    svg.poly(p, fill=fill, stroke=stroke, sw=sw, opacity=opacity, dash=dash)

def line3(svg, a, b, stroke=INK, sw=0.3, dash=None, opacity=None):
    x1, y1 = P(*a)
    x2, y2 = P(*b)
    svg.line(x1, y1, x2, y2, stroke=stroke, sw=sw, dash=dash, opacity=opacity)

def raw_poly(svg, pts, fill, opacity=1.0, blur=None):
    p = " ".join(f"{x:.2f},{y:.2f}" for x, y in (P(*q) for q in pts))
    f = f' filter="url(#{blur})"' if blur else ""
    svg.add(f'<polygon points="{p}" fill="{fill}" opacity="{opacity}"{f}/>')

def shadow(svg, pts, opacity=0.16, blur="soft"):
    raw_poly(svg, pts, "#3a332b", opacity=opacity, blur=blur)

def gradient(id_, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"{f" stop-opacity=\"{a}\"" if a is not None else ""}/>' for o, c, a in stops)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'

# ---------------------------------------------------------------------------
# materiais
# ---------------------------------------------------------------------------
WALL_L = "url(#wallLight)"
WALL_D = "url(#wallShade)"
WALL_W = "#f0e9dc"
WALL_S = "#d9d0c1"
PISO = "#ddd4c4"
PISO_D = "#c9bfae"
MADEIRA = "#a9744f"
MADEIRA_D = "#7d5236"
VIDRO = "url(#glass)"
VIDRO_D = "#8fb0b5"
TELHA = "url(#roof)"
TELHA_D = "#3c3a35"
CONCRETO = "#cfc6b7"
TERRA = "#b9a48a"
GRAMA = "#b9c7a8"
GRAMA_D = "#9eb18d"

# ---------------------------------------------------------------------------
# paredes e aberturas
# ---------------------------------------------------------------------------
def block_joints_front(svg, x1, x2, y, z1, z2, step=0.2, color="#c8bcaa"):
    z = z1 + step
    row = 0
    while z < z2 - 0.02:
        line3(svg, (x1, y - 0.01, z), (x2, y - 0.01, z), stroke=color, sw=0.11,
              opacity=0.38)
        z += step
        row += 1
    rows = int((z2 - z1) / step)
    for r in range(rows):
        off = 0.2 if r % 2 else 0.0
        x = x1 + off
        while x < x2 - 0.02:
            line3(svg, (x, y - 0.012, z1 + r * step),
                  (x, y - 0.012, min(z1 + (r + 1) * step, z2)),
                  stroke=color, sw=0.11, opacity=0.34)
            x += 0.4

def block_joints_side(svg, y1, y2, x, z1, z2, step=0.2, color="#c8bcaa"):
    z = z1 + step
    while z < z2 - 0.02:
        line3(svg, (x + 0.01, y1, z), (x + 0.01, y2, z), stroke=color, sw=0.11,
              opacity=0.34)
        z += step
    rows = int((z2 - z1) / step)
    for r in range(rows):
        off = 0.2 if r % 2 else 0.0
        y = y1 + off
        while y < y2 - 0.02:
            line3(svg, (x + 0.012, y, z1 + r * step),
                  (x + 0.012, y, min(z1 + (r + 1) * step, z2)),
                  stroke=color, sw=0.11, opacity=0.30)
            y += 0.4

def window_front(svg, x1, x2, y, z1, z2, cols=2, rows=2, frame="#2b2a27"):
    poly(svg, [(x1, y - 0.03, z1), (x2, y - 0.03, z1), (x2, y - 0.03, z2),
               (x1, y - 0.03, z2)], "#1f2424", stroke=INK, sw=0.3)
    ix1, ix2, iz1, iz2 = x1 + 0.05, x2 - 0.05, z1 + 0.05, z2 - 0.05
    poly(svg, [(ix1, y - 0.045, iz1), (ix2, y - 0.045, iz1),
               (ix2, y - 0.045, iz2), (ix1, y - 0.045, iz2)],
         VIDRO, stroke=frame, sw=0.18)
    for i in range(1, cols):
        xx = x1 + (x2 - x1) * i / cols
        line3(svg, (xx, y - 0.05, z1), (xx, y - 0.05, z2), stroke=frame, sw=0.32)
    for j in range(1, rows):
        zz = z1 + (z2 - z1) * j / rows
        line3(svg, (x1, y - 0.05, zz), (x2, y - 0.05, zz), stroke=frame, sw=0.28)
    # reflexo
    poly(svg, [(x1 + 0.12, y - 0.055, z1 + 0.18), (x1 + 0.55, y - 0.055, z2 - 0.12),
               (x1 + 0.78, y - 0.055, z2 - 0.12), (x1 + 0.35, y - 0.055, z1 + 0.18)],
         "#ffffff", stroke="none", opacity=0.26)
    # reflexo de paisagem
    poly(svg, [(x1 + 0.08, y - 0.056, z1 + 0.08), (x2 - 0.08, y - 0.056, z1 + 0.08),
               (x2 - 0.08, y - 0.056, z1 + 0.45), (x1 + 0.08, y - 0.056, z1 + 0.45)],
         "#7e9470", stroke="none", opacity=0.18)
    poly(svg, [(x1 + 0.10, y - 0.057, z2 - 0.40), (x2 - 0.30, y - 0.057, z2 - 0.40),
               (x2 - 0.10, y - 0.057, z2 - 0.10), (x1 + 0.30, y - 0.057, z2 - 0.10)],
         "#e9f0ed", stroke="none", opacity=0.22)
    # peitoril
    poly(svg, [(x1 - 0.06, y - 0.08, z1 - 0.04), (x2 + 0.06, y - 0.08, z1 - 0.04),
               (x2 + 0.06, y - 0.02, z1 - 0.04), (x1 - 0.06, y - 0.02, z1 - 0.04)],
         "#bcb1a0", stroke=INK, sw=0.16)

def window_side(svg, y1, y2, x, z1, z2, cols=2, rows=2, frame="#2b2a27"):
    poly(svg, [(x + 0.03, y1, z1), (x + 0.03, y2, z1), (x + 0.03, y2, z2),
               (x + 0.03, y1, z2)], "#1f2424", stroke=INK, sw=0.3)
    iy1, iy2, iz1, iz2 = y1 + 0.05, y2 - 0.05, z1 + 0.05, z2 - 0.05
    poly(svg, [(x + 0.045, iy1, iz1), (x + 0.045, iy2, iz1),
               (x + 0.045, iy2, iz2), (x + 0.045, iy1, iz2)],
         VIDRO, stroke=frame, sw=0.18)
    for i in range(1, cols):
        yy = y1 + (y2 - y1) * i / cols
        line3(svg, (x + 0.05, yy, z1), (x + 0.05, yy, z2), stroke=frame, sw=0.3)
    for j in range(1, rows):
        zz = z1 + (z2 - z1) * j / rows
        line3(svg, (x + 0.05, y1, zz), (x + 0.05, y2, zz), stroke=frame, sw=0.26)

def wood_slats_front(svg, x1, x2, y, z1, z2, step=0.13):
    poly(svg, [(x1, y, z1), (x2, y, z1), (x2, y, z2), (x1, y, z2)],
         "url(#woodGrad)", stroke=INK, sw=0.28)
    x = x1 + step
    while x < x2 - 0.02:
        line3(svg, (x, y - 0.012, z1 + 0.02), (x, y - 0.012, z2 - 0.02),
              stroke=MADEIRA_D, sw=0.24, opacity=0.85)
        x += step

def tree(svg, x, y, h=3.0, r=0.9, tone="#7e9470", trunk="#6b4b33"):
    # tronco e galhos
    line3(svg, (x, y, 0), (x + 0.03, y, h * 0.55), stroke=trunk, sw=0.75)
    for dx, dy in [(-0.28, 0.08), (0.26, -0.06), (0.05, 0.22)]:
        line3(svg, (x, y, h * 0.35), (x + dx, y + dy, h * 0.62),
              stroke=trunk, sw=0.35)
    # copa em camadas
    layers = [
        (0.00, 0.00, h * 0.78, r, tone, 0.95),
        (-r * 0.55, 0.10, h * 0.86, r * 0.72, "#8ba07c", 0.95),
        (r * 0.50, -0.08, h * 0.92, r * 0.66, "#748a66", 0.95),
        (0.10, 0.18, h * 1.02, r * 0.58, "#9aae89", 0.92),
        (-r * 0.25, -0.20, h * 1.06, r * 0.5, "#869b78", 0.9),
    ]
    for dx, dy, dz, rr, color, op in layers:
        px, py = P(x + dx, y + dy, dz)
        # raio aparente proporcional à profundidade
        d = max(depth(x + dx, y + dy, dz), 1)
        svg.circle(px, py, rr * FOCAL / d, fill=color, stroke="#5a6b50",
                   sw=0.22, opacity=op)

def shrub(svg, x, y, r=0.4, h=0.55, tone="#8ba07c"):
    for dx, dy, rr, hh, color in [
        (0, 0, r, h, tone),
        (-r * 0.5, 0.08, r * 0.62, h * 0.82, "#7e9470"),
        (r * 0.45, -0.06, r * 0.55, h * 0.75, "#9aae89"),
    ]:
        px, py = P(x + dx, y + dy, hh)
        d = max(depth(x + dx, y + dy, hh), 1)
        svg.circle(px, py, rr * FOCAL / d, fill=color, stroke="#5a6b50",
                   sw=0.18, opacity=0.96)

def planter(svg, x, y, w=0.7, d=0.5, h=0.35, fill="#c9bfae"):
    poly(svg, [(x, y, 0), (x + w, y, 0), (x + w, y, h), (x, y, h)],
         fill, stroke=INK, sw=0.22)
    poly(svg, [(x, y + d, 0), (x + w, y + d, 0), (x + w, y + d, h), (x, y + d, h)],
         "#b7ad9e", stroke=INK, sw=0.22)
    poly(svg, [(x, y, h), (x + w, y, h), (x + w, y + d, h), (x, y + d, h)],
         "#d8cfbf", stroke=INK, sw=0.2)

def car(svg, x=6.35, y=-4.05, w=1.55, d=1.95):
    """Hatchback discreto, visto em três quartos, sob o carport."""
    x1, x2 = x, x + w
    y1, y2 = y, y + d
    body = "#5d685f"
    body_l = "#6d786e"
    body_d = "#4d574f"
    glass = "#33474b"
    # sombra
    shadow(svg, [(x1 + 0.08, y1 - 0.18, 0.02), (x2 + 0.12, y1 - 0.18, 0.02),
                 (x2 + 0.12, y2 + 0.12, 0.02), (x1 + 0.08, y2 + 0.12, 0.02)],
           opacity=0.26, blur="soft")
    # corpo — lateral direita
    poly(svg, [(x2, y1, 0.30), (x2, y2, 0.30), (x2, y2, 0.92), (x2, y1, 0.92)],
         body_d, stroke=INK, sw=0.2)
    # frente
    poly(svg, [(x1, y1, 0.30), (x2, y1, 0.30), (x2, y1, 0.92), (x1, y1, 0.92)],
         body_l, stroke=INK, sw=0.22)
    # topo do capô
    poly(svg, [(x1, y1, 0.92), (x2, y1, 0.92), (x2, y2, 0.92), (x1, y2, 0.92)],
         body, stroke=INK, sw=0.18)
    # cabine — lateral
    cx1, cx2 = x1 + 0.22, x2 - 0.16
    cy1, cy2 = y1 + 0.62, y2 - 0.25
    poly(svg, [(cx2, cy1, 0.92), (cx2, cy2, 0.92), (cx2 - 0.04, cy2, 1.38),
               (cx2 - 0.05, cy1 + 0.16, 1.38)], glass, stroke=INK, sw=0.2)
    # para-brisa
    poly(svg, [(cx1, cy1, 0.92), (cx2, cy1, 0.92), (cx2 - 0.06, cy1 + 0.16, 1.38),
               (cx1 + 0.08, cy1 + 0.16, 1.38)], glass, stroke=INK, sw=0.2)
    # teto
    poly(svg, [(cx1 + 0.08, cy1 + 0.16, 1.38), (cx2 - 0.06, cy1 + 0.16, 1.38),
               (cx2 - 0.04, cy2, 1.38), (cx1 + 0.08, cy2, 1.38)], body_l,
         stroke=INK, sw=0.18)
    # coluna / maçaneta
    line3(svg, (cx2 - 0.05, cy1 + 0.18, 0.92), (cx2 - 0.05, cy1 + 0.18, 1.36),
          stroke=body_d, sw=0.5)
    px, py = P(cx2 + 0.01, cy2 - 0.15, 1.02)
    svg.circle(px, py, 0.7, fill="#c9c3b4", stroke=INK, sw=0.15)
    # rodas
    for wx, wy, rr in [(x1 + 0.34, y1 + 0.02, 0.29), (x2 - 0.28, y1 + 0.02, 0.29),
                       (x2 - 0.28, y2 - 0.04, 0.29)]:
        px, py = P(wx, wy, rr)
        rad = rr * FOCAL / max(depth(wx, wy, rr), 1)
        svg.circle(px, py, rad, fill="#22221f", stroke=INK, sw=0.18)
        svg.circle(px, py, rad * 0.42, fill="#9a988f", stroke="none")
    # farol e grade
    px, py = P(x1 + 0.16, y1 - 0.01, 0.68)
    svg.circle(px, py, 0.05 * FOCAL / max(depth(x1 + 0.16, y1, 0.68), 1),
               fill="#f3e2b6", stroke=INK, sw=0.1)
    line3(svg, (x1 + 0.05, y1 - 0.01, 0.48), (x2 - 0.05, y1 - 0.01, 0.48),
          stroke="#2f342f", sw=0.35)


# ---------------------------------------------------------------------------
# cena
# ---------------------------------------------------------------------------
def main():
    svg = SVG(W, H, bg="#e9e2d4")

    svg.defs.append(gradient("sky", [
        (0.00, "#c7d9d8", None), (0.42, "#e4ddcc", None),
        (0.72, "#f1e3cd", None), (1.00, "#f6ead7", None)]))
    svg.defs.append(gradient("wallLight", [
        (0.00, "#f4eee2", None), (0.55, "#ebe4d5", None), (1.00, "#e2d9c8", None)],
        0, 0, 0, 1))
    svg.defs.append(gradient("wallShade", [
        (0.00, "#ded5c5", None), (0.55, "#d3c9b8", None), (1.00, "#c5baa7", None)],
        0, 0, 0, 1))
    svg.defs.append(gradient("soffit", [
        (0.00, "#c9bda8", None), (0.55, "#b3a692", None), (1.00, "#8f826d", None)],
        0, 0, 0, 1))
    svg.defs.append(gradient("roof", [
        (0.00, "#56534b", None), (0.45, "#48453f", None), (1.00, "#37352f", None)],
        0, 0, 1, 1))
    svg.defs.append(gradient("glass", [
        (0.00, "#bcd4d5", None), (0.45, "#9fbfc2", None),
        (0.72, "#c9dcda", None), (1.00, "#86a9ad", None)], 0, 0, 1, 1))
    svg.defs.append(gradient("woodGrad", [
        (0.00, "#b47d55", None), (0.5, "#a9744f", None), (1.00, "#925f3f", None)],
        0, 0, 1, 0))
    svg.defs.append(gradient("ground", [
        (0.00, "#c3cfb2", None), (0.55, "#b7c4a4", None), (1.00, "#a9b796", None)],
        0, 0, 0, 1))
    svg.defs.append('''<filter id="soft" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.6"/></filter>''')
    svg.defs.append('''<filter id="soft2" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="0.9"/></filter>''')

    # céu
    svg.rect(0, 0, W, H, fill="url(#sky)")
    # sol
    svg.circle(322, 42, 23, fill="#e8bd8c", stroke="none", opacity=0.38)
    svg.circle(322, 42, 15, fill="#f0c795", stroke="none", opacity=0.8)

    # horizonte e vegetação distante
    poly(svg, [(-30, 12, 0), (60, 12, 0), (60, -18, 0), (-30, -18, 0)],
         "#dfe4d1", stroke="none")
    for cx, cy, r, col in [(30, 11.5, 2.2, "#c3d0b5"), (47, 11.0, 1.6, "#c9d5bc"),
                           (72, 10.2, 2.6, "#c3d0b5"), (98, 11.6, 2.0, "#ccd7bf")]:
        px, py = P(cx, cy, r * 0.72)
        svg.circle(px, py, r * 0.75, fill=col, stroke="none", opacity=0.9)

    # chão
    poly(svg, [(-8, -12, 0), (20, -12, 0), (20, 16, 0), (-8, 16, 0)],
         "url(#ground)", stroke="none")
    # rua / calçada
    poly(svg, [(-8, -8.2, 0.005), (20, -8.2, 0.005), (20, -6.8, 0.005), (-8, -6.8, 0.005)],
         "#b9b3a6", stroke="none")
    poly(svg, [(-8, -6.8, 0.008), (20, -6.8, 0.008), (20, -5.5, 0.008), (-8, -5.5, 0.008)],
         "#d7d0c2", stroke="none")
    line3(svg, (-8, -6.8, 0.02), (20, -6.8, 0.02), stroke="#a89f90", sw=0.3)
    # guias da calçada
    for gx in range(-4, 20, 2):
        line3(svg, (gx, -6.8, 0.015), (gx, -5.5, 0.015), stroke="#c2b9aa", sw=0.22)

    # gramado e canteiros
    poly(svg, [(-1.2, -5.5, 0.02), (5.2, -5.5, 0.02), (5.2, 0, 0.02), (-1.2, 0, 0.02)],
         "#bfcbae", stroke="none")
    poly(svg, [(8.2, -5.5, 0.021), (12, -5.5, 0.021), (12, 0, 0.021), (8.2, 0, 0.021)],
         "#bfcbae", stroke="none")
    # canteiro de entrada
    poly(svg, [(2.2, -3.3, 0.024), (3.2, -3.3, 0.024), (3.2, -2.2, 0.024), (2.2, -2.2, 0.024)],
         "#b7a58e", stroke="none")
    poly(svg, [(5.5, -2.6, 0.024), (8.0, -2.6, 0.024), (8.0, -2.2, 0.024), (5.5, -2.2, 0.024)],
         "#b7a58e", stroke="none")

    # calçada / caminho de entrada
    poly(svg, [(3.55, -5.5, 0.03), (4.55, -5.5, 0.03), (4.55, -1.95, 0.03), (3.55, -1.95, 0.03)],
         PISO, stroke="none")
    # driveway
    poly(svg, [(5.15, -5.5, 0.03), (8.25, -5.5, 0.03), (8.25, 0.0, 0.03), (5.15, 0.0, 0.03)],
         "#cfc7b8", stroke="none")
    for gy in (-5.0, -4.4, -3.8, -3.2, -2.6, -2.0, -1.4, -0.8, -0.2):
        line3(svg, (5.2, gy, 0.035), (8.2, gy, 0.035), stroke="#bdb3a2", sw=0.18,
              opacity=0.8)

    # sombras das árvores e do muro
    shadow(svg, [(-2.4, -3.8, 0.016), (0.6, -2.6, 0.016), (1.2, -0.8, 0.016),
                 (-1.4, -0.6, 0.016)], opacity=0.14, blur="soft")
    shadow(svg, [(9.6, 7.2, 0.016), (11.2, 7.8, 0.016), (11.4, 9.8, 0.016),
                 (9.8, 9.2, 0.016)], opacity=0.12, blur="soft")
    shadow(svg, [(-1.4, -5.45, 0.012), (11.8, -5.45, 0.012), (11.8, -6.0, 0.012),
                 (-1.4, -6.0, 0.012)], opacity=0.10, blur="soft2")
    # piso da varanda / pátio
    poly(svg, [(-1.2, -2.2, 0.045), (8.4, -2.2, 0.045), (8.4, 0, 0.045), (-1.2, 0, 0.045)],
         "#e3d9c8", stroke="none")
    poly(svg, [(8.4, -2.2, 0.046), (9.6, -2.2, 0.046), (9.6, 11.2, 0.046), (8.4, 11.2, 0.046)],
         "#ded4c3", stroke="none")
    poly(svg, [(3.2, 0, 0.047), (5.2, 0, 0.047), (5.2, 2.0, 0.047), (3.2, 2.0, 0.047)],
         "#d6cab6", stroke="none")
    # juntas do piso
    for gx in (-1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0):
        line3(svg, (gx, -2.2, 0.05), (gx, 0, 0.05), stroke="#c9bfae", sw=0.16,
              opacity=0.8)

    # sombra da casa no chão (sol a oeste/frente)
    shadow(svg, [(-1.4, 0, 0.018), (8.5, 0, 0.018), (10.6, 1.8, 0.018),
                 (10.6, 12.2, 0.018), (0.2, 12.2, 0.018)], opacity=0.18, blur="soft")

    # ---- vegetação de fundo
    tree(svg, -2.6, 8.8, h=3.4, r=1.05, tone="#738a66")
    tree(svg, 11.8, 9.0, h=3.1, r=0.95, tone="#7f9671")

    # =====================================================================
    # casa — parede direita (leste)
    # =====================================================================
    xr = 8.4
    poly(svg, [(xr, 0, 0), (xr, 11.2, 0), (xr, 11.2, 3.2), (xr, 0, 3.2)],
         WALL_D, stroke=INK, sw=0.34)
    block_joints_side(svg, 0.2, 11.0, xr, 0.3, 3.15)
    # embasamento
    poly(svg, [(xr + 0.01, 0, 0), (xr + 0.01, 11.2, 0), (xr + 0.01, 11.2, 0.32),
               (xr + 0.01, 0, 0.32)], "#b9ae9d", stroke=INK, sw=0.2)
    # janelas da parede leste
    window_side(svg, 0.6, 2.2, xr, 0.9, 2.3, cols=2, rows=2)
    window_side(svg, 3.6, 5.2, xr, 0.9, 2.3, cols=2, rows=2)
    window_side(svg, 6.3, 7.3, xr, 1.8, 2.5, cols=1, rows=1)
    window_side(svg, 8.8, 10.4, xr, 0.9, 2.3, cols=2, rows=2)
    # luminária na parede leste
    px, py = P(8.42, 5.75, 2.25)
    svg.rect(px - 0.8, py - 2.2, 1.6, 4.0, fill="#2c2b27", stroke=INK, sw=0.15)
    svg.circle(px, py, 0.8, fill="#f7e6b8", stroke="none")
    # calha / condutor
    line3(svg, (9.62, -2.2, 3.42), (9.62, 12.7, 3.42), stroke="#6d8992", sw=0.55)
    line3(svg, (9.62, -2.2, 3.42), (9.62, -2.2, 0.1), stroke="#6d8992", sw=0.55)

    # =====================================================================
    # pátio de entrada — interior
    # =====================================================================
    # parede de fundo
    poly(svg, [(3.2, 2, 0), (5.2, 2, 0), (5.2, 2, 3.2), (3.2, 2, 3.2)],
         "#d8cebd", stroke=INK, sw=0.32)
    # sombra interna (gradiente simples em faixas)
    poly(svg, [(3.2, 1.99, 0), (5.2, 1.99, 0), (5.2, 1.99, 1.1), (3.2, 1.99, 1.1)],
         "#2b2722", stroke="none", opacity=0.10)
    poly(svg, [(3.2, 1.99, 1.1), (5.2, 1.99, 1.1), (5.2, 1.99, 3.2), (3.2, 1.99, 3.2)],
         "#2b2722", stroke="none", opacity=0.045)
    # moldura e porta de madeira
    poly(svg, [(3.50, 1.97, 0), (4.50, 1.97, 0), (4.50, 1.97, 2.16),
               (3.50, 1.97, 2.16)], "#3b332a", stroke=INK, sw=0.25)
    poly(svg, [(3.55, 1.965, 0), (4.45, 1.965, 0), (4.45, 1.965, 2.1), (3.55, 1.965, 2.1)],
         "url(#woodGrad)", stroke=INK, sw=0.3)
    for k in range(1, 6):
        xx = 3.55 + k * 0.15
        line3(svg, (xx, 1.955, 0.05), (xx, 1.955, 2.05), stroke="#7d5236", sw=0.18)
    # puxador
    px, py = P(4.34, 1.95, 1.05)
    svg.circle(px, py, 0.9, fill="#2c2b29", stroke=INK, sw=0.2)
    # sidelight
    poly(svg, [(4.52, 1.96, 0.25), (5.02, 1.96, 0.25), (5.02, 1.96, 2.35),
               (4.52, 1.96, 2.35)], "#1f2424", stroke=INK, sw=0.25)
    poly(svg, [(4.56, 1.95, 0.30), (4.98, 1.95, 0.30), (4.98, 1.95, 2.30),
               (4.56, 1.95, 2.30)], VIDRO, stroke=INK, sw=0.2)
    line3(svg, (4.77, 1.94, 0.34), (4.77, 1.94, 2.26), stroke=INK, sw=0.22)
    # janela alta acima da porta
    window_front(svg, 4.05, 4.85, 1.965, 2.45, 2.95, cols=1, rows=1)
    # parede lateral esquerda do pátio (face interna, olha para +x)
    poly(svg, [(3.34, 0, 0), (3.34, 2, 0), (3.34, 2, 3.2), (3.34, 0, 3.2)],
         "#cfc5b4", stroke=INK, sw=0.28)
    # parede lateral direita do pátio (face interna, olha para -x)
    poly(svg, [(5.06, 0, 0), (5.06, 2, 0), (5.06, 2, 3.2), (5.06, 0, 3.2)],
         "#b8ad9b", stroke=INK, sw=0.28)
    # luz da clarabóia no piso
    poly(svg, [(3.55, 0.25, 0.055), (4.75, 0.25, 0.055), (4.75, 1.35, 0.055),
               (3.55, 1.35, 0.055)], "#f4e7c9", stroke="none", opacity=0.52)
    # sombra nas paredes internas
    poly(svg, [(3.35, 1.98, 1.0), (3.35, 0.02, 1.0), (3.35, 0.02, 3.18),
               (3.35, 1.98, 3.18)], "#2b2722", stroke="none", opacity=0.08)
    poly(svg, [(3.21, 0, 3.18), (5.19, 0, 3.18), (5.19, 2, 3.18), (3.21, 2, 3.18)],
         "#2b2722", stroke="none", opacity=0.16)
    # sombra da porta no piso
    poly(svg, [(3.55, 1.95, 0.06), (4.45, 1.95, 0.06), (4.20, 1.55, 0.06),
               (3.55, 1.55, 0.06)], "#2b2722", stroke="none", opacity=0.10)

    # banco e árvore do pátio
    poly(svg, [(3.40, 0.35, 0), (3.62, 0.35, 0), (3.62, 1.55, 0), (3.40, 1.55, 0)],
         MADEIRA, stroke=INK, sw=0.22)
    poly(svg, [(3.40, 0.35, 0.42), (3.62, 0.35, 0.42), (3.62, 1.55, 0.42),
               (3.40, 1.55, 0.42)], "#b9835a", stroke=INK, sw=0.2)
    planter(svg, 4.82, 1.48, 0.28, 0.28, 0.34)
    tree(svg, 4.96, 1.62, h=1.55, r=0.24, tone="#81966f")
    # capacho e degrau
    poly(svg, [(3.62, 1.52, 0.056), (4.38, 1.52, 0.056), (4.38, 1.92, 0.056),
               (3.62, 1.92, 0.056)], "#8a7d69", stroke="none")
    poly(svg, [(3.45, 1.90, 0), (4.55, 1.90, 0), (4.55, 1.90, 0.12),
               (3.45, 1.90, 0.12)], "#c4b9a6", stroke=INK, sw=0.18)
    # planta alta no canto esquerdo
    planter(svg, 3.30, 1.55, 0.26, 0.26, 0.30)
    tree(svg, 3.43, 1.68, h=1.9, r=0.22, tone="#7e9470")
    # pendente
    line3(svg, (4.30, 1.25, 3.18), (4.30, 1.25, 2.55), stroke=INK, sw=0.25)
    px, py = P(4.30, 1.25, 2.50)
    svg.circle(px, py, 2.2, fill="#f7e3b4", stroke=ACCENT, sw=0.25, opacity=0.95)
    svg.circle(px, py, 5.5, fill="#f7e3b4", stroke="none", opacity=0.12)

    # =====================================================================
    # fachada frontal
    # =====================================================================
    # parede esquerda (sala)
    poly(svg, [(0, 0, 0), (3.2, 0, 0), (3.2, 0, 3.2), (0, 0, 3.2)],
         WALL_L, stroke=INK, sw=0.34)
    block_joints_front(svg, 0.05, 3.15, 0, 0.3, 3.15)
    # embasamento
    poly(svg, [(0, -0.01, 0), (3.2, -0.01, 0), (3.2, -0.01, 0.30), (0, -0.01, 0.30)],
         "#b9ae9d", stroke="none")
    window_front(svg, 0.4, 2.1, 0, 0.9, 2.3, cols=3, rows=2)
    # banco sob a janela
    poly(svg, [(0.35, -0.62, 0), (1.85, -0.62, 0), (1.85, -0.28, 0), (0.35, -0.28, 0)],
         "#b9835a", stroke=INK, sw=0.2)
    poly(svg, [(0.35, -0.30, 0.42), (1.85, -0.30, 0.42), (1.85, -0.28, 0.48),
               (0.35, -0.28, 0.48)], "#c18d63", stroke=INK, sw=0.18)
    for bx in (0.48, 1.72):
        poly(svg, [(bx, -0.55, 0), (bx + 0.07, -0.55, 0), (bx + 0.07, -0.55, 0.42),
                   (bx, -0.55, 0.42)], "#8a5f42", stroke=INK, sw=0.15)
    # luminária de parede
    px, py = P(2.88, -0.02, 2.05)
    svg.rect(px - 1.2, py - 2.0, 2.4, 4.0, fill="#2c2b27", stroke=INK, sw=0.2)
    svg.circle(px, py, 1.0, fill="#f7e6b8", stroke="none")
    # número da casa em plaqueta
    px, py = P(2.90, -0.03, 1.62)
    svg.rect(px - 2.4, py - 3.0, 4.8, 4.2, fill="#2c2b27", stroke=INK, sw=0.18)
    svg.text(px, py - 0.2, "08", size=2.4, fill="#f6efe2", anchor="middle",
             family=MONO, weight=700)

    # parede direita (quarto 1) — atrás do carport, recebe ripado
    poly(svg, [(5.2, 0, 0), (8.4, 0, 0), (8.4, 0, 3.2), (5.2, 0, 3.2)],
         WALL_L, stroke=INK, sw=0.34)
    block_joints_front(svg, 5.25, 8.35, 0, 0.3, 3.15)
    wood_slats_front(svg, 5.38, 7.05, -0.015, 0.22, 2.65, step=0.13)
    # porta de serviço / janela do quarto? ripado cobre
    poly(svg, [(5.2, -0.02, 0), (8.4, -0.02, 0), (8.4, -0.02, 0.30), (5.2, -0.02, 0.30)],
         "#b9ae9d", stroke="none")

    # sombra do beiral sobre a fachada
    poly(svg, [(0, -0.02, 2.86), (3.2, -0.02, 2.86), (3.2, -0.02, 3.2),
               (0, -0.02, 3.2)], "#2b2722", stroke="none", opacity=0.13)
    poly(svg, [(5.2, -0.02, 2.86), (8.4, -0.02, 2.86), (8.4, -0.02, 3.2),
               (5.2, -0.02, 3.2)], "#2b2722", stroke="none", opacity=0.13)
    poly(svg, [(8.41, 0, 2.88), (8.41, 11.2, 2.88), (8.41, 11.2, 3.2),
               (8.41, 0, 3.2)], "#2b2722", stroke="none", opacity=0.10)
    # sombra do carport sobre a parede
    poly(svg, [(5.2, -0.015, 2.45), (8.4, -0.015, 2.45), (8.4, -0.015, 2.72),
               (5.2, -0.015, 2.72)], "#2b2722", stroke="none", opacity=0.12)
    # =====================================================================
    # beiral / forro / empena
    # =====================================================================
    # forro da varanda frontal (visto por baixo)
    poly(svg, [(-1.2, -2.2, 3.42), (8.4, -2.2, 3.42), (8.4, 0, 3.42), (-1.2, 0, 3.42)],
         "#8b7b66", stroke="none")
    for k in range(0, 16):
        xx = -1.1 + k * 0.6
        line3(svg, (xx, -2.18, 3.415), (xx, -0.02, 3.415), stroke="#776a58", sw=0.22)
    # forro da varanda lateral
    poly(svg, [(8.4, -2.2, 3.42), (9.6, -2.2, 3.42), (9.6, 11.2, 3.42), (8.4, 11.2, 3.42)],
         "#7d6f5d", stroke="none")
    for k in range(0, 20):
        yy = -2.1 + k * 0.65
        line3(svg, (8.42, yy, 3.415), (9.58, yy, 3.415), stroke="#6e6252", sw=0.2)

    # telhado — água leste (visível)
    ridge = (4.2, 5.6, 4.8)
    poly(svg, [(4.2, -2.2, 4.8), (9.6, -2.2, 3.45), (9.6, 12.7, 3.45),
               (4.2, 12.7, 4.8)], TELHA, stroke="#26241f", sw=0.3)
    # telhas / costura
    yy = -2.0
    while yy < 12.6:
        poly(svg, [(4.2, yy, 4.8), (9.6, yy, 3.45), (9.6, yy + 0.04, 3.45),
                   (4.2, yy + 0.04, 4.8)], "#2f2d28", stroke="none", opacity=0.30)
        yy += 0.38
    # beiral / testeira
    poly(svg, [(9.6, -2.2, 3.45), (9.6, 12.7, 3.45), (9.6, 12.7, 3.30),
               (9.6, -2.2, 3.30)], "#2c2a25", stroke=INK, sw=0.25)
    # cumeeira
    poly(svg, [(4.05, -2.2, 4.82), (4.35, -2.2, 4.82), (4.35, 12.7, 4.82),
               (4.05, 12.7, 4.82)], "#3a3832", stroke=INK, sw=0.2)

    # empena frontal (plano y=-2.2)
    gable = [(-1.2, -2.2, 3.45), (4.2, -2.2, 4.8), (9.6, -2.2, 3.45),
             (9.6, -2.2, 3.30), (-1.2, -2.2, 3.30)]
    poly(svg, gable, "url(#woodGrad)", stroke=INK, sw=0.34)
    # ripas verticais
    x = -1.05
    k = 0
    while x < 9.45:
        if x < 4.2:
            ztop = 3.45 + (x + 1.2) / 5.4 * 1.35
        else:
            ztop = 4.8 - (x - 4.2) / 5.4 * 1.35
        if ztop > 3.52:
            tone = ("#7a4f33", "#8a5c3d", "#744a2f", "#956547")[k % 4]
            line3(svg, (x, -2.21, 3.48), (x, -2.21, ztop - 0.04),
                  stroke=tone, sw=0.30, opacity=0.92)
            line3(svg, (x + 0.025, -2.212, 3.50), (x + 0.025, -2.212, ztop - 0.06),
                  stroke="#c08a61", sw=0.10, opacity=0.5)
        x += 0.13
        k += 1
    # janela alta da empena
    window_front(svg, 2.55, 3.65, -2.22, 3.62, 4.18, cols=2, rows=1)
    # testeira inferior da empena
    poly(svg, [(-1.2, -2.2, 3.30), (9.6, -2.2, 3.30), (9.6, -2.2, 3.45),
               (-1.2, -2.2, 3.45)], "#2c2a25", stroke=INK, sw=0.22)
    # pilares da varanda
    for px_ in (-1.2, 9.6):
        poly(svg, [(px_ - 0.08, -2.2, 0), (px_ + 0.08, -2.2, 0),
                   (px_ + 0.08, -2.2, 3.45), (px_ - 0.08, -2.2, 3.45)],
             "#2c2b27", stroke=INK, sw=0.24)
        # base
        poly(svg, [(px_ - 0.14, -2.28, 0), (px_ + 0.14, -2.28, 0),
                   (px_ + 0.14, -2.28, 0.16), (px_ - 0.14, -2.28, 0.16)],
             "#b9ae9d", stroke=INK, sw=0.18)

    # =====================================================================
    # carport
    # =====================================================================
    # pilares traseiros
    for px_ in (5.35, 8.05):
        poly(svg, [(px_ - 0.07, -0.25, 0), (px_ + 0.07, -0.25, 0),
                   (px_ + 0.07, -0.25, 2.72), (px_ - 0.07, -0.25, 2.72)],
             "#2c2b27", stroke=INK, sw=0.2)
    # laje do carport (face inferior)
    poly(svg, [(5.05, -5.0, 2.72), (8.35, -5.0, 2.72), (8.35, 0, 2.72), (5.05, 0, 2.72)],
         "url(#soffit)", stroke=INK, sw=0.28)
    # vigas
    for yy in (-4.6, -3.1, -1.6, -0.2):
        poly(svg, [(5.1, yy, 2.70), (8.3, yy, 2.70), (8.3, yy + 0.07, 2.70),
                   (5.1, yy + 0.07, 2.70)], "#a99c88", stroke="none")
    # spots
    for lx in (5.8, 7.6):
        px, py = P(lx, -2.4, 2.69)
        svg.circle(px, py, 1.3, fill="#f7e7c2", stroke="none", opacity=0.9)
    # testeira frontal
    poly(svg, [(5.05, -5.0, 2.72), (8.35, -5.0, 2.72), (8.35, -5.0, 2.92),
               (5.05, -5.0, 2.92)], "#c7bba7", stroke=INK, sw=0.26)
    poly(svg, [(5.05, -5.0, 2.92), (8.35, -5.0, 2.92), (8.35, 0, 2.92), (5.05, 0, 2.92)],
         "#b3a691", stroke="none")
    # pilares dianteiros
    for px_ in (5.18, 8.22):
        poly(svg, [(px_ - 0.075, -4.95, 0), (px_ + 0.075, -4.95, 0),
                   (px_ + 0.075, -4.95, 2.9), (px_ - 0.075, -4.95, 2.9)],
             "#2c2b27", stroke=INK, sw=0.22)
        poly(svg, [(px_ - 0.13, -5.02, 0), (px_ + 0.13, -5.02, 0),
                   (px_ + 0.13, -5.02, 0.14), (px_ - 0.13, -5.02, 0.14)],
             "#b9ae9d", stroke=INK, sw=0.18)
    # banco e vasos no carport (espaço coberto flexível)
    poly(svg, [(5.55, -0.55, 0), (7.15, -0.55, 0), (7.15, -0.22, 0), (5.55, -0.22, 0)],
         "#b9835a", stroke=INK, sw=0.2)
    poly(svg, [(5.55, -0.24, 0.40), (7.15, -0.24, 0.40), (7.15, -0.22, 0.46),
               (5.55, -0.22, 0.46)], "#c18d63", stroke=INK, sw=0.18)
    for bx in (5.68, 7.02):
        poly(svg, [(bx, -0.50, 0), (bx + 0.07, -0.50, 0), (bx + 0.07, -0.50, 0.40),
                   (bx, -0.50, 0.40)], "#8a5f42", stroke=INK, sw=0.15)
    planter(svg, 7.55, -0.75, 0.42, 0.42, 0.38)
    tree(svg, 7.76, -0.54, h=1.5, r=0.32, tone="#7e9470")
    planter(svg, 5.65, -1.05, 0.36, 0.36, 0.32)
    tree(svg, 5.83, -0.87, h=1.2, r=0.27, tone="#8ba07c")

    # =====================================================================
    # paisagismo da frente
    # =====================================================================
    # arbustos e pedras
    for x, y, r, h in [(-0.6, -4.6, 0.45, 0.55), (0.4, -4.9, 0.36, 0.48),
                       (1.6, -4.5, 0.42, 0.5), (2.7, -4.8, 0.34, 0.45),
                       (9.2, -4.7, 0.42, 0.5), (10.5, -4.4, 0.5, 0.6),
                       (11.3, -4.9, 0.34, 0.45), (6.6, -2.4, 0.3, 0.4),
                       (7.4, -2.5, 0.26, 0.35)]:
        shrub(svg, x, y, r, h)
    # pedras
    for x, y, r in [(2.3, -3.0, 0.18), (2.7, -2.7, 0.13), (9.7, -3.2, 0.16)]:
        px, py = P(x, y, 0.06)
        svg.circle(px, py, r * FOCAL / max(depth(x, y, 0), 1), fill="#b3a897",
                   stroke=INK, sw=0.15, opacity=0.9)
    # árvore da esquerda
    tree(svg, -1.9, -2.6, h=3.9, r=1.15, tone="#7e9470")

    # detalhes: luminárias do beiral
    for x in (0.8, 2.6, 6.3):
        px, py = P(x, -2.15, 3.38)
        svg.circle(px, py, 1.1, fill="#f7e6b8", stroke=ACCENT, sw=0.2)

    # cerca viva podada (volume + copa)
    poly(svg, [(-1.4, -5.0, 0.15), (3.5, -5.0, 0.15), (3.5, -5.0, 0.82),
               (-1.4, -5.0, 0.82)], "#63775a", stroke="none")
    poly(svg, [(-1.4, -5.0, 0.82), (3.5, -5.0, 0.82), (3.5, -4.70, 0.86),
               (-1.4, -4.70, 0.86)], "#7e9470", stroke="none")
    poly(svg, [(8.6, -5.0, 0.15), (11.8, -5.0, 0.15), (11.8, -5.0, 0.82),
               (8.6, -5.0, 0.82)], "#63775a", stroke="none")
    poly(svg, [(8.6, -5.0, 0.82), (11.8, -5.0, 0.82), (11.8, -4.70, 0.86),
               (8.6, -4.70, 0.86)], "#7e9470", stroke="none")
    # cerca viva atrás dos muros
    for hx in [(-1.1, -4.9), (-0.3, -4.9), (0.5, -4.9), (1.3, -4.9), (2.1, -4.9),
               (2.9, -4.9), (8.7, -4.9), (9.4, -4.9), (10.1, -4.9), (10.8, -4.9),
               (11.5, -4.9)]:
        shrub(svg, hx[0], hx[1], 0.34, 0.95, tone="#7e9470")
    # sombra do carport no piso
    poly(svg, [(5.2, -5.0, 0.05), (8.3, -5.0, 0.05), (8.3, 0, 0.05), (5.2, 0, 0.05)],
         "#2b2722", stroke="none", opacity=0.07)
    # mureta baixa e portão social
    poly(svg, [(-1.4, -5.45, 0), (3.55, -5.45, 0), (3.55, -5.45, 0.72),
               (-1.4, -5.45, 0.72)], "#cfc4b2", stroke=INK, sw=0.25)
    poly(svg, [(-1.4, -5.45, 0.72), (3.55, -5.45, 0.72), (3.55, -5.45, 0.80),
               (-1.4, -5.45, 0.80)], "#b9ae9d", stroke=INK, sw=0.2)
    # portão de madeira aberto (folha perpendicular ao muro)
    poly(svg, [(3.55, -5.42, 0), (3.63, -5.42, 0), (3.63, -4.42, 0),
               (3.55, -4.42, 0)], "#8d6746", stroke=INK, sw=0.22)
    poly(svg, [(3.63, -5.42, 0), (3.63, -4.42, 0), (3.63, -4.42, 1.18),
               (3.63, -5.42, 1.18)], "#a97955", stroke=INK, sw=0.2)
    yy = -5.30
    while yy < -4.45:
        line3(svg, (3.64, yy, 0.06), (3.64, yy, 1.12), stroke="#6c4a31", sw=0.24)
        yy += 0.14
    line3(svg, (3.64, -5.40, 1.10), (3.64, -4.44, 1.10), stroke="#6c4a31", sw=0.3)
    # postes do portão
    for px_ in (3.49, 4.61):
        poly(svg, [(px_ - 0.06, -5.45, 0), (px_ + 0.06, -5.45, 0),
                   (px_ + 0.06, -5.45, 1.32), (px_ - 0.06, -5.45, 1.32)],
             "#2c2b27", stroke=INK, sw=0.2)
    # mureta direita
    poly(svg, [(8.55, -5.45, 0), (11.8, -5.45, 0), (11.8, -5.45, 0.72),
               (8.55, -5.45, 0.72)], "#cfc4b2", stroke=INK, sw=0.25)
    poly(svg, [(8.55, -5.45, 0.72), (11.8, -5.45, 0.72), (11.8, -5.45, 0.80),
               (8.55, -5.45, 0.80)], "#b9ae9d", stroke=INK, sw=0.2)
    # caixa de correio
    planter(svg, 5.02, -5.36, 0.22, 0.22, 0.78, fill="#b7ab98")
    poly(svg, [(4.98, -5.34, 0.78), (5.28, -5.34, 0.78), (5.28, -5.34, 0.98),
               (4.98, -5.34, 0.98)], "#2c2b27", stroke=INK, sw=0.18)

    # nuvens
    for cx, cy, r in [(62, 42, 5.0), (82, 38, 3.6), (296, 24, 4.4),
                      (352, 78, 3.2), (120, 70, 3.0)]:
        svg.circle(cx, cy, r, fill="#fbf5ea", stroke="none", opacity=0.5)
        svg.circle(cx + r * 0.85, cy + 0.8, r * 0.66, fill="#fbf5ea", stroke="none",
                   opacity=0.45)

    # texto editorial
    svg.text(18, 284, "CASA BASE  •  PERSPECTIVA 3D  •  FACHADA SUL  •  ESTUDO", size=2.4,
             fill=DIM, family=MONO, ls=0.22)
    svg.text(402, 284, "2026", size=2.4, fill=DIM, family=MONO, anchor="end")
    svg.text(18, 291, "Rua, calçada, pátio recuado, varanda perimetral e carport. Medidas em metros.",
             size=1.6, fill=DIM, opacity=0.9)

    os.makedirs(OUT, exist_ok=True)
    svg.save(os.path.join(OUT, "perspectiva-3d.svg"))
    print("ok perspectiva-3d.svg")


if __name__ == "__main__":
    main()
