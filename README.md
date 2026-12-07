# CASA BASE

**Um manual para construir uma casa segura, bonita e econômica — do terreno ao habite-se.**

> Simples não é sinônimo de improvisado.  
> A casa mais barata é a que é pensada antes de começar.

**Site publicado:** https://casa-base.pages.dev/  
**Espelho:** https://robertdiasmelo.github.io/casa-base/

Este repositório reúne um **anteprojeto completo**, um **manual de construção** e um **aplicativo-guia** para quem quer construir a própria casa com custo-benefício — sem abrir mão de projeto, conforto, segurança e durabilidade.

---

## O que está aqui

| Pasta | Conteúdo |
|---|---|
| `projeto/` | 8 pranchas em SVG, memorial descritivo, quadro de áreas, esquadrias, AC e lista de materiais. |
| `manual/` | Manual em 16 capítulos, do terreno à manutenção. |
| `orcamento/` | Orçamento detalhado em CSV, resumo por etapa e cenários. |
| `site/` | Aplicativo-guia (HTML/CSS/JS) com planta interativa, roteiro, calculadora de orçamento, materiais, decisões e checklists. |
| `tools/` | Scripts que geram as pranchas, o orçamento e o site. |

## A casa em números

- **Área construída:** 94,08 m²
- **3 quartos** (10,9 m² / 10,9 m² / 10,2 m²)
- **1 banheiro** (6,2 m²) + lavanderia (8,7 m²)
- **Sala + hall:** 17,5 m²
- **Cozinha:** 10,6 m²
- **Varanda perimetral:** 60,24 m² (2,20 m na frente, 1,20 m nas laterais, 1,50 m no fundo)
- **Carport:** 15,00 m² (3,00 × 5,00 m)
- **Pé direito:** 3,20 m
- **Cobertura:** duas águas, estrutura de aço, telha metálica termoacústica
- **Fundação:** radier de concreto armado com acabamento polido
- **Alvenaria:** estrutural em bloco de concreto 14×19×39
- **Climatização:** infraestrutura completa para ar-condicionado em sala e 3 quartos
- **Terreno de referência:** 12 × 24 m (288 m²), plano, frente sul

## Orçamento de referência

**R$ 292.047,00 diretos + 10% de contingência = R$ 321.251,70**  
(Base dez/2026, Sudeste; não inclui terreno, projeto, taxas legais, móveis, eletrodomésticos e equipamentos de AC.)

- Custo por m² da casa: **R$ 3.414,67/m²**
- Custo por m² coberto: **R$ 1.897,31/m²**
- Cenários: econômico com mutirão (R$ 250–290 mil), conforto (R$ 330–390 mil), premium (R$ 450–550 mil).

## Como usar

1. Leia o capítulo **“Como usar este manual”**.
2. Abra o site: `site/index.html` (ou rode um servidor local, veja abaixo).
3. Veja a planta baixa em `projeto/planta-baixa.svg` e o PDF em `site/assets/pranchas-casa-base.pdf`.
4. Leia o orçamento e o cronograma antes de comprar qualquer material.
5. Contrate um arquiteto/engenheiro para o **projeto executivo** e o **projeto estrutural** com ART/RRT. Este material é um **anteprojeto** para estudo e contratação — não substitui o projeto legal.

### Rodar o site localmente

```bash
cd site
python3 -m http.server 8765
# abra http://localhost:8765
```

### Regerar os arquivos

```bash
python3 tools/gerar_projeto.py      # planta baixa
python3 tools/pranchas.py           # cobertura, implantação, cortes, fachadas, elétrica, hidráulica, detalhes
python3 tools/gerar_hero.py         # ilustração da fachada para o site
python3 tools/gerar_orcamento.py    # orçamento CSV, resumo e JSON
python3 tools/build_site.py         # capítulos HTML, cópias, PDFs e índice
```

### Publicação

- **Cloudflare Pages (principal):** https://casa-base.pages.dev/  
  Deploy automático: todo push que alterar `site/**` dispara o workflow `Deploy Casa Base (Cloudflare Pages)`. O `CLOUDFLARE_ACCOUNT_ID` já está configurado; falta apenas o secret `CLOUDFLARE_API_TOKEN`.  
  Deploy manual (fallback): `bash tools/deploy_cloudflare.sh`.
- **GitHub Pages (espelho):** https://robertdiasmelo.github.io/casa-base/ — publicado automaticamente a cada push na `main` pelo workflow `.github/workflows/pages.yml`.

## Aviso importante

Este é um **anteprojeto arquitetônico para estudo**. Medidas, materiais, quantitativos e custos são referências e precisam ser confirmados por profissionais habilitados e pela legislação do seu município. A execução de estrutura, alvenaria estrutural, instalações elétricas, hidráulicas e de gás deve ser feita por profissionais qualificados, com ART/RRT e testes. O autor não se responsabiliza por obras executadas sem projeto executivo e acompanhamento técnico.

## Licença

- **Código** (HTML, CSS, JavaScript e Python): **MIT** — veja [`LICENSE`](LICENSE).
- **Conteúdo** (manual, textos, desenhos, PDFs e imagens): **CC BY-NC-SA 4.0** — veja [`LICENSE-CONTENT`](LICENSE-CONTENT).
- O vídeo de referência **não está incluído** neste repositório.

## Créditos e escopo

A planta base foi inspirada em uma referência externa de programa arquitetônico. O vídeo não é distribuído aqui; o projeto, os desenhos, os textos e o código são uma interpretação original. Se você compartilhar ou adaptar o material, mantenha os créditos e a mesma licença do conteúdo.

## Contato

`crobertdmelo+casabase@gmail.com`

---

**Casa Base** • arquitetura essencial, construção consciente • dezembro/2026
