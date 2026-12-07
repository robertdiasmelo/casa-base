#!/usr/bin/env python3
"""Monta o site: capítulos, cópias, PDFs e índice do manual."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from html import escape

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
MANUAL = os.path.join(ROOT, "manual")
PROJ = os.path.join(ROOT, "projeto")
ASSETS = os.path.join(SITE, "assets")
SVG_OUT = os.path.join(ASSETS, "svg")

CHAPTERS = [
    ("00", "00-como-usar", "Como usar este manual", "A filosofia, os 10 princípios e o mapa do projeto."),
    ("01", "01-terreno-e-implantacao", "Terreno e implantação", "Lote, orientação, recuos, solo, drenagem e o lote de 12 × 24."),
    ("02", "02-o-projeto", "O projeto", "Arquitetura, estrutura, compatibilização, contratação e ART."),
    ("03", "03-orcamento-e-cronograma", "Orçamento e cronograma", "Custos, cenários, fluxo de caixa, caminho crítico e controle."),
    ("04", "04-canteiro-e-seguranca", "Canteiro e segurança", "Layout, ferramentas, EPI, mutirão e primeiros socorros."),
    ("05", "05-fundacao-radier", "Fundação radier", "Camadas, armadura, concretagem, cura, polimento e erros."),
    ("06", "06-alvenaria-estrutural", "Alvenaria estrutural", "Blocos, argamassa, modulação, graute, cintas e bloco aparente."),
    ("07", "07-cobertura", "Cobertura", "Telhas, estrutura metálica, beirais, calhas, ventilação e solar."),
    ("08", "08-eletrica-e-climatizacao", "Elétrica e climatização", "Circuitos, DR/DPS, tomadas, infra de AC e área técnica."),
    ("09", "09-hidraulica-e-sanitario", "Hidráulica e sanitário", "Água, esgoto, pluvial, cisterna, solar, gás e drenos de AC."),
    ("10", "10-impermeabilizacao", "Impermeabilização", "Onde, como, produtos, testes e manutenção."),
    ("11", "11-acabamentos", "Acabamentos", "Pisos, paredes, forro, esquadrias, cozinha, banho e cores."),
    ("12", "12-paisagismo", "Paisagismo e exterior", "Espécies, jardim de chuva, irrigação, muro, deck e manutenção."),
    ("13", "13-autoconstrucao-e-mutirao", "Autoconstrução e mutirão", "O que fazer, o que contratar, segurança e cronograma de fins de semana."),
    ("14", "14-legalizacao-e-manutencao", "Legalização e manutenção", "Alvará, ART, habite-se, garantias, seguro e calendário."),
    ("15", "15-checklists-e-erros", "Checklists, erros e mitos", "Os 30 erros, mitos, FAQ, glossário e normas."),
]

SVGS = [
    ("planta-baixa.svg", "Planta baixa — térreo", "Casa de 90,08 m² com pátio de entrada recuado, varanda perimetral, carport e banheiro de 9,10 m²."),
    ("planta-cobertura.svg", "Planta de cobertura", "Duas águas, estrutura metálica, beirais, calhas, clarabóia e previsão solar."),
    ("planta-implantacao.svg", "Planta de implantação", "Lote de 12 × 24 m, recuos, carport, cisterna, fossa e área técnica de AC."),
    ("cortes.svg", "Cortes A-A, B-B e C-C", "Pé direito de 3,20 m, radier, telhado em duas águas e infra de AC."),
    ("fachadas.svg", "Fachadas frontal e lateral", "Bloco aparente, ripado de madeira, vidro laminado, aço e paisagismo."),
    ("planta-eletrica.svg", "Elétrica e climatização", "Circuitos, DR/DPS, tomadas e infraestrutura de AC em sala e três quartos."),
    ("planta-hidraulica.svg", "Hidráulica e sanitário", "Água, esgoto, pluvial, cisterna, solar, gás e drenos de AC."),
    ("detalhes.svg", "Detalhes construtivos", "Radier, janela com sleeve de AC, banheiro impermeabilizado e beiral ventilado."),
]

WORK_CHAPTERS = [
    ("00", "00-como-usar", "Como usar o Manual de Obra", "Segurança, unidades, tolerâncias e a sequência real da obra."),
    ("01", "01-replanteio-e-marcacao", "Replanteio e marcação", "Medir, esquadrejar, cravar estacas, gabarito e conferir diagonais."),
    ("02", "02-nivelamento-e-gabarito", "Nivelamento e gabarito", "Mangueira, laser, cota de piso e marcação das paredes."),
    ("03", "03-escavacao-e-radier", "Escavação, compactação e radier", "Camadas, cinta de borda, tubos, concretagem, cura e piso."),
    ("04", "04-concreto-e-argamassa", "Concreto, argamassa e traços", "Traços, medidas, mistura, slump, cura e testes."),
    ("05", "05-alvenaria-estrutural", "Alvenaria estrutural", "Primeira fiada, prumo, graute, vergas, cintas e shafts."),
    ("06", "06-cobertura", "Cobertura metálica", "Estrutura, telha, fixação, calhas, rufos, clarabóias e segurança."),
    ("07", "07-instalacoes-embutidas", "Instalações embutidas", "Elétrica, hidráulica, AC, gás, testes e fotos antes de fechar."),
    ("08", "08-impermeabilizacao-e-forro", "Impermeabilização e forro", "Preparo, membrana, teste de 72 h, forro e inspeção."),
    ("09", "09-pisos-e-revestimentos", "Pisos e revestimentos", "Concreto polido, porcelanato, caimentos, juntas e rejunte."),
    ("10", "10-pintura-e-acabamentos", "Pintura e acabamentos", "Selador, massa, lixa, tinta, forro, rodapé e retoques."),
    ("11", "11-esquadrias-portas-e-fixacoes", "Esquadrias, portas e fixações", "Instalação, vedação, furação, buchas, chumbadores e cargas."),
    ("12", "12-canteiro-produtivo", "Canteiro limpo e produtividade", "Layout, armazenamento, corte, resíduos, ferramentas e rotina."),
    ("13", "13-inspecao-e-entrega", "Inspeção, testes e entrega", "Testes, documentação, limpeza, mudança e habite-se."),
]

FIGURES = {
    "00-como-usar": [("d20-cronograma.svg", "O caminho crítico: projeto, radier, alvenaria, cobertura e acabamentos."), ("d18-canteiro.svg", "Canteiro organizado reduz retrabalho e acidente.")],
    "01-terreno-e-implantacao": [("d01-replanteio.svg", "3-4-5 e diagonais: o esquadro nasce no lote."), ("d22-patio.svg", "O pátio de entrada de 2 × 2 m como espaço utilizável.")],
    "02-o-projeto": [("d05-primeira-fiada.svg", "A modulação da alvenaria precisa estar no projeto."), ("d07-cinta-verga.svg", "Cintas, vergas e graute são estrutura, não acabamento.")],
    "03-orcamento-e-cronograma": [("d20-cronograma.svg", "Cronograma e caminho crítico."), ("d04-concreto.svg", "Traço e medição: economia começa na quantidade certa.")],
    "04-canteiro-e-seguranca": [("d18-canteiro.svg", "Layout do canteiro limpo."), ("d19-seguranca.svg", "Trabalho em altura com linha de vida.")],
    "05-fundacao-radier": [("d03-radier.svg", "Camadas, cinta de borda e sleeves do radier."), ("d04-concreto.svg", "Traço, água e cura do concreto.")],
    "06-alvenaria-estrutural": [("d05-primeira-fiada.svg", "Primeira fiada, amarração e escantilhão."), ("d06-prumo.svg", "Prumo, nível e esquadro em cada fiada."), ("d07-cinta-verga.svg", "Graute, verga e cinta de topo.")],
    "07-cobertura": [("d09-cobertura.svg", "Apoio, transpasse e fixação da telha."), ("d10-calha.svg", "Beiral, calha, rufo e ventilação.")],
    "08-eletrica-e-climatizacao": [("d13-ac.svg", "Sleeve, linha, dreno e elétrica do AC."), ("d14-tomadas.svg", "Alturas padronizadas de tomadas e interruptores.")],
    "09-hidraulica-e-sanitario": [("d12-esgoto.svg", "Caimento, inspeção e ventilação do esgoto."), ("d11-impermeabilizacao.svg", "Impermeabilização e teste do banheiro.")],
    "10-impermeabilizacao": [("d11-impermeabilizacao.svg", "Caimento, upstand, ralo e teste de 72 h.")],
    "11-acabamentos": [("d15-piso.svg", "Layout, juntas e assentamento do piso."), ("d16-pintura.svg", "Sistema de pintura: preparo, massa e demãos.")],
    "12-paisagismo": [("d22-patio.svg", "Pátio, árvore, banco e clarabóia."), ("d18-canteiro.svg", "Canteiro e resíduos também valem para o jardim.")],
    "13-autoconstrucao-e-mutirao": [("d19-seguranca.svg", "Segurança no telhado e em altura."), ("d23-ferramentas.svg", "Ferramentas certas para cada tarefa.")],
    "14-legalizacao-e-manutencao": [("d20-cronograma.svg", "Planejamento e manutenção ao longo do tempo."), ("d24-checklist.svg", "Checklist e inspeção antes de fechar.")],
    "15-checklists-e-erros": [("d24-checklist.svg", "Inspeção: prumo, nível, esquadro, medidas e fotos."), ("d05-primeira-fiada.svg", "A primeira fiada certa evita o erro em cadeia.")],
}

WORK_FIGURES = {
    "00-como-usar": [("d18-canteiro.svg", "Canteiro limpo, baias e acesso."), ("d23-ferramentas.svg", "Kit de ferramentas essenciais."), ("d20-cronograma.svg", "Caminho crítico da obra.")],
    "01-replanteio-e-marcacao": [("d01-replanteio.svg", "3-4-5, estacas e diagonais."), ("d22-patio.svg", "Marcação do pátio e da entrada.")],
    "02-nivelamento-e-gabarito": [("d02-nivel.svg", "Mangueira e laser transferindo a cota."), ("d01-replanteio.svg", "Gabarito e linhas de nylon.")],
    "03-escavacao-e-radier": [("d03-radier.svg", "Camadas do radier e cinta de borda."), ("d04-concreto.svg", "Traço, água e slump."), ("d11-impermeabilizacao.svg", "Impermeabilização e teste.")],
    "04-concreto-e-argamassa": [("d04-concreto.svg", "Traço 1:2:3, água e slump."), ("d07-cinta-verga.svg", "Graute, verga e cinta.")],
    "05-alvenaria-estrutural": [("d05-primeira-fiada.svg", "Primeira fiada e amarração."), ("d06-prumo.svg", "Prumo, nível e esquadro."), ("d07-cinta-verga.svg", "Cintas, vergas e graute."), ("d08-instalacoes.svg", "Shafts e tubos na parede estrutural.")],
    "06-cobertura": [("d09-cobertura.svg", "Estrutura, transpasse e fixação."), ("d10-calha.svg", "Beiral, calha e rufo."), ("d19-seguranca.svg", "Linha de vida no telhado.")],
    "07-instalacoes-embutidas": [("d08-instalacoes.svg", "Shafts e tubos."), ("d13-ac.svg", "Infra de AC."), ("d14-tomadas.svg", "Alturas elétricas."), ("d12-esgoto.svg", "Esgoto e ventilação.")],
    "08-impermeabilizacao-e-forro": [("d11-impermeabilizacao.svg", "Caimento, reforço e teste."), ("d10-calha.svg", "Rufos e calhas.")],
    "09-pisos-e-revestimentos": [("d15-piso.svg", "Layout, juntas e assentamento."), ("d11-impermeabilizacao.svg", "Teste antes do piso.")],
    "10-pintura-e-acabamentos": [("d16-pintura.svg", "Preparo, massa e duas demãos."), ("d17-esquadria.svg", "Vedação de esquadria.")],
    "11-esquadrias-portas-e-fixacoes": [("d17-esquadria.svg", "Prumo, flashing e silicone."), ("d23-ferramentas.svg", "Broca e ferramenta certa."), ("d24-checklist.svg", "Conferência antes de entregar.")],
    "12-canteiro-produtivo": [("d18-canteiro.svg", "Layout, baias e entulho."), ("d23-ferramentas.svg", "Ferramentas e manutenção."), ("d20-cronograma.svg", "Rotina e caminho crítico.")],
    "13-inspecao-e-entrega": [("d24-checklist.svg", "Checklist final."), ("d20-cronograma.svg", "Entrega e manutenção.")],
}

WORK_HEADER = """<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{home}" aria-label="Casa Base — início"><span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M3 15 16 4l13 11" stroke="currentColor" stroke-width="1.8"/><path d="M7 14v14h18V14" stroke="currentColor" stroke-width="1.8"/><path d="M12 28v-8h8v8" stroke="currentColor" stroke-width="1.8"/></svg></span><span class="brand-text">CASA BASE</span></a>
    <nav class="site-nav" aria-label="Navegação principal">
      <a href="{home}#projeto">Projeto</a><a href="{home}#roteiro">Roteiro</a><a href="{home}#orcamento">Orçamento</a><a href="{home}#materiais">Materiais</a><a href="{home}#decisoes">Decisões</a><a href="{manual}">Manual</a><a href="{obra}">Obra</a><a class="nav-cta" href="{home}#roteiro">Começar</a>
    </nav>
    <button class="menu-toggle" type="button" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu-mobile"><span></span><span></span></button>
  </div>
  <nav class="mobile-nav" id="menu-mobile" aria-label="Menu mobile" hidden>
    <a href="{home}#projeto">Projeto</a><a href="{home}#roteiro">Roteiro</a><a href="{home}#orcamento">Orçamento</a><a href="{home}#materiais">Materiais</a><a href="{home}#decisoes">Decisões</a><a href="{manual}">Manual</a><a href="{obra}">Obra</a><a href="{home}#baixar">Baixar</a>
  </nav>
