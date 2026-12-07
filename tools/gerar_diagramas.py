#!/usr/bin/env python3
"""Diagramas didáticos para o Manual de Obra da Casa Base."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from svgkit import SVG, INK, PAPER, DIM, LINE, ACCENT, GLASS, WOOD, GREEN, MONO, SERIF

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "projeto", "diagramas")
SITE = os.path.join(ROOT, "site", "assets", "svg")


def frame(num, title, sub):
    svg = SVG(220, 150)
    svg.rect(7, 7, 206, 136, fill="none", stroke=INK, sw=0.4)
    svg.line(7, 25, 213, 25, stroke=INK, sw=0.3)
    svg.text(12, 14, num, size=4.0, fill=ACCENT, weight=700, family=MONO)
    svg.text(24, 14, title.upper(), size=2.99, weight=700, ls=0.2)
    svg.text(12, 21, sub, size=2.02, fill=DIM)
    svg.text(208, 14, "ESQUEMÁTICO", size=1.69, anchor="end", fill=DIM,
             family=MONO)
    svg.text(12, 139, "CASA BASE  •  MANUAL DE OBRA  •  MEDIDAS EM METROS",
             size=1.69, fill=DIM, family=MONO)
    return svg


def note(svg, text, y=132):
    svg.text(12, y, text, size=1.89, fill=DIM)


def dim_h(svg, x1, x2, y, label, color=DIM):
    svg.line(x1, y, x2, y, stroke=color, sw=0.2)
    svg.line(x1, y - 1.2, x1, y + 1.2, stroke=color, sw=0.2)
    svg.line(x2, y - 1.2, x2, y + 1.2, stroke=color, sw=0.2)
    svg.text((x1 + x2) / 2, y - 1.6, label, size=1.95, anchor="middle",
             fill=color, family=MONO)


def dim_v(svg, y1, y2, x, label, color=DIM):
    svg.line(x, y1, x, y2, stroke=color, sw=0.2)
    svg.line(x - 1.2, y1, x + 1.2, y1, stroke=color, sw=0.2)
    svg.line(x - 1.2, y2, x + 1.2, y2, stroke=color, sw=0.2)
    svg.text(x - 1.8, (y1 + y2) / 2, label, size=1.95, anchor="middle",
             fill=color, family=MONO,
             transform=f"rotate(-90 {x-1.8:.2f} {(y1+y2)/2:.2f})")


def d01():
    svg = frame("01", "Replanteio e esquadro 3-4-5", "Marcar a casa no lote antes de escavar")
    # lote
    svg.rect(25, 35, 110, 88, fill="#f3eadb", stroke=INK, sw=0.4)
    svg.rect(38, 47, 82, 64, fill="#e7dfd0", stroke=ACCENT, sw=0.45, dash="2 1")
    # triangulo 3-4-5 no canto
    p0 = (38, 101)
    p1 = (68, 101)
    p2 = (68, 69)
    svg.poly([p0, p1, p2], fill="none", stroke=ACCENT, sw=0.7)
    svg.text(52, 98, "3 m", size=1.43, anchor="middle", fill=ACCENT, family=MONO)
    svg.text(70, 86, "4 m", size=1.43, fill=ACCENT, family=MONO,
             transform="rotate(-90 70 86)")
    svg.text(53, 83, "5 m", size=1.43, anchor="middle", fill=ACCENT, family=MONO,
             transform="rotate(-33 53 83)")
    # estacas
    for x, y in [p0, p1, p2, (120, 101), (120, 47), (38, 47)]:
        svg.circle(x, y, 1.2, fill=INK)
        svg.text(x + 1.5, y - 1.5, "P", size=1.37, fill=DIM, family=MONO)
    # linhas
    svg.line(38, 101, 120, 101, stroke=INK, sw=0.35, dash="2 1")
    svg.line(120, 101, 120, 47, stroke=INK, sw=0.35, dash="2 1")
    # textos
    svg.text(78, 38, "LOTE 12 × 24 m", size=2.08, anchor="middle", weight=700)
    svg.text(79, 42, "recuos e casa locados com linha de nylon", size=1.62,
             anchor="middle", fill=DIM)
    svg.text(130, 70, "gabarito\nde madeira", size=1.76, fill=DIM)
    svg.line(126, 70, 120, 92, stroke=DIM, sw=0.25)
    svg.text(130, 95, "conferir as\ndiagonais", size=1.62, fill=DIM)
    svg.line(126, 95, 120, 101, stroke=DIM, sw=0.25)
    note(svg, "3-4-5: o esquadro nasce do triângulo. Meça 3 m em uma linha, 4 m na outra e ajuste até a diagonal dar 5 m.")
    svg.save(os.path.join(OUT, "d01-replanteio.svg"))


def d02():
    svg = frame("02", "Nível de mangueira e laser", "Transferir a cota de piso para todos os cantos")
    # duas estacas
    for x in (35, 165):
        svg.rect(x - 2, 55, 4, 65, fill="#d8cbb6", stroke=INK, sw=0.3)
        svg.line(x - 8, 55, x + 8, 55, stroke=INK, sw=0.4)
    # mangueira
    svg.path("M 35 60 C 70 95, 130 95, 165 60", fill="none", stroke=GLASS, sw=1.0)
    svg.path("M 35 64 C 70 99, 130 99, 165 64", fill="none", stroke=GLASS, sw=0.3)
    # niveis
    for x in (35, 165):
        svg.line(x - 10, 58, x + 10, 58, stroke=WATER if False else GLASS, sw=0.6)
        svg.line(x - 10, 62, x + 10, 62, stroke=GLASS, sw=0.3)
        svg.text(x, 52, "mesmo nível", size=1.56, anchor="middle", fill=GLASS,
                 family=MONO)
    # laser
    svg.rect(85, 70, 30, 10, fill=PAPER, stroke=INK, sw=0.3)
    svg.text(100, 75, "LASER", size=1.56, anchor="middle", family=MONO)
    svg.line(100, 80, 100, 115, stroke=ACCENT, sw=0.25, dash="1 1")
    svg.line(20, 115, 190, 115, stroke=ACCENT, sw=0.6)
    svg.text(105, 113, "cota de piso 0,00", size=1.69, fill=ACCENT, family=MONO)
    # datum
    svg.line(20, 105, 195, 105, stroke=DIM, sw=0.3, dash="2 1")
    svg.text(198, 105, "terreno", size=1.56, fill=DIM, family=MONO)
    note(svg, "A mangueira funciona mesmo sem laser: a água sempre fica no mesmo nível. Marque a cota em todas as estacas antes de escavar.")
    svg.save(os.path.join(OUT, "d02-nivel.svg"))


def d03():
    svg = frame("03", "Radier: camadas e borda", "Fundação e contrapiso em uma só peça")
    x0, x1 = 28, 150
    # seção: solo, brita, lona, radier, piso
    svg.rect(x0, 108, x1 - x0, 12, fill="#c9b9a5", stroke="none")
    svg.rect(x0, 100, x1 - x0, 8, fill="#b9ada0", stroke=INK, sw=0.2)
    svg.line(x0, 99.2, x1, 99.2, stroke=ACCENT, sw=0.6)
    svg.rect(x0, 85, x1 - x0, 14, fill="#cfc6b8", stroke=INK, sw=0.3)
    svg.rect(x0, 82, x1 - x0, 3, fill="#e9e3d7", stroke=INK, sw=0.2)
    # cinta de borda
    svg.rect(x0, 72, 14, 27, fill="#b9ada0", stroke=INK, sw=0.3)
    # tela
    svg.line(x0 + 14, 91, x1 - 2, 91, stroke=DIM, sw=0.4, dash="1 1")
    # sleeve
    svg.rect(100, 80, 6, 18, fill=PAPER, stroke=ACCENT, sw=0.4)
    # labels
    labels = [
        (115, "solo compactado"), (104, "brita 10 cm"), (97, "lona 200 µm"),
        (89, "radier 12 cm + tela"), (82, "piso polido"),
    ]
    for y, label in labels:
        svg.line(x1, y, x1 + 8, y, stroke=DIM, sw=0.2)
        svg.text(x1 + 10, y, label, size=1.49, fill=DIM)
    svg.text(x0 + 17, 76, "cinta 20×30", size=1.3, fill=DIM)
    svg.text(108, 78, "sleeve", size=1.3, fill=ACCENT, family=MONO)
    # cotas
    dim_v(svg, 82, 85, 22, "0,03")
    dim_v(svg, 85, 99, 22, "0,12")
    note(svg, "Compacte o solo, espalhe brita, proteja com lona, monte a cinta de borda e só então concretar. Deixe tubos e sleeves antes.")
    svg.save(os.path.join(OUT, "d03-radier.svg"))


def d04():
    svg = frame("04", "Traço de concreto e argamassa", "Medir por volume, nunca ‘no olho’")
    # caixas
    for x, label, color in [(30, "1 cimento", "#b9ada0"), (62, "2 areia", "#d8cbb6"),
                             (94, "3 brita", "#9f9587")]:
        svg.rect(x, 48, 24, 20, fill=color, stroke=INK, sw=0.3)
        svg.text(x + 12, 58, label, size=1.56, anchor="middle")
    svg.text(130, 58, "= concreto 25 MPa", size=1.82, fill=ACCENT, weight=700)
    svg.text(30, 76, "Traço 1:2:3 em volume (cimento : areia : brita). Água só o suficiente.", size=1.69, fill=DIM)
    # slump
    svg.poly([(36, 112), (46, 92), (58, 92), (68, 112)], fill="#d8cbb6", stroke=INK, sw=0.3)
    svg.text(52, 116, "slump 8–12 cm", size=1.56, anchor="middle", fill=DIM, family=MONO)
    # agua
    svg.line(82, 98, 82, 108, stroke=GLASS, sw=0.8)
    svg.text(88, 103, "não adicione água\npara ‘amolecer’", size=1.56, fill=ACCENT)
    # argamassa
    svg.rect(130, 92, 30, 20, fill="#e9e3d7", stroke=INK, sw=0.3)
    svg.text(145, 100, "AC-II", size=1.69, anchor="middle", weight=700)
    svg.text(145, 104, "assentamento", size=1.37, anchor="middle", fill=DIM)
    note(svg, "Use caixa de medida (lata de 18 L ou padiola). O traço 1:2:3 é referência; o projeto estrutural define a resistência e o consumo.")
    svg.save(os.path.join(OUT, "d04-concreto.svg"))


def d05():
    svg = frame("05", "Primeira fiada e amarração", "A primeira fiada é a régua da casa")
    # parede em elevação
    x0, y0 = 24, 95
    for row in range(3):
        for col in range(8):
            x = x0 + col * 20 + (10 if row % 2 else 0)
            if x + 20 > 150:
                continue
            svg.rect(x, y0 - row * 10, 20, 10, fill="#e9e3d7", stroke=INK, sw=0.25)
    # canto
    svg.rect(24, 65, 20, 40, fill="#d8cbb6", stroke=ACCENT, sw=0.5)
    svg.text(34, 60, "canto", size=1.56, anchor="middle", fill=ACCENT, family=MONO)
    # linha
    svg.line(24, 104, 150, 104, stroke=ACCENT, sw=0.4, dash="2 1")
    svg.text(150, 108, "linha", size=1.56, fill=ACCENT, family=MONO)
    # escantilhao
    svg.line(158, 55, 158, 105, stroke=INK, sw=0.5)
    for z in range(0, 11):
        svg.line(158, 105 - z * 5, 164, 105 - z * 5, stroke=DIM, sw=0.2)
    svg.text(166, 66, "escantilhão", size=1.43, fill=DIM)
    svg.text(166, 70, "altura 19 cm", size=1.37, fill=DIM, family=MONO)
    note(svg, "Comece pelos cantos, estique a linha e confira o esquadro. Bloco 14×19×39 com junta de 1 cm; amarre as fiadas alternando.")
    svg.save(os.path.join(OUT, "d05-primeira-fiada.svg"))


def d06():
    svg = frame("06", "Prumo, nível e esquadro", "Três conferências em cada fiada")
    # parede em corte
    svg.rect(55, 40, 14, 75, fill="#d8cbb6", stroke=INK, sw=0.3)
    svg.line(50, 40, 50, 115, stroke=ACCENT, sw=0.4)
    svg.text(46, 77, "prumo", size=1.56, anchor="middle", fill=ACCENT,
             family=MONO, transform="rotate(-90 46 77)")
    svg.line(40, 48, 72, 48, stroke=INK, sw=0.35, dash="1 1")
    svg.text(76, 48, "nível", size=1.56, fill=DIM, family=MONO)
    svg.line(72, 112, 72, 118, stroke=INK, sw=0.3)
    # esquadro
    svg.poly([(100, 112), (140, 112), (140, 72)], fill="none", stroke=INK, sw=0.4)
    svg.rect(100, 72, 40, 40, fill="none", stroke=DIM, sw=0.25, dash="1 1")
    svg.text(120, 116, "esquadro 3-4-5", size=1.56, anchor="middle", fill=DIM)
    # tolerância
    svg.text(100, 52, "tolerância prática", size=1.82, weight=700)
    svg.text(100, 57, "prumo ±3 mm/m", size=1.56, fill=DIM, family=MONO)
    svg.text(100, 61, "nível ±3 mm/m", size=1.56, fill=DIM, family=MONO)
    svg.text(100, 65, "esquadro ±5 mm", size=1.56, fill=DIM, family=MONO)
    note(svg, "Prumo de face, nível de bolha e trena. O olho não substitui o instrumento; corrija antes de subir a próxima fiada.")
    svg.save(os.path.join(OUT, "d06-prumo.svg"))


def d07():
    svg = frame("07", "Cintas, vergas e graute", "Abertura pede reforço; topo pede cinta")
    # parede
    svg.rect(25, 45, 120, 65, fill="#e9e3d7", stroke=INK, sw=0.3)
    # abertura
    svg.rect(55, 75, 28, 35, fill=PAPER, stroke=INK, sw=0.35)
    # verga
    svg.rect(50, 68, 38, 7, fill="#b9ada0", stroke=INK, sw=0.3)
    svg.text(69, 64, "verga", size=1.56, anchor="middle", fill=ACCENT, family=MONO)
    # contraverga
    svg.rect(50, 108, 38, 5, fill="#b9ada0", stroke=INK, sw=0.3)
    svg.text(69, 117, "contraverga", size=1.43, anchor="middle", fill=DIM, family=MONO)
    # cinta topo
    svg.rect(25, 38, 120, 7, fill="#b9ada0", stroke=INK, sw=0.3)
    svg.text(85, 34, "cinta de amarração no topo", size=1.56, anchor="middle",
             fill=ACCENT, family=MONO)
    # graute
    svg.rect(40, 45, 8, 65, fill="#cfc6b8", stroke=ACCENT, sw=0.35)
    svg.text(30, 55, "graute", size=1.43, fill=ACCENT, family=MONO,
             transform="rotate(-90 30 55)")
    note(svg, "Graute nos cantos, encontros e laterais das aberturas. Verga e contraverga com armadura conforme o projeto; cinta contínua no topo.")
    svg.save(os.path.join(OUT, "d07-cinta-verga.svg"))


def d08():
    svg = frame("08", "Instalações na parede estrutural", "Tudo previsto antes de levantar")
    # parede
    svg.rect(30, 40, 100, 75, fill="#e9e3d7", stroke=INK, sw=0.3)
    # shaft
    svg.rect(50, 40, 18, 75, fill="#d8cbb6", stroke=ACCENT, sw=0.4)
    svg.text(59, 38, "SHAFT", size=1.43, anchor="middle", fill=ACCENT, family=MONO)
    # eletroduto vertical
    svg.line(59, 55, 59, 110, stroke=GLASS, sw=0.7)
    svg.rect(54, 60, 10, 8, fill=PAPER, stroke=GLASS, sw=0.3)
    svg.text(68, 64, "caixa", size=1.3, fill=GLASS, family=MONO)
    # tubo horizontal no radier
    svg.line(40, 105, 140, 105, stroke=WOOD, sw=0.7)
    svg.text(100, 102, "tubo no radier", size=1.43, fill=WOOD, family=MONO)
    # proibido corte horizontal
    svg.line(95, 55, 135, 55, stroke=ACCENT, sw=0.8)
    svg.text(115, 52, "NÃO cortar horizontal", size=1.43, anchor="middle",
             fill=ACCENT, family=MONO)
    # caixa
    svg.rect(110, 72, 12, 12, fill=PAPER, stroke=GLASS, sw=0.35)
    svg.text(116, 78, "T", size=1.56, anchor="middle", fill=GLASS, family=MONO)
    note(svg, "Na alvenaria estrutural, conduíte e tubo sobem por células grauteadas ou shaft; o horizontal vai no radier ou no forro.")
    svg.save(os.path.join(OUT, "d08-instalacoes.svg"))


def d09():
    svg = frame("09", "Cobertura: apoio, transpasse e fixação", "Telha leve exige estrutura e fixação corretas")
    # corte inclinado
    svg.poly([(20, 100), (200, 65), (200, 72), (20, 107)], fill="#d8cbb6", stroke=INK, sw=0.35)
    # terças
    for x in (45, 80, 115, 150):
        svg.rect(x, 92 - (x - 20) * 0.19, 6, 5, fill=INK)
        svg.text(x + 3, 88 - (x - 20) * 0.19, "terça", size=1.23, anchor="middle",
                 fill=DIM, family=MONO)
    # parafusos
    for x in (55, 90, 125, 160):
        y = 96 - (x - 20) * 0.19
        svg.circle(x, y, 0.9, fill=ACCENT)
        svg.line(x, y - 4, x, y, stroke=ACCENT, sw=0.3)
    svg.text(120, 54, "parafuso com vedação\nno alto da onda", size=1.43, fill=ACCENT)
    # transpasse
    svg.line(75, 84, 75, 96, stroke=INK, sw=0.4)
    svg.text(78, 88, "transpasse", size=1.43, fill=DIM)
    # cumeeira
    svg.poly([(180, 64), (200, 61), (200, 68), (180, 71)], fill="#b9ada0", stroke=INK, sw=0.3)
    svg.text(185, 57, "cumeeira ventilada", size=1.3, fill=DIM, family=MONO)
    note(svg, "Siga o manual da telha: transpasse lateral e longitudinal, parafuso no alto da onda, arruela de vedação e estrutura calculada para vento.")
    svg.save(os.path.join(OUT, "d09-cobertura.svg"))


def d10():
    svg = frame("10", "Beiral, calha e rufo", "A água deve sair da casa, não entrar")
    # parede
    svg.rect(45, 55, 10, 55, fill="#d8cbb6", stroke=INK, sw=0.3)
    # telhado
    svg.poly([(20, 55), (55, 45), (55, 50), (20, 60)], fill="#cfc2ad", stroke=INK, sw=0.3)
    # calha
    svg.path("M 18 52 L 14 57 L 14 62 L 18 62", fill="none", stroke=GLASS, sw=1.1)
    # condutor
    svg.line(15, 62, 15, 105, stroke=GLASS, sw=1.0)
    # rufo
    svg.line(45, 50, 55, 45, stroke=ACCENT, sw=1.0)
    svg.text(58, 47, "rufo", size=1.43, fill=ACCENT, family=MONO)
    # forro
    svg.line(55, 70, 190, 58, stroke=INK, sw=0.35)
    svg.text(125, 66, "forro + isolamento", size=1.43, fill=DIM, family=MONO)
    # tela
    for i in range(8):
        svg.line(55 + i * 2, 52, 55 + i * 2, 58, stroke=DIM, sw=0.2)
    svg.text(70, 49, "tela antivoo", size=1.3, fill=DIM, family=MONO)
    note(svg, "Beiral de 1,20 m protege a parede. Calha com caimento, rufo no encontro e condutor que descarrega longe da fundação.")
    svg.save(os.path.join(OUT, "d10-calha.svg"))


def d11():
    svg = frame("11", "Impermeabilização de banheiro", "Caimento, reforço e teste")
    # planta
    svg.rect(35, 42, 110, 70, fill="#eef0ea", stroke=INK, sw=0.35)
    # box
    svg.rect(95, 42, 50, 45, fill="none", stroke=GLASS, sw=0.5)
    svg.text(120, 62, "BOX", size=1.56, anchor="middle", fill=GLASS, family=MONO)
    # ralo
    svg.circle(120, 100, 3, fill=SEWER if False else "#7a5a3e")
    svg.text(120, 106, "ralo", size=1.3, anchor="middle", fill=DIM, family=MONO)
    # caimento
    for x, y in [(55, 70), (70, 80), (85, 90)]:
        svg.line(x, y, 116, 98, stroke=GLASS, sw=0.25)
    # upstand
    svg.line(40, 47, 140, 47, stroke=ACCENT, sw=0.8)
    svg.text(50, 44, "membrana sobe 30 cm", size=1.3, fill=ACCENT, family=MONO)
    # teste
    svg.text(35, 120, "lâmina de água 72 h", size=1.69, fill=ACCENT, weight=700)
    note(svg, "Piso com 1% para o ralo, cantos e tubos reforçados com tela, membrana subindo 1,80 m no box. Só assente o piso depois do teste.")
    svg.save(os.path.join(OUT, "d11-impermeabilizacao.svg"))


def d12():
    svg = frame("12", "Esgoto: caimento e ventilação", "2% de caimento; 100 mm para vaso")
    # tubo inclinado
    svg.line(30, 55, 180, 75, stroke="#7a5a3e", sw=1.2)
    svg.text(60, 49, "2% de caimento", size=1.69, fill="#7a5a3e", family=MONO)
    # caixas
    for x, y, label in [(30, 55, "caixa"), (100, 65, "inspeção"), (180, 75, "destino")]:
        svg.rect(x - 6, y - 6, 12, 12, fill="#f0e6d6", stroke="#7a5a3e", sw=0.35)
        svg.text(x, y + 12, label, size=1.3, anchor="middle", fill=DIM, family=MONO)
    # ventilação
    svg.line(100, 65, 100, 30, stroke=INK, sw=0.6)
    svg.text(104, 34, "tubo de ventilação\nacima da cobertura", size=1.3, fill=DIM)
    # seta
    svg.line(150, 72, 170, 74, stroke=ACCENT, sw=0.4)
    note(svg, "Caimento constante, sem contra-inclinação. Caixa de inspeção em mudanças de direção e ventilação para não retornar cheiro.")
    svg.save(os.path.join(OUT, "d12-esgoto.svg"))


def d13():
    svg = frame("13", "Infra de ar-condicionado", "Sleeve, linha, dreno e energia")
    # parede
    svg.rect(25, 40, 10, 70, fill="#d8cbb6", stroke=INK, sw=0.3)
    # sleeve
    svg.rect(25, 58, 10, 8, fill=PAPER, stroke=ACCENT, sw=0.4)
    svg.text(38, 60, "sleeve 70 mm\ncom caimento", size=1.3, fill=ACCENT)
    # linha
    svg.line(35, 62, 85, 62, stroke=ACCENT, sw=0.7, dash="1 1")
    svg.line(85, 62, 85, 85, stroke=ACCENT, sw=0.7, dash="1 1")
    # dreno
    svg.line(35, 70, 80, 70, stroke=ACD if 'ACD' in globals() else "#7b5ea7", sw=0.5, dash="0.8 0.8")
    # elétrica
    svg.line(35, 52, 70, 52, stroke=GLASS, sw=0.4, dash="0.8 0.8")
    svg.rect(70, 48, 7, 7, fill=PAPER, stroke=GLASS, sw=0.3)
    # condensadora
    svg.rect(120, 78, 55, 30, fill="none", stroke=ACCENT, sw=0.45, dash="1 1")
    svg.text(147, 90, "CONDENSADORA", size=1.43, anchor="middle", fill=ACCENT,
             family=MONO)
    svg.text(147, 95, "30 cm de folga", size=1.3, anchor="middle", fill=DIM,
             family=MONO)
    # evaporadora
    svg.rect(80, 42, 40, 10, fill="none", stroke=ACCENT, sw=0.4)
    svg.text(100, 39, "evaporadora", size=1.3, anchor="middle", fill=ACCENT)
    note(svg, "Tudo antes do forro: sleeve, linha 1/4 + 3/8, dreno 25 mm com 1%, eletroduto e circuito 220 V dedicado.")
    svg.save(os.path.join(OUT, "d13-ac.svg"))


def d14():
    svg = frame("14", "Alturas de tomadas e interruptores", "Padronize para não quebrar depois")
    # parede
    svg.rect(40, 35, 120, 90, fill="#e9e3d7", stroke=INK, sw=0.3)
    # linhas
    for y, label in [(112, "0,30 m"), (92, "1,10 m"), (84, "1,30 m"), (52, "2,20 m")]:
        svg.line(35, y, 105, y, stroke=DIM, sw=0.25, dash="1 1")
        svg.text(28, y, label, size=1.43, anchor="end", fill=DIM, family=MONO)
    # tomadas
    for y in (112, 92, 84, 52):
        svg.rect(58, y - 2, 8, 4, fill=PAPER, stroke=GLASS, sw=0.35)
    svg.text(72, 110, "tomada geral", size=1.3, fill=DIM)
    svg.text(72, 90, "bancada / serviço", size=1.3, fill=DIM)
    svg.text(72, 82, "TV / rack", size=1.3, fill=DIM)
    svg.text(72, 50, "ar-condicionado", size=1.3, fill=ACCENT)
    # interruptor
    svg.circle(140, 92, 2.2, fill=PAPER, stroke=INK, sw=0.35)
    svg.text(146, 92, "interruptor 1,10 m", size=1.3, fill=DIM)
    note(svg, "Deixe tomadas nos quatro cantos dos ambientes, preveja AC, rede, TV e pontos externos. Alturas conferidas no projeto elétrico.")
    svg.save(os.path.join(OUT, "d14-tomadas.svg"))


def d15():
    svg = frame("15", "Piso: assentamento e juntas", "Comece pelo layout, não pela primeira peça")
    # planta
    svg.rect(30, 40, 120, 75, fill="#eef0ea", stroke=INK, sw=0.35)
    for x in range(35, 150, 15):
        svg.line(x, 40, x, 115, stroke=LINE, sw=0.25)
    for y in range(45, 115, 15):
        svg.line(30, y, 150, y, stroke=LINE, sw=0.25)
    # juntas
    svg.line(30, 115, 150, 115, stroke=ACCENT, sw=0.8)
    svg.text(90, 120, "junta de dilatação", size=1.3, anchor="middle",
             fill=ACCENT, family=MONO)
    # argamassa
    svg.rect(160, 48, 35, 30, fill="#d8cbb6", stroke=INK, sw=0.3)
    svg.text(177, 62, "argamassa\ncolante", size=1.3, anchor="middle", fill=DIM)
    svg.text(177, 68, "desempenadeira\ndentada", size=1.3, anchor="middle", fill=DIM)
    note(svg, "Marque o layout, deixe juntas de 2–3 mm, respeite a dilatação e use o mesmo rejunte. Não assente sobre piso sujo ou solto.")
    svg.save(os.path.join(OUT, "d15-piso.svg"))


def d16():
    svg = frame("16", "Pintura: sistema completo", "Preparar é 70% do resultado")
    # parede em corte
    svg.rect(30, 50, 120, 55, fill="#d8cbb6", stroke=INK, sw=0.35)
    # camadas
    for x, color, label in [(35, "#e9e3d7", "massa"), (60, "#f7f2e7", "selador"),
                             (90, "#cfc6b8", "tinta 1"), (115, "#c9c3b7", "tinta 2")]:
        svg.rect(x, 50, 14, 55, fill=color, stroke=INK, sw=0.2)
    svg.text(30, 60, "parede", size=1.3, fill=DIM)
    # rolo
    svg.rect(160, 55, 8, 22, fill=WOOD, stroke=INK, sw=0.3)
    svg.line(168, 66, 185, 66, stroke=INK, sw=0.4)
    svg.text(176, 82, "rolo", size=1.3, anchor="middle", fill=DIM)
    note(svg, "Limpe, corrija trincas, aplique selador, massa fina, lixe, limpe o pó e faça duas demãos. Tinta premium rende mais e dura mais.")
    svg.save(os.path.join(OUT, "d16-pintura.svg"))


def d17():
    svg = frame("17", "Instalação de esquadria", "Prumo, flashing e vedação")
    # parede
    svg.rect(30, 40, 15, 75, fill="#d8cbb6", stroke=INK, sw=0.3)
    svg.rect(150, 40, 15, 75, fill="#d8cbb6", stroke=INK, sw=0.3)
    # janela
    svg.rect(45, 55, 105, 45, fill="#c7d7d8", stroke=INK, sw=0.35)
    svg.line(97, 55, 97, 100, stroke=INK, sw=0.3)
    # flashing
    svg.poly([(45, 100), (150, 100), (150, 104), (45, 104)], fill="#b9ada0",
             stroke=INK, sw=0.25)
    # silicone
    svg.line(45, 55, 45, 100, stroke=ACCENT, sw=0.6)
    svg.text(52, 52, "silicone / fita", size=1.3, fill=ACCENT, family=MONO)
    # cunhas
    for x in (55, 140):
        svg.poly([(x, 102), (x + 4, 102), (x + 4, 106), (x, 106)], fill=WOOD,
                 stroke=INK, sw=0.2)
    note(svg, "Esquadria boa mal instalada vaza. Confira prumo, nível, cunhas, flashing, silicone e drenagem do batente.")
    svg.save(os.path.join(OUT, "d17-esquadria.svg"))


def d18():
    svg = frame("18", "Canteiro limpo e organizado", "Cada material no seu lugar")
    # lote
    svg.rect(20, 35, 100, 90, fill="#e7eadb", stroke=INK, sw=0.35)
    # barracao
    svg.rect(25, 40, 22, 18, fill="#d8cbb6", stroke=INK, sw=0.3)
    svg.text(36, 50, "barracão", size=1.3, anchor="middle", fill=DIM)
    # baias
    svg.rect(55, 40, 22, 18, fill="#c9bda9", stroke=INK, sw=0.25)
    svg.text(66, 50, "areia", size=1.3, anchor="middle", fill=DIM)
    svg.rect(80, 40, 22, 18, fill="#9f9587", stroke=INK, sw=0.25)
    svg.text(91, 50, "brita", size=1.3, anchor="middle", fill=PAPER)
    # blocos
    for i in range(3):
        svg.rect(110, 40 + i * 6, 8, 5, fill="#d8cbb6", stroke=INK, sw=0.2)
    # caçamba
    svg.rect(25, 100, 25, 15, fill="#b9ada0", stroke=INK, sw=0.3)
    svg.text(37, 108, "entulho", size=1.3, anchor="middle", fill=DIM)
    # acesso
    svg.line(55, 130, 120, 130, stroke=ACCENT, sw=0.8)
    svg.text(88, 127, "acesso / portão 3 m", size=1.3, anchor="middle",
             fill=ACCENT, family=MONO)
    # água/energia
    svg.circle(45, 80, 3, fill=GLASS, stroke=INK, sw=0.25)
    svg.text(50, 81, "água", size=1.3, fill=GLASS, family=MONO)
    svg.rect(85, 75, 8, 8, fill=PAPER, stroke=ACCENT, sw=0.3)
    svg.text(97, 80, "energia + DR", size=1.3, fill=ACCENT, family=MONO)
    note(svg, "Separe areia, brita, blocos e entulho. Material coberto, piso limpo, acesso livre e caçamba longe do vento.")
    svg.save(os.path.join(OUT, "d18-canteiro.svg"))


def d19():
    svg = frame("19", "Trabalho em altura", "Cinto, linha de vida e base firme")
    # telhado
    svg.poly([(25, 80), (110, 45), (195, 80)], fill="none", stroke=INK, sw=0.4)
    # linha de vida
    svg.line(25, 78, 195, 78, stroke=ACCENT, sw=0.7)
    svg.text(110, 74, "linha de vida", size=1.43, anchor="middle", fill=ACCENT,
             family=MONO)
    # trabalhador
    svg.circle(95, 62, 5, fill="none", stroke=INK, sw=0.35)
    svg.line(95, 67, 95, 82, stroke=INK, sw=0.5)
    svg.line(95, 72, 85, 80, stroke=INK, sw=0.4)
    svg.line(95, 72, 105, 80, stroke=INK, sw=0.4)
    svg.line(95, 78, 90, 90, stroke=INK, sw=0.4)
    svg.line(95, 78, 100, 90, stroke=INK, sw=0.4)
    svg.line(95, 70, 95, 78, stroke=ACCENT, sw=0.6, dash="1 0.8")
    # escada
    svg.line(140, 80, 150, 125, stroke=INK, sw=0.5)
    svg.line(155, 80, 165, 125, stroke=INK, sw=0.5)
    for i in range(5):
        y = 88 + i * 8
        svg.line(142 + i * 2, y, 157 + i * 2, y, stroke=INK, sw=0.3)
    note(svg, "Ninguém sobe no telhado sem cinto tipo paraquedista, talabarte e linha de vida. Escada firme, base nivelada e sapata antiderrapante.")
    svg.save(os.path.join(OUT, "d19-seguranca.svg"))


def d20():
    svg = frame("20", "Cronograma de obra", "O caminho crítico manda")
    # gantt
    x0, y0, w = 55, 42, 140
    phases = [
        ("Projeto", 0, 2, "#b9ada0"), ("Radier", 2, 3, "#cfc6b8"),
        ("Alvenaria", 3, 5, "#d8cbb6"), ("Cobertura", 5, 6, "#a9744f"),
        ("Instalações", 6, 8, "#6d8992"), ("Impermeab.", 8, 9, "#7b5ea7"),
        ("Acabamentos", 9, 12, "#b4552d"), ("Exterior", 12, 13, "#58644f"),
    ]
    for i, (name, start, end, color) in enumerate(phases):
        y = y0 + i * 10
        svg.text(50, y + 3, name, size=1.56, anchor="end", fill=DIM)
        svg.rect(x0 + start * 10, y, (end - start) * 10, 5, fill=color, stroke="none")
    for m in range(0, 14):
        svg.line(x0 + m * 10, y0 - 3, x0 + m * 10, y0 + 87, stroke=LINE, sw=0.15)
        if m % 2 == 0:
            svg.text(x0 + m * 10, y0 - 5, str(m), size=1.17, anchor="middle",
                     fill=DIM, family=MONO)
    svg.text(x0 + 70, y0 + 92, "meses", size=1.3, anchor="middle", fill=DIM,
             family=MONO)
    note(svg, "Radier → alvenaria → cobertura é o caminho crítico. Atrasar telhado atrasa tudo. Acabamento não começa antes de impermeabilizar.")
    svg.save(os.path.join(OUT, "d20-cronograma.svg"))


def d21():
    svg = frame("21", "Banheiro de 9,10 m²", "Banheira, box, vaso e bancada dupla")
    x0, y0, w, h = 44, 40, 128, 88
    svg.rect(x0, y0, w, h, fill="#eef0ea", stroke=INK, sw=0.4)
    # paredes
    svg.rect(x0, y0, w, 1.6, fill=INK)
    svg.rect(x0, y0 + h - 1.6, w, 1.6, fill=INK)
    svg.rect(x0, y0, 1.6, h, fill=INK)
    svg.rect(x0 + w - 1.6, y0, 1.6, h, fill=INK)
    # banheira 1,75 x 0,80
    bx, by, bw, bh = x0 + 52, y0 + 6, 69, 28
    svg.rect(bx, by, bw, bh, fill="#f7f2e7", stroke=LINE, sw=0.4, rx=3)
    svg.text(bx + bw / 2, by - 3, "BANHEIRA 1,75 × 0,80", size=1.6,
             anchor="middle", fill=DIM, family=MONO)
    # box 1,20 x 1,20
    sx, sy, sw_, sh = x0 + 76, y0 + 42, 43, 40
    svg.rect(sx, sy, sw_, sh, fill="none", stroke=GLASS, sw=0.55)
    svg.line(sx, sy, sx + sw_, sy + sh, stroke=GLASS, sw=0.22, dash="0.8 0.7")
    svg.text(sx + 2, sy + 6, "BOX", size=1.5, fill=GLASS, family=MONO)
    svg.text(sx + 2, sy + 11, "1,20 × 1,20", size=1.25, fill=GLASS, family=MONO)
    # vaso
    vx, vy = x0 + 57, y0 + 50
    svg.rect(vx, vy, 15, 23, fill="#f7f2e7", stroke=LINE, sw=0.35)
    svg.circle(vx + 7.5, vy + 8, 5, fill="none", stroke=LINE, sw=0.3)
    svg.text(vx + 7.5, vy + 27, "VASO", size=1.35, anchor="middle", fill=DIM, family=MONO)
    # bancada dupla
    dx, dy, dw, dh = x0 + 4, y0 + 56, 46, 20
    svg.rect(dx, dy, dw, dh, fill="#f7f2e7", stroke=LINE, sw=0.35)
    for cx in (dx + 13, dx + 33):
        svg.circle(cx, dy + 10, 5, fill="none", stroke=GLASS, sw=0.3)
    svg.text(dx + dw / 2, dy + 25, "BANCADA DUPLA", size=1.35, anchor="middle",
             fill=DIM, family=MONO)
    # porta e janela
    svg.line(x0, y0 + 22, x0, y0 + 38, stroke=PAPER, sw=3.2)
    svg.line(x0 + 1.6, y0 + 38, x0 + 16, y0 + 38, stroke=DIM, sw=0.5)
    svg.text(x0 + 5, y0 + 19, "PORTA", size=1.3, fill=DIM, family=MONO)
    svg.rect(x0 + w - 1.6, y0 + 12, 1.6, 20, fill=GLASS, stroke=INK, sw=0.25)
    svg.text(x0 + w - 5, y0 + 8, "JANELA ALTA", size=1.25, anchor="end",
             fill=GLASS, family=MONO)
    # cotas
    dim_h(svg, x0, x0 + w, y0 + h + 6, "3,64 m")
    dim_v(svg, y0, y0 + h, x0 - 6, "2,50 m")
    svg.save(os.path.join(OUT, "d21-banheiro.svg"))


def d22():
    svg = frame("22", "Pátio de entrada 2 × 2 m", "O recorte que vira espaço")
    x0, y0, w, h = 48, 42, 78, 78
    svg.rect(x0, y0, w, h, fill="#e7ddcb", stroke=INK, sw=0.4)
    # paredes
    svg.rect(x0, y0, w, 2.4, fill=INK)
    svg.rect(x0, y0, 2.4, h, fill=INK)
    svg.rect(x0 + w - 2.4, y0, 2.4, h, fill=INK)
    # porta de entrada
    svg.line(x0 + 22, y0 + 2.4, x0 + 53, y0 + 2.4, stroke=WOOD, sw=2.6)
    svg.text(x0 + 37, y0 + 9, "PORTA RECUADA", size=1.45, anchor="middle",
             fill=WOOD, family=MONO)
    # árvore
    svg.circle(x0 + 56, y0 + 48, 10, fill="#c9d6bd", stroke=GREEN, sw=0.35)
    svg.text(x0 + 56, y0 + 63, "ÁRVORE", size=1.4, anchor="middle", fill=GREEN,
             family=MONO)
    # banco
    svg.rect(x0 + 8, y0 + 28, 7, 24, fill=WOOD, stroke=INK, sw=0.3)
    svg.text(x0 + 11.5, y0 + 57, "BANCO", size=1.3, anchor="middle", fill=DIM,
             family=MONO)
    # clarabóia
    svg.rect(x0 + 26, y0 + 24, 24, 24, fill="none", stroke=ACCENT, sw=0.8, dash="1.2 1")
    svg.text(x0 + 38, y0 + 37, "CLARABÓIA\n0,80 × 1,00", size=1.35, anchor="middle",
             fill=ACCENT, family=MONO)
    # cotas
    dim_h(svg, x0, x0 + w, y0 + h + 6, "2,00 m")
    dim_v(svg, y0, y0 + h, x0 - 6, "2,00 m")
    # textos laterais
    svg.text(138, 58, "O pátio é um\nrecorte no volume:\nentra luz, sombra,\nprivacidade e\npaisagismo.", size=1.75, fill=DIM)
    svg.text(138, 92, "A clarabóia de\n0,80 × 1,00 m\nilumina sem abrir\na fachada.", size=1.6, fill=ACCENT)
    note(svg, "O recuo de 2 m tira a fachada da caixa: o pátio é coberto, ventilado e utilizável em qualquer estação.", y=136)
    svg.save(os.path.join(OUT, "d22-patio.svg"))


def d23():
    svg = frame("23", "Ferramentas essenciais", "Comprar, alugar ou compartilhar")
    tools = [
        ("trena", "T"), ("nível", "N"), ("prumo", "P"), ("esquadro", "E"),
        ("colher", "C"), ("desempenadeira", "D"), ("betoneira", "B"),
        ("serra", "S"), ("furadeira", "F"), ("EPI", "EPI"),
    ]
    for i, (name, tag) in enumerate(tools):
        col, row = i % 5, i // 5
        x = 24 + col * 36
        y = 45 + row * 40
        svg.rect(x, y, 26, 22, fill="none", stroke=LINE, sw=0.35)
        svg.text(x + 13, y + 10, tag, size=2.6, anchor="middle", weight=700,
                 fill=ACCENT, family=MONO)
        svg.text(x + 13, y + 17, name, size=1.3, anchor="middle", fill=DIM)
    note(svg, "Alugue betoneira, compactador, andaime, policorte e polidora. Compre trena, nível, prumo, colher e EPI. Ferramenta limpa dura mais.")
    svg.save(os.path.join(OUT, "d23-ferramentas.svg"))


def d24():
    svg = frame("24", "Inspeção antes de fechar", "Se não está no checklist, não está pronto")
    checks = [
        ("prumo", "±3 mm/m"), ("nível", "±3 mm/m"), ("esquadro", "±5 mm"),
        ("medidas", "conferidas"), ("sleeves", "livres"), ("fotos", "arquivadas"),
    ]
    for i, (name, value) in enumerate(checks):
        col, row = i % 3, i // 3
        x = 25 + col * 60
        y = 50 + row * 30
        svg.rect(x, y, 50, 20, fill="none", stroke=LINE, sw=0.35)
        svg.text(x + 5, y + 8, name.upper(), size=1.56, weight=700, fill=ACCENT,
                 family=MONO)
        svg.text(x + 5, y + 15, value, size=1.56, fill=DIM, family=MONO)
    svg.text(25, 118, "□ prumo   □ nível   □ esquadro   □ medidas   □ fotos", size=1.82,
             fill=INK)
    note(svg, "Antes de fechar parede ou forro: confira, fotografe e assine o checklist. Retrabalho escondido é o mais caro.")
    svg.save(os.path.join(OUT, "d24-checklist.svg"))


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SITE, exist_ok=True)
    funcs = [d01, d02, d03, d04, d05, d06, d07, d08, d09, d10, d11, d12,
             d13, d14, d15, d16, d17, d18, d19, d20, d21, d22, d23, d24]
    for fn in funcs:
        fn()
    # copia para o site
    import shutil
    for name in os.listdir(OUT):
        if name.endswith(".svg"):
            shutil.copy2(os.path.join(OUT, name), os.path.join(SITE, name))
    print(f"ok {len(funcs)} diagramas")


if __name__ == "__main__":
    main()
