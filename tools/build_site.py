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
    ("planta-baixa.svg", "Planta baixa — térreo", "Casa de 94,08 m² com varanda perimetral, carport e áreas molhadas agrupadas."),
    ("planta-cobertura.svg", "Planta de cobertura", "Duas águas, estrutura metálica, beirais, calhas, clarabóia e previsão solar."),
    ("planta-implantacao.svg", "Planta de implantação", "Lote de 12 × 24 m, recuos, carport, cisterna, fossa e área técnica de AC."),
    ("cortes.svg", "Cortes A-A e B-B", "Pé direito de 3,20 m, radier, telhado em duas águas e infra de AC."),
    ("fachadas.svg", "Fachadas frontal e lateral", "Bloco aparente, ripado de madeira, vidro laminado, aço e paisagismo."),
    ("planta-eletrica.svg", "Elétrica e climatização", "Circuitos, DR/DPS, tomadas e infraestrutura de AC em sala e três quartos."),
    ("planta-hidraulica.svg", "Hidráulica e sanitário", "Água, esgoto, pluvial, cisterna, solar, gás e drenos de AC."),
    ("detalhes.svg", "Detalhes construtivos", "Radier, janela com sleeve de AC, banheiro impermeabilizado e beiral ventilado."),
]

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
        nav = ""
        if prev:
            nav += f'<a href="{prev[1]}.html">← {prev[0]} — {prev[2]}</a>'
        if nxt:
            nav += f'<a class="next" href="{nxt[1]}.html">{nxt[0]} — {nxt[2]} →</a>'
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
    {contents[slug]}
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
    <p style="margin-top:22px"><a class="btn btn-primary" href="../assets/manual-casa-base.pdf" download>Baixar PDF do manual</a></p>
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
            f'{contents[slug]}</section>'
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


def main():
    os.makedirs(ASSETS, exist_ok=True)
    copy_assets()
    contents = build_manual()
    build_pdfs(contents)
    print("Site montado em", SITE)


if __name__ == "__main__":
    main()