</header>"""

HEADER = """<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{home}" aria-label="Casa Base — início">
      <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M3 15 16 4l13 11" stroke="currentColor" stroke-width="1.8"/><path d="M7 14v14h18V14" stroke="currentColor" stroke-width="1.8"/><path d="M12 28v-8h8v8" stroke="currentColor" stroke-width="1.8"/></svg></span>
      <span class="brand-text">CASA BASE</span>
    </a>
    <nav class="site-nav" aria-label="Navegação principal">
      <a href="{home}#projeto">Projeto</a>
      <a href="{home}#roteiro">Roteiro</a>
      <a href="{home}#orcamento">Orçamento</a>
      <a href="{home}#materiais">Materiais</a>
      <a href="{home}#decisoes">Decisões</a>
      <a href="{manual}">Manual</a>
      <a class="nav-cta" href="{home}#roteiro">Começar</a>
    </nav>
    <button class="menu-toggle" type="button" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu-mobile"><span></span><span></span></button>
  </div>
  <nav class="mobile-nav" id="menu-mobile" aria-label="Menu mobile" hidden>
    <a href="{home}#projeto">Projeto</a>
    <a href="{home}#roteiro">Roteiro</a>
    <a href="{home}#orcamento">Orçamento</a>
    <a href="{home}#materiais">Materiais</a>
    <a href="{home}#decisoes">Decisões</a>
    <a href="{manual}">Manual</a>
    <a href="{home}#baixar">Baixar</a>
  </nav>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <a class="brand footer-brand" href="{home}"><span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M3 15 16 4l13 11" stroke="currentColor" stroke-width="1.8"/><path d="M7 14v14h18V14" stroke="currentColor" stroke-width="1.8"/><path d="M12 28v-8h8v8" stroke="currentColor" stroke-width="1.8"/></svg></span><span class="brand-text">CASA BASE</span></a>
      <p class="footer-note">Arquitetura essencial, construção consciente. Um anteprojeto para estudar, orçar e contratar — não substitui projeto executivo, estrutural e ART/RRT.</p>
    </div>
    <div class="footer-links">
      <a href="{home}#projeto">Projeto</a>
      <a href="{home}#roteiro">Roteiro</a>
      <a href="{home}#orcamento">Orçamento</a>
      <a href="{manual}">Manual</a>
      <a href="{privacy}">Privacidade</a>
    </div>
    <div class="footer-meta">
      <span>© 2026 Casa Base</span>
      <span>Feito para quem vai construir.</span>
    </div>
  </div>
