#!/usr/bin/env python3
"""Gera orçamento detalhado, resumo e lista de materiais."""
from __future__ import annotations

import csv
import json
import os
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "orcamento")

# etapa, item, unidade, quantidade, preço unitário, observação
ITEMS = [
    # A — preliminares
    ("A. Preliminares", "Limpeza e preparo do terreno", "m²", 120, 8.00, "Roçada, destoco, limpeza"),
    ("A. Preliminares", "Locação da obra (gabarito + laser)", "vb", 1, 1800.00, "Eixos, nível e prumo"),
    ("A. Preliminares", "Canteiro: barracão, água, energia, banheiro", "vb", 1, 4500.00, "Aluguel/adaptação"),
    ("A. Preliminares", "Andaimes e equipamentos (locação)", "mês", 3, 900.00, "Montagem e retirada"),
    ("A. Preliminares", "Terraplenagem e compactação", "m²", 100, 25.00, "Ajuste de cota"),
    ("A. Preliminares", "Sondagem SPT", "vb", 1, 2500.00, "3 a 5 furos"),

    # B — fundação
    ("B. Fundação / radier", "Lastro de brita", "m³", 12, 120.00, "10 cm, compactado"),
    ("B. Fundação / radier", "Lona / barreira de vapor 200 µm", "m²", 110, 8.00, "Sobre a brita"),
    ("B. Fundação / radier", "Formas e madeiramento", "m²", 40, 55.00, "Bordas e cinta"),
    ("B. Fundação / radier", "Concreto 25 MPa", "m³", 14, 420.00, "Radier + cinta"),
    ("B. Fundação / radier", "Aço CA-50/60 + tela Q-138", "kg", 400, 10.00, "Armadura e tela"),
    ("B. Fundação / radier", "Impermeabilização do radier (áreas molhadas)", "m²", 35, 90.00, "Manta/membrana"),
    ("B. Fundação / radier", "Mão de obra radier", "m²", 94, 120.00, "Concretagem e acabamento"),
    ("B. Fundação / radier", "Piso polido (acabamento)", "m²", 80, 90.00, "Polimento e selante"),

    # C — alvenaria
    ("C. Alvenaria estrutural", "Bloco de concreto 14×19×39 (6 MPa)", "un", 2800, 4.00, "Com 5% de perda"),
    ("C. Alvenaria estrutural", "Argamassa industrializada AC-II", "m³", 4.5, 420.00, "Assentamento"),
    ("C. Alvenaria estrutural", "Graute", "m³", 2.5, 480.00, "Cantos, encontros, aberturas"),
    ("C. Alvenaria estrutural", "Aço para graute/cintas", "kg", 450, 10.00, "CA-50"),
    ("C. Alvenaria estrutural", "Concreto cintas/vergas", "m³", 2.8, 440.00, "Cintas e vergas"),
    ("C. Alvenaria estrutural", "Formas para cintas", "m²", 45, 55.00, "Madeira/plástico"),
    ("C. Alvenaria estrutural", "Mão de obra alvenaria", "m²", 210, 90.00, "Pedreiro + servente"),

    # D — cobertura
    ("D. Cobertura", "Estrutura metálica galvanizada", "kg", 1200, 14.00, "Tesouras, terças, pilares"),
    ("D. Cobertura", "Telha metálica sanduíche 30 mm PVDF", "m²", 174, 105.00, "Termoacústica"),
    ("D. Cobertura", "Calhas, rufos, condutores e fixações", "vb", 1, 4500.00, "Chapa galvanizada"),
    ("D. Cobertura", "Clarabóia 0,80 × 0,80", "un", 1, 1800.00, "Sobre a circulação"),
    ("D. Cobertura", "Mão de obra de montagem", "vb", 1, 9000.00, "Equipe de serralheria"),

    # E — esquadrias
    ("E. Esquadrias", "Janelas de alumínio + vidro laminado", "m²", 18, 650.00, "10 janelas"),
    ("E. Esquadrias", "Portas internas semi-ocas + ferragens", "un", 6, 750.00, "0,80/0,90 m"),
    ("E. Esquadrias", "Porta de entrada maciça", "un", 1, 2200.00, "Madeira tratada"),
    ("E. Esquadrias", "Porta de serviço de alumínio", "un", 2, 900.00, "Lavanderia/fundos"),

    # F — elétrica
    ("F. Elétrica", "Materiais elétricos (fios, conduítes, caixas, tomadas)", "vb", 1, 8500.00, "Conforme projeto"),
    ("F. Elétrica", "Quadro de distribuição + DR/DPS", "un", 1, 1800.00, "24/32 vias"),
    ("F. Elétrica", "Mão de obra elétrica", "vb", 1, 6500.00, "Eletricista habilitado"),
    ("F. Elétrica", "Infra de AC (sleeves, linha, dreno, elétrica)", "ponto", 4, 650.00, "Sala + 3 quartos"),
    ("F. Elétrica", "Aterramento", "vb", 1, 800.00, "Haste + cabos"),

    # G — hidráulica
    ("G. Hidráulica", "Materiais água fria/quente (PVC/PEX)", "vb", 1, 4500.00, "Inclui registros"),
    ("G. Hidráulica", "Materiais esgoto/pluvial", "vb", 1, 4000.00, "PVC 40/100"),
    ("G. Hidráulica", "Louças e metais", "vb", 1, 4500.00, "Bacia, cuba, chuveiro"),
    ("G. Hidráulica", "Caixa d'água 1.000 L + base", "un", 1, 1200.00, "Sobre a lavanderia"),
    ("G. Hidráulica", "Cisterna 5.000 L + filtro + bomba", "vb", 1, 4800.00, "Águas pluviais"),
    ("G. Hidráulica", "Fossa séptica + filtro + sumidouro", "vb", 1, 4500.00, "Sem rede pública"),
    ("G. Hidráulica", "Gás (tubos, abrigo, registro)", "vb", 1, 1500.00, "Botijão externo"),
    ("G. Hidráulica", "Mão de obra hidráulica", "vb", 1, 6000.00, "Encanador habilitado"),

    # H — impermeabilização / forro
    ("H. Impermeab. / forro", "Impermeabilização banho/cozinha/lavanderia", "m²", 35, 110.00, "Manta/membrana"),
    ("H. Impermeab. / forro", "Impermeabilização de detalhes e rufos", "vb", 1, 1500.00, "Janelas, beirais"),
    ("H. Impermeab. / forro", "Forro drywall + isolamento", "m²", 94, 95.00, "Lã de PET"),

    # I — acabamentos
    ("I. Acabamentos", "Porcelanato/cerâmica áreas molhadas", "m²", 25, 90.00, "Antiderrapante"),
    ("I. Acabamentos", "Pintura interna/externa (massa + tinta)", "m²", 420, 28.00, "Acrílica premium"),
    ("I. Acabamentos", "Bancadas e armários da cozinha", "vb", 1, 12000.00, "Sob medida simples"),
    ("I. Acabamentos", "Bancada e armário do banheiro", "vb", 1, 3500.00, "MDF/compacto"),
    ("I. Acabamentos", "Metais, espelhos e acessórios", "vb", 1, 2500.00, "Acabamento"),
    ("I. Acabamentos", "Varanda: piso de concreto/lajota", "m²", 60, 110.00, "Polido ou lajota"),
    ("I. Acabamentos", "Carport: piso + telheiro", "m²", 15, 200.00, "Concreto + metal"),

    # J — exterior
    ("J. Exterior / limpeza", "Muro, portões e calçada", "vb", 1, 12000.00, "Alvenaria + metal"),
    ("J. Exterior / limpeza", "Paisagismo, jardim de chuva e irrigação", "vb", 1, 8000.00, "Nativas"),
    ("J. Exterior / limpeza", "Limpeza final e mudança", "vb", 1, 2000.00, "Pós-obra"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    total = 0.0
    for etapa, item, un, qtd, pu, obs in ITEMS:
        t = qtd * pu
        total += t
        rows.append(dict(etapa=etapa, item=item, unidade=un, quantidade=qtd,
                         preco_unitario=pu, total=round(t, 2), observacao=obs))
    contingencia = total * 0.10
    geral = total + contingencia

    with open(os.path.join(OUT, "orcamento.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["etapa", "item", "unidade", "quantidade",
                                          "preco_unitario", "total", "observacao"])
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.2f}".replace(".", ",") if isinstance(v, float) else v)
                        for k, v in r.items()})
        w.writerow({"etapa": "TOTAL DIRETO", "item": "", "unidade": "", "quantidade": "",
                    "preco_unitario": "", "total": f"{total:.2f}".replace(".", ","),
                    "observacao": ""})
        w.writerow({"etapa": "CONTINGÊNCIA 10%", "item": "", "unidade": "", "quantidade": "",
                    "preco_unitario": "", "total": f"{contingencia:.2f}".replace(".", ","),
                    "observacao": "Imprevistos e ajustes"})
        w.writerow({"etapa": "TOTAL GERAL", "item": "", "unidade": "", "quantidade": "",
                    "preco_unitario": "", "total": f"{geral:.2f}".replace(".", ","),
                    "observacao": "Sem terreno, móveis e eletrodomésticos"})

    # resumo por etapa
    etapas = OrderedDict()
    for r in rows:
        etapas.setdefault(r["etapa"], 0.0)
        etapas[r["etapa"]] += r["total"]
    def brl(v):
        return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    with open(os.path.join(OUT, "resumo.md"), "w", encoding="utf-8") as f:
        f.write("# Resumo do orçamento — Casa Base\n\n")
        f.write("Valores de referência em BRL, dez/2026, região Sudeste. "
                "Ajuste pela sua região, data e nível de acabamento.\n\n")
        f.write("| Etapa | Valor | % |\n|---|---:|---:|\n")
        for k, v in etapas.items():
            pct = f"{v/total*100:.1f}".replace(".", ",")
            f.write(f"| {k} | R$ {brl(v)} | {pct}% |\n")
        f.write(f"| **Total direto** | **R$ {brl(total)}** | 100% |\n")
        f.write(f"| Contingência 10% | R$ {brl(contingencia)} | |\n")
        f.write(f"| **Total geral** | **R$ {brl(geral)}** | |\n\n")
        f.write(f"- Custo por m² da casa: **R$ {brl(geral/94.08)}/m²**\n")
        f.write(f"- Custo por m² coberto: **R$ {brl(geral/169.32)}/m²**\n")
        f.write("\n> Orçamento de referência. Não inclui terreno, projeto, taxas legais, móveis, "
                "eletrodomésticos, ar-condicionado (equipamentos) e imprevistos além da contingência.\n")

    # JSON para o site
    data = {
        "base": "dez/2026 — Sudeste",
        "areaCasa": 94.08,
        "areaCoberta": 169.32,
        "itens": rows,
        "etapas": [{"nome": k, "valor": round(v, 2), "pct": round(v/total*100, 1)}
                   for k, v in etapas.items()],
        "totalDireto": round(total, 2),
        "contingencia": round(contingencia, 2),
        "totalGeral": round(geral, 2),
        "custoM2Casa": round(geral/94.08, 2),
        "custoM2Coberto": round(geral/169.32, 2),
    }
    os.makedirs(os.path.join(ROOT, "site"), exist_ok=True)
    with open(os.path.join(ROOT, "site", "orcamento.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Total direto: R$ {total:,.2f}")
    print(f"Total geral (10%): R$ {geral:,.2f}")
    print(f"Custo/m² casa: R$ {geral/94.08:,.2f}")
    print(f"Custo/m² coberto: R$ {geral/169.32:,.2f}")


if __name__ == "__main__":
    main()