</footer>
<script src="{script}"></script>"""


def chapter_html(content: str) -> str:
    html = markdown.markdown(
        content,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        output_format="html5",
    )
    # remove primeiro h1 (usado no hero)
    html = re.sub(r"^\s*<h1[^>]*>.*?</h1>\s*", "", html, count=1, flags=re.S)
    # links .md -> .html
    html = re.sub(r'href="([^"]+)\.md"', r'href="\1.html"', html)
    html = html.replace('href="../README.html"', 'href="../index.html"')
    html = html.replace('href="../README.md"', 'href="../index.html"')
    html = html.replace('href="../site/index.html"', 'href="../index.html"')
    return html


def figures_html(slug, mapping, prefix="../assets/svg/", heading="Figuras do capítulo"):
    figs = mapping.get(slug, [])
    if not figs:
        return ""
    items = "".join(
        f'<figure><a class="figure-zoom" href="{prefix}{fn}" target="_blank" rel="noopener">'
        f'<img src="{prefix}{fn}" alt="{escape(cap)}" loading="lazy"></a>'
        f'<figcaption>{escape(cap)} · clique para ampliar</figcaption></figure>'
        for fn, cap in figs
    )
    return f'<div class="chapter-figures"><h2>{heading}</h2>{items}</div>'


def build_manual():
    os.makedirs(os.path.join(SITE, "manual"), exist_ok=True)
    contents = {}
    for n, slug, title, sub in CHAPTERS:
        path = os.path.join(MANUAL, slug + ".md")
        if not os.path.exists(path):
            print("AVISO: capítulo ausente:", path)
            contents[slug] = ""
            continue
        raw = open(path, encoding="utf-8").read()
        contents[slug] = chapter_html(raw)

    for i, (n, slug, title, sub) in enumerate(CHAPTERS):
        prev = CHAPTERS[i - 1] if i > 0 else None
        nxt = CHAPTERS[i + 1] if i < len(CHAPTERS) - 1 else None
        sidebar = "\n".join(
            f'<a href="{s}.html" class="{"is-current" if s == slug else ""}">{num} — {t}</a>'
            for num, s, t, _ in CHAPTERS
        )
        sidebar += '\n<a class="sidebar-cross" href="../manual-obra/index.html">Manual de Obra →</a>' 
        nav = ""
        if prev:
            nav += f'<a href="{prev[1]}.html">← {prev[0]} — {prev[2]}</a>'
        if nxt:
            nav += f'<a class="next" href="{nxt[1]}.html">{nxt[0]} — {nxt[2]} →</a>'
        fig_block = figures_html(slug, FIGURES)
        body = contents[slug]
        if "Próximo capítulo" in body:
            body = body.replace("<p>Próximo capítulo", fig_block + "<p>Próximo capítulo", 1)
        else:
            body += fig_block
        page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(title)} — Casa Base</title>
<meta name="description" content="{escape(sub)}">
<meta name="theme-color" content="#f4efe6">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
</head>
<body class="manual-body">
{HEADER.format(home="../index.html", manual="index.html")}
<main>
<section class="manual-hero">
  <div class="wrap">
    <p class="eyebrow"><span class="dot"></span> Manual · capítulo {n}</p>
    <h1>{escape(title)}</h1>
    <p>{escape(sub)}</p>
  </div>
</section>
<div class="wrap manual-layout">
  <aside class="manual-sidebar" aria-label="Capítulos do manual">
    <h2>Capítulos</h2>
    {sidebar}
  </aside>
  <article class="manual-content">
    {body}
  </article>
</div>
<div class="wrap"><nav class="manual-nav" aria-label="Navegação entre capítulos">{nav}</nav></div>
</main>
{FOOTER.format(home="../index.html", manual="index.html", privacy="../privacidade.html", script="../manual.js")}
</body>
</html>"""
        open(os.path.join(SITE, "manual", slug + ".html"), "w", encoding="utf-8").write(page)

    # índice
    cards = "\n".join(f"""<article class="manual-index-card">
      <span class="c-num">{n}</span>
      <h2>{escape(title)}</h2>
      <p>{escape(sub)}</p>
      <a href="{slug}.html">Ler capítulo →</a>
    </article>""" for n, slug, title, sub in CHAPTERS)
    index = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Manual completo — Casa Base</title>
<meta name="description" content="Manual completo para construir a Casa Base: terreno, projeto, orçamento, radier, alvenaria, cobertura, instalações, acabamentos, paisagismo, mutirão, legalização e manutenção.">
<meta name="theme-color" content="#f4efe6">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
</head>
<body class="manual-body">
{HEADER.format(home="../index.html", manual="index.html")}
<main>
<section class="manual-hero">
  <div class="wrap">
    <p class="eyebrow"><span class="dot"></span> Manual completo</p>
    <h1>Construir bem é uma sequência de decisões.</h1>
    <p>16 capítulos, do terreno à manutenção. Leia antes de comprar o primeiro bloco — e volte a cada fase da obra.</p>
    <p style="margin-top:22px"><a class="btn btn-primary" href="../assets/manual-casa-base.pdf" download>Baixar PDF do manual</a>
    <a class="btn btn-ghost" href="../assets/diagramas-casa-base.pdf" download style="margin-left:8px">Diagramas em PDF</a>
    <a class="btn btn-ghost" href="../manual-obra/index.html" style="margin-left:8px">Manual de Obra →</a></p>
  </div>
</section>
<div class="wrap">
  <div class="manual-index-grid">{cards}</div>
</div>
</main>
{FOOTER.format(home="../index.html", manual="index.html", privacy="../privacidade.html", script="../manual.js")}
</body>
</html>"""
    open(os.path.join(SITE, "manual", "index.html"), "w", encoding="utf-8").write(index)
    return contents


MANUAL_OBRA = os.path.join(ROOT, "manual-obra")


def build_manual_obra():
    os.makedirs(os.path.join(SITE, "manual-obra"), exist_ok=True)
    contents = {}
    for n, slug, title, sub in WORK_CHAPTERS:
        path = os.path.join(MANUAL_OBRA, slug + ".md")
        if not os.path.exists(path):
            print("AVISO: capítulo de obra ausente:", path)
            contents[slug] = ""
            continue
        contents[slug] = chapter_html(open(path, encoding="utf-8").read())

    for i, (n, slug, title, sub) in enumerate(WORK_CHAPTERS):
        prev = WORK_CHAPTERS[i - 1] if i > 0 else None
        nxt = WORK_CHAPTERS[i + 1] if i < len(WORK_CHAPTERS) - 1 else None
        sidebar = "\n".join(
            f'<a href="{s}.html" class="{"is-current" if s == slug else ""}">{num} — {t}</a>'
            for num, s, t, _ in WORK_CHAPTERS
        )
        sidebar += '\n<a class="sidebar-cross" href="../manual/index.html">Manual de projeto →</a>' 
        nav = ""
        if prev:
            nav += f'<a href="{prev[1]}.html">← {prev[0]} — {prev[2]}</a>'
        if nxt:
            nav += f'<a class="next" href="{nxt[1]}.html">{nxt[0]} — {nxt[2]} →</a>'
        fig_block = figures_html(slug, WORK_FIGURES)
        body = contents[slug]
        if "Próximo capítulo" in body:
            body = body.replace("<p>Próximo capítulo", fig_block + "<p>Próximo capítulo", 1)
        else:
            body += fig_block
        page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(title)} — Manual de Obra · Casa Base</title>
<meta name="description" content="{escape(sub)}">
<meta name="theme-color" content="#f4efe6">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
</head>
<body class="manual-body">
{WORK_HEADER.format(home="../index.html", manual="../manual/index.html", obra="index.html")}
<main>
<section class="manual-hero">
  <div class="wrap">
    <p class="eyebrow"><span class="dot"></span> Manual de Obra · capítulo {n}</p>
    <h1>{escape(title)}</h1>
    <p>{escape(sub)}</p>
  </div>
</section>
<div class="wrap manual-layout">
  <aside class="manual-sidebar" aria-label="Capítulos do Manual de Obra">
    <h2>Manual de Obra</h2>
    {sidebar}
  </aside>
  <article class="manual-content">
    {body}
  </article>
</div>
<div class="wrap"><nav class="manual-nav" aria-label="Navegação entre capítulos">{nav}</nav></div>
</main>
{FOOTER.format(home="../index.html", manual="../manual/index.html", privacy="../privacidade.html", script="../manual.js")}
</body>
</html>"""
        open(os.path.join(SITE, "manual-obra", slug + ".html"), "w", encoding="utf-8").write(page)

    cards = "\n".join(f"""<article class="manual-index-card">
      <span class="c-num">{n}</span>
      <h2>{escape(title)}</h2>
      <p>{escape(sub)}</p>
      <a href="{slug}.html">Ler capítulo →</a>
    </article>""" for n, slug, title, sub in WORK_CHAPTERS)
    index = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Manual de Obra — Casa Base</title>
<meta name="description" content="Manual de obra da Casa Base: replanteio, nivelação, radier, alvenaria, cobertura, instalações, impermeabilização, acabamentos, ferramentas e entrega — passo a passo para pedreiro iniciante.">
<meta name="theme-color" content="#f4efe6">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
</head>
<body class="manual-body">
{WORK_HEADER.format(home="../index.html", manual="../manual/index.html", obra="index.html")}
<main>
<section class="manual-hero">
  <div class="wrap">
    <p class="eyebrow"><span class="dot"></span> Manual de Obra</p>
    <h1>A mão na massa, na ordem certa.</h1>
    <p>14 capítulos com o passo a passo real da obra: como medir, furar, concretar, levantar, cobrir, impermeabilizar e entregar. Feito para quem está começando — e para quem quer conferir quem já sabe.</p>
    <p style="margin-top:22px"><a class="btn btn-primary" href="../assets/manual-de-obra.pdf" download>Baixar PDF do Manual de Obra</a>
    <a class="btn btn-ghost" href="../assets/diagramas-casa-base.pdf" download style="margin-left:8px">Diagramas em PDF</a>
    <a class="btn btn-ghost" href="../manual/index.html" style="margin-left:8px">Manual de projeto →</a></p>
  </div>
</section>
<div class="wrap">
  <div class="manual-index-grid">{cards}</div>
</div>
</main>
{FOOTER.format(home="../index.html", manual="../manual/index.html", privacy="../privacidade.html", script="../manual.js")}
</body>
</html>"""
    open(os.path.join(SITE, "manual-obra", "index.html"), "w", encoding="utf-8").write(index)
    return contents


def build_pdf_obra(contents):
    body = []
    for i, (n, slug, title, sub) in enumerate(WORK_CHAPTERS):
        body.append(
            f'<section class="print-chapter" style="page-break-before: {"always" if i else "auto"}">'
            f'<p class="eyebrow"><span class="dot"></span> Manual de Obra · capítulo {n}</p>'
            f'<h1>{escape(title)}</h1><p class="print-sub">{escape(sub)}</p>'
            f'{contents[slug]}{figures_html(slug, WORK_FIGURES, prefix="svg/")}</section>'
        )
    html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Manual de Obra Casa Base</title>
<link rel="stylesheet" href="../styles.css">
<style>
  @page {{ size: A4; margin: 16mm; }}
  body {{ background:#fff; color:#111; }}
  .print-chapter {{ max-width: 720px; margin: 0 auto; }}
  .print-chapter h1 {{ font-family: var(--serif); font-size: 26pt; margin-bottom: 6pt; }}
  .print-sub {{ color:#666; margin-bottom: 18pt; }}
  .print-chapter h2 {{ page-break-after: avoid; }}
  .print-chapter p, .print-chapter li {{ font-size: 10pt; line-height: 1.55; }}
  .print-chapter table {{ font-size: 8.5pt; }}
  .chapter-figures {{ margin-top: 18pt; border-top: 1px solid #ccc; padding-top: 10pt; }}
  .chapter-figures h2 {{ font-size: 13pt; }}
  .chapter-figures figure {{ page-break-inside: avoid; margin: 0 0 14pt; }}
  .chapter-figures img {{ width: 100%; max-height: 150mm; object-fit: contain; border: 1px solid #ddd; }}
  .chapter-figures figcaption {{ font-size: 7.5pt; color: #555; }}
  .cover {{ height: 240mm; display:flex; flex-direction:column; justify-content:center; page-break-after:always; }}
  .cover h1 {{ font-family:var(--serif); font-size:44pt; max-width:12ch; line-height:.95; }}
  .cover p {{ color:#666; max-width:50ch; margin-top:14pt; }}
</style></head><body>
<section class="cover"><p class="eyebrow"><span class="dot"></span> CASA BASE · MANUAL DE OBRA</p>
<h1>Do primeiro piquete ao último rejunte.</h1>
<p>O passo a passo da construção para pedreiro iniciante, ajudante e dono de obra. 14 capítulos, ferramentas, traços, conferências e testes. Base: dezembro/2026.</p></section>
{''.join(body)}
</body></html>"""
    path = os.path.join(ASSETS, "manual-obra-print.html")
    open(path, "w", encoding="utf-8").write(html)
    print_pdf(path, os.path.join(ASSETS, "manual-de-obra.pdf"))


def copy_assets():
    os.makedirs(SVG_OUT, exist_ok=True)
    for name in os.listdir(PROJ):
        if name.endswith(".svg"):
            shutil.copy2(os.path.join(PROJ, name), os.path.join(SVG_OUT, name))
    # ilustração do herói já está em assets/svg; mantém
    shutil.copy2(os.path.join(ROOT, "orcamento", "orcamento.csv"),
                 os.path.join(ASSETS, "orcamento.csv"))
    # favicon
    favicon = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#1d1b18"/><path d="M5 15 16 5l11 10" fill="none" stroke="#b4552d" stroke-width="2"/><path d="M8 14v13h16V14" fill="none" stroke="#f4efe6" stroke-width="2"/><path d="M13 27v-7h6v7" fill="none" stroke="#f4efe6" stroke-width="2"/></svg>"""
    open(os.path.join(ASSETS, "favicon.svg"), "w", encoding="utf-8").write(favicon)


def print_pdf(html_path, pdf_path):
    """Usa Chrome headless para gerar PDF."""
    if not os.path.exists(html_path):
        return False
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        print("AVISO: Chrome não encontrado; PDF não gerado.")
        return False
    cmd = [
        chrome, "--headless", "--disable-gpu", "--no-sandbox",
        "--no-pdf-header-footer", "--virtual-time-budget=10000",
        f"--print-to-pdf={pdf_path}", "file://" + html_path,
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0 or not os.path.exists(pdf_path):
            print("AVISO: falha ao gerar PDF:", r.stderr[-500:])
            return False
        print("ok", os.path.basename(pdf_path))
        return True
    except Exception as e:
        print("AVISO: falha ao gerar PDF:", e)
        return False


def build_pdfs(contents):
    # manual completo
    body = []
    for i, (n, slug, title, sub) in enumerate(CHAPTERS):
        body.append(
            f'<section class="print-chapter" style="page-break-before: {"always" if i else "auto"}">'
            f'<p class="eyebrow"><span class="dot"></span> Capítulo {n}</p>'
            f'<h1>{escape(title)}</h1><p class="print-sub">{escape(sub)}</p>'
            f'{contents[slug]}{figures_html(slug, FIGURES, prefix="svg/")}</section>'
        )
    manual_print = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Manual Casa Base</title>
<link rel="stylesheet" href="../styles.css">
<style>
  @page {{ size: A4; margin: 16mm; }}
  body {{ background:#fff; color:#111; }}
  .print-chapter {{ max-width: 720px; margin: 0 auto; }}
  .print-chapter h1 {{ font-family: var(--serif); font-size: 26pt; margin-bottom: 6pt; }}
  .print-sub {{ color:#666; margin-bottom: 18pt; }}
  .print-chapter h2 {{ page-break-after: avoid; }}
  .print-chapter p, .print-chapter li {{ font-size: 10pt; line-height: 1.55; }}
  .print-chapter table {{ font-size: 8.5pt; }}
  .chapter-figures {{ margin-top: 18pt; border-top: 1px solid #ccc; padding-top: 10pt; }}
  .chapter-figures h2 {{ font-size: 13pt; }}
  .chapter-figures figure {{ page-break-inside: avoid; margin: 0 0 14pt; }}
  .chapter-figures img {{ width: 100%; max-height: 150mm; object-fit: contain; border: 1px solid #ddd; }}
  .chapter-figures figcaption {{ font-size: 7.5pt; color: #555; }}
  .cover {{ height: 240mm; display:flex; flex-direction:column; justify-content:center; page-break-after:always; }}
  .cover h1 {{ font-family:var(--serif); font-size:44pt; max-width:12ch; line-height:.95; }}
  .cover p {{ color:#666; max-width:50ch; margin-top:14pt; }}
</style></head><body>
<section class="cover"><p class="eyebrow"><span class="dot"></span> CASA BASE</p>
<h1>Um manual para construir bem com o que você tem.</h1>
<p>Anteprojeto, manual e ferramenta. 16 capítulos, do terreno à manutenção. Base: dezembro/2026.</p></section>
{''.join(body)}
</body></html>"""
    path = os.path.join(ASSETS, "manual-print.html")
    open(path, "w", encoding="utf-8").write(manual_print)
    print_pdf(path, os.path.join(ASSETS, "manual-casa-base.pdf"))

    # pranchas — uma página por SVG, com orientação correta, unidas com pdfunite
    import tempfile
    tmp = tempfile.mkdtemp(prefix="casa-base-pranchas-")
    pdfs = []
    for i, (name, title, desc) in enumerate(SVGS, 1):
        svg_path = os.path.join(SVG_OUT, name)
        svg = open(svg_path, encoding="utf-8").read(500)
        w = re.search(r'width="([0-9.]+)mm"', svg)
        h = re.search(r'height="([0-9.]+)mm"', svg)
        wm = w.group(1) if w else "420"
        hm = h.group(1) if h else "594"
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
  @page {{ size: {wm}mm {hm}mm; margin: 0; }}
  html, body {{ margin:0; padding:0; background:#f6f1e7; }}
  .page {{ width:{wm}mm; height:{hm}mm; display:flex; align-items:center; justify-content:center; }}
  img {{ max-width:100%; max-height:100%; }}
</style></head><body><div class="page"><img src="file://{os.path.abspath(svg_path)}" alt="{escape(title)}"></div></body></html>"""
        hp = os.path.join(tmp, f"p{i:02d}.html")
        open(hp, "w", encoding="utf-8").write(html)
        pp = os.path.join(tmp, f"p{i:02d}.pdf")
        if print_pdf(hp, pp):
            pdfs.append(pp)
    if pdfs and shutil.which("pdfunite"):
        out = os.path.join(ASSETS, "pranchas-casa-base.pdf")
        r = subprocess.run(["pdfunite"] + pdfs + [out], capture_output=True, text=True)
        if r.returncode == 0:
            print("ok pranchas-casa-base.pdf (páginas mistas)")
            if shutil.which("gs"):
                tmp_pdf = out + ".tmp.pdf"
                gs = subprocess.run([
                    "gs", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.7",
                    "-dPDFSETTINGS=/prepress", "-dNOPAUSE", "-dQUIET", "-dBATCH",
                    f"-sOutputFile={tmp_pdf}", out,
                ], capture_output=True, text=True)
                if gs.returncode == 0 and os.path.exists(tmp_pdf):
                    os.replace(tmp_pdf, out)
                    print("ok pranchas comprimidas")
                elif os.path.exists(tmp_pdf):
                    os.remove(tmp_pdf)
        else:
            print("AVISO: pdfunite falhou:", r.stderr[-300:])
    else:
        print("AVISO: não foi possível montar o PDF das pranchas.")
    shutil.rmtree(tmp, ignore_errors=True)


DIAGRAMAS = [
    ("d01-replanteio.svg", "Replanteio e esquadro 3-4-5"),
    ("d02-nivel.svg", "Nivelamento com mangueira e laser"),
    ("d03-radier.svg", "Radier: camadas, cinta e sleeves"),
    ("d04-concreto.svg", "Concreto, argamassa e traço"),
    ("d05-primeira-fiada.svg", "Primeira fiada e amarração"),
    ("d06-prumo.svg", "Prumo, nível e esquadro"),
    ("d07-cinta-verga.svg", "Cintas, vergas e graute"),
    ("d08-instalacoes.svg", "Instalações na parede estrutural"),
    ("d09-cobertura.svg", "Cobertura: apoio, transpasse e fixação"),
    ("d10-calha.svg", "Beiral, calha e rufo"),
    ("d11-impermeabilizacao.svg", "Impermeabilização de banheiro"),
    ("d12-esgoto.svg", "Esgoto: caimento e ventilação"),
    ("d13-ac.svg", "Infraestrutura de ar-condicionado"),
    ("d14-tomadas.svg", "Alturas de tomadas e interruptores"),
    ("d15-piso.svg", "Piso: assentamento e juntas"),
    ("d16-pintura.svg", "Pintura: sistema completo"),
    ("d17-esquadria.svg", "Instalação de esquadria"),
    ("d18-canteiro.svg", "Canteiro limpo e organizado"),
    ("d19-seguranca.svg", "Trabalho em altura"),
    ("d20-cronograma.svg", "Cronograma e caminho crítico"),
    ("d21-banheiro.svg", "Banheiro de 9,10 m²"),
    ("d22-patio.svg", "Pátio de entrada de 2 × 2 m"),
    ("d23-ferramentas.svg", "Ferramentas essenciais"),
    ("d24-checklist.svg", "Inspeção antes de fechar"),
]


def build_pdf_diagramas():
    pages = []
    for i, (fn, title) in enumerate(DIAGRAMAS, 1):
        pages.append(f"""<section class="page">
  <div class="page-head"><span>CASA BASE · MANUAL DE OBRA</span><span>{i:02d} / {len(DIAGRAMAS)}</span></div>
  <img src="svg/{fn}" alt="{escape(title)}">
  <div class="page-foot"><strong>{escape(title)}</strong><span>Esquemático · medidas em metros · confira o projeto executivo</span></div>
</section>""")
    html = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Diagramas Casa Base</title>
<style>
  @page {{ size: A4 landscape; margin: 0; }}
  html, body {{ margin:0; padding:0; background:#f6f1e7; }}
  .page {{ width:297mm; height:210mm; padding:10mm 12mm 8mm; box-sizing:border-box;
           page-break-after:always; display:flex; flex-direction:column; background:#f6f1e7; }}
  .page:last-child {{ page-break-after:auto; }}
  .page-head {{ display:flex; justify-content:space-between; font:600 7pt 'Helvetica Neue',Arial,sans-serif;
                letter-spacing:.12em; color:#6d6357; border-bottom:1px solid #211f1c; padding-bottom:2.5mm; }}
  .page img {{ flex:1; width:100%; height:0; min-height:0; object-fit:contain; margin:4mm 0 3mm; }}
  .page-foot {{ display:flex; justify-content:space-between; gap:8mm; font:400 7.5pt 'Helvetica Neue',Arial,sans-serif;
                color:#6d6357; border-top:1px solid #d6cbbb; padding-top:2.5mm; }}
  .page-foot strong {{ color:#211f1c; }}
</style></head><body>
{''.join(pages)}
</body></html>"""
    path = os.path.join(ASSETS, "diagramas-print.html")
    open(path, "w", encoding="utf-8").write(html)
    out = os.path.join(ASSETS, "diagramas-casa-base.pdf")
    print_pdf(path, out)
    if os.path.exists(out) and shutil.which("gs"):
        tmp = out + ".tmp.pdf"
        r = subprocess.run([
            "gs", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.7",
            "-dPDFSETTINGS=/prepress", "-dNOPAUSE", "-dQUIET", "-dBATCH",
            f"-sOutputFile={tmp}", out,
        ], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(tmp):
            os.replace(tmp, out)
            print("ok diagramas comprimidos")
        elif os.path.exists(tmp):
            os.remove(tmp)


def main():

    os.makedirs(ASSETS, exist_ok=True)
    copy_assets()
    contents = build_manual()
    build_pdfs(contents)
    obra = build_manual_obra()
    build_pdf_obra(obra)
    build_pdf_diagramas()
    print("Site montado em", SITE)


if __name__ == "__main__":
    main()
