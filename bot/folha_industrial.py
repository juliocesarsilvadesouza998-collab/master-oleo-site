"""Folha de ligações INDUSTRIAL — Master Óleo.

Junta todos os arquivos de mineração industrial, confere distância de Salto,
calcula o PONTO DE EQUILÍBRIO da viagem (litros mínimos) e ordena por "folga":
quanto o alvo tende a gerar acima do que a viagem custa.

Uso:
    python folha_industrial.py [--top 40] [--arquivo ../comercial/folha-ligacoes-industrial.md]

⚠️ Os volumes por perfil são ESTIMATIVAS declaradas (não medição). O que é medido:
   distância (km), custo da viagem e litros mínimos para empatar (logistica_rotas.py).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata
from datetime import date

import logistica_rotas as log

BASE = os.path.dirname(os.path.abspath(__file__))
LEADS = os.path.join(BASE, "..", "leads")

ARQUIVOS = [
    "industriais-telefones.json", "industriais-fritura.json", "alvos-comercio-foodservice.json",
    "industriais-novos-1.json", "industriais-novos-2.json", "industriais-vencidos.json",
]

# ESTIMATIVA de litros/mês por perfil (declarada como estimativa, para priorizar — não é medição)
EST_VOLUME = [
    ("margarina", 900), ("oleo", 900), ("óleo", 900), ("gordura", 900), ("refino", 900),
    ("snack", 700), ("salgadinho", 700), ("batata", 700), ("empanad", 700), ("congelad", 650),
    ("salgado", 600), ("pastel", 450), ("catering", 450), ("cozinha industrial", 450),
    ("refeic", 450), ("refeiç", 450), ("atacad", 350), ("cash", 350), ("distribuidor", 300),
    ("food service", 300), ("fast", 300), ("restaurante", 250), ("hamburg", 250),
    ("hotel", 180), ("resort", 180), ("bufe", 200), ("bufê", 200),
    ("supermercado", 150), ("hipermercado", 150), ("padaria", 130), ("farmac", 120), ("quimic", 350),
]


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def dig(s: str) -> str:
    return re.sub(r"\D", "", s or "")


def distancia(cidade: str) -> int | None:
    """km de Salto: tabela do módulo de logística + cidades do interior medidas por roteirizador.

    Cidade vazia/curta NÃO casa com nada (cidade vazia já virou "0 km" e subiu para o topo da folha uma vez).
    """
    c = norm(cidade).replace("/sp", "").strip()
    if len(c) < 4:
        return None
    for reg, km in list(log.REGIOES.items()) + list(DIST_INTERIOR.items()):
        r = norm(reg)
        if r == c or (len(r) >= 4 and (r in c or c in r)):
            return km
    return None


# km aproximado de Salto informado pelo roteirizador (OSRM) na pesquisa de 30/11/2026
DIST_INTERIOR = {
    "Limeira": 91, "São José dos Campos": 192, "Ribeirão Preto": 258,
    "Itápolis": 288, "Marília": 386,
}


DDD_SP = {"11", "12", "13", "14", "15", "16", "17", "18", "19"}

# nomes que sugerem COMERCIALIZAÇÃO de óleo (podem não gerar resíduo — conferir na ligação)
SUSPEITOS = ("representa", "trading", "importa", "fornecedor", "fornec", "comercio de oleo",
             "comércio de óleo", "atacado de oleo", "revenda")


def ddd(tel: str) -> str:
    """DDD do telefone — separa alvo de SP de alvo fora do estado."""
    d = dig(tel).lstrip("0")
    return d[:2] if len(d) >= 10 else ""


def vol_estimado(texto: str) -> tuple[int, str]:
    t = norm(texto)
    for chave, v in EST_VOLUME:
        if norm(chave) in t:
            return v, chave
    return 150, "generico"


def carregar() -> list[dict]:
    itens, vistos = [], set()
    for nome in ARQUIVOS:
        cam = os.path.join(LEADS, nome)
        if not os.path.exists(cam):
            continue
        try:
            d = json.load(open(cam, encoding="utf-8"))
        except Exception:
            continue
        lista = d if isinstance(d, list) else (d.get("empresas") or d.get("leads") or d.get("itens") or [])
        for x in lista:
            razao = (x.get("razao_social") or x.get("nome") or x.get("empresa") or "").strip()
            tel = (x.get("telefone") or x.get("tel") or "").strip()
            if not razao or dig(tel) and len(dig(tel)) < 10 or not dig(tel):
                continue  # sem nome ou sem telefone utilizável = alvo inútil (regra da máquina)
            chave = dig(tel)[-9:] or norm(razao)[:24]
            if chave in vistos:
                continue
            vistos.add(chave)
            perfil = (x.get("perfil") or x.get("segmento") or x.get("contato_area") or "").strip()
            cidade = (x.get("cidade") or "").strip()
            itens.append({
                "razao": razao, "cidade": cidade, "telefone": tel,
                "perfil": perfil, "contato_area": (x.get("contato_area") or "").strip(),
                "email": (x.get("email_publicado") or x.get("email") or "").strip(),
                "site": (x.get("site") or "").strip(), "cnpj": (x.get("cnpj") or "").strip(),
                "fonte": (x.get("fonte_url") or "").strip(), "arquivo": nome,
            })
    return itens


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--arquivo", default=os.path.join(BASE, "..", "comercial",
                                                      f"folha-ligacoes-industrial-{date.today().isoformat()}.md"))
    ap.add_argument("--compra", type=float, default=2.00)
    a = ap.parse_args()

    itens = carregar()
    for it in itens:
        it["km"] = distancia(it["cidade"])
        it["ddd"] = ddd(it["telefone"])
        it["fora_sp"] = bool(it["ddd"]) and it["ddd"] not in DDD_SP
        it["conferir"] = any(s in norm(it["razao"]) for s in SUSPEITOS)
        it["vol_est"], it["base_vol"] = vol_estimado(f"{it['perfil']} {it['razao']}")
        if it["km"] is None or it["fora_sp"]:
            it["breakeven"] = None
            it["folga"] = None
        else:
            lit, contrib, custo = log.litros_minimos(it["km"], preco_compra=a.compra)
            it["breakeven"] = None if lit is None else round(lit)
            it["custo_viagem"] = custo
            it["contrib_l"] = round(contrib, 2)
            it["folga"] = None if lit is None else round(it["vol_est"] - lit)

    com_km = [i for i in itens if i["folga"] is not None]
    perto = [i for i in com_km if (i["km"] or 0) < 100]
    longe = sorted([i for i in com_km if (i["km"] or 0) >= 100], key=lambda x: x["km"] or 9999)
    ordenado = sorted(perto, key=lambda x: (-x["folga"], x["km"] or 9999))
    sem_km = [i for i in itens if i["folga"] is None]
    positivos = [i for i in ordenado if i["folga"] > 0]
    apertados = [i for i in ordenado if i["folga"] <= 0]

    topo = ordenado[: a.top]
    linhas = [
        f"# Folha de ligações INDUSTRIAL — {date.today().strftime('%d/%m/%Y')}",
        "",
        f"**Base:** {len(itens)} alvos industriais com telefone · {len(com_km)} com distância conhecida · "
        f"**{len(positivos)} com folga positiva** (tendem a gerar mais do que a viagem custa).",
        f"**Parâmetros:** compra R$ {a.compra:.2f}/L · venda referência R$ 4,60/L · perda 8% · "
        f"logística R$ 0,70/km + R$ 45/h.",
        "",
        "> **Volume é ESTIMATIVA por perfil** (indústria de óleo/gordura 900 L/mês, snacks/fritura 700, "
        "salgados 600, catering 450, atacadista 350, food service 300, restaurante 250, supermercado 150). "
        "O que é medido: distância, custo da viagem e **litros mínimos para empatar**. Confirme o volume na ligação.",
        "",
        "**Abertura:** *\"Boa tarde, sou o Julio, da Master Óleo, aqui de Salto — quem cuida do óleo usado / "
        "do resíduo de fritura aí?\"* · Nada de preço antes de saber volume e material.",
        "",
        f"## Top {len(topo)} — prioridade por folga (litros acima do ponto de equilíbrio)",
        "",
        "| # | empresa | cidade | km | telefone | estimado/mês | mín. p/ empatar | folga | pedir por |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for i, it in enumerate(topo, 1):
        pedir = it["contato_area"] or ("qualidade/meio ambiente" if it["vol_est"] >= 600 else "compras/operações")
        linhas.append(f"| {i} | {it['razao'][:38]} | {it['cidade'][:14]} | {it['km']} | {it['telefone']} "
                      f"| {it['vol_est']} L | {it['breakeven']} L | **+{it['folga']}** | {pedir} |")

    if longe:
        linhas += ["", f"## {len(longe)} alvos de LONGA DISTÂNCIA (100 km ou mais) — só com carga cheia", "",
                   "A 100 km o mínimo para empatar é 173 L; a 200 km, 325 L. Não faça viagem dedicada por "
                   "menos que isso: use carga cheia (caminhão completo) ou parceiro de rota.", ""]
        for it in longe[:15]:
            linhas.append(f"- {it['razao'][:40]} — {it['cidade']} — {it['telefone']} — "
                          f"{it['km']} km (est. {it['vol_est']} L × mín. {it['breakeven']} L)")
    if apertados:
        linhas += ["", f"## {len(apertados)} alvos apertados (estimativa não cobre a viagem sozinha)", "",
                   "Não feche viagem dedicada: use como **parada de rota** ou negocie como **retirada cobrada** "
                   "(R$ 1,50/L para material com menos de 20% de óleo).", ""]
        for it in apertados[:12]:
            linhas.append(f"- {it['razao'][:40]} — {it['cidade']} — {it['telefone']} "
                          f"(est. {it['vol_est']} L × mín. {it['breakeven']} L)")
    if sem_km:
        linhas += ["", f"## {len(sem_km)} alvos sem distância na tabela (confirmar cidade antes de ligar)", ""]
        for it in sem_km[:15]:
            linhas.append(f"- {it['razao'][:44]} — {it['cidade']} — {it['telefone']}")

    linhas += ["", "## Como registrar (no mesmo dia)", "",
               "```", "python crm.py mover <id> diagnostico --nota \"liguei; falei com <quem>; volume <X>; <o que ficou>\"",
               "```", "",
               "## Regra de ouro desta folha", "",
               "Se o alvo gera menos que o **mínimo p/ empatar**, não feche viagem dedicada: "
               "ou agrupa com outro ponto da mesma cidade, ou vira **retirada cobrada** (R$ 1,50/L para material "
               "com menos de 20% de óleo).",
    ]

    cam = os.path.abspath(a.arquivo)
    os.makedirs(os.path.dirname(cam), exist_ok=True)
    with open(cam, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")

    print(f"alvos com telefone: {len(itens)} | com distancia: {len(com_km)} | folga positiva: {len(positivos)}")
    print(f"folha gravada: {cam}")
    print("\ntop 12:")
    for it in topo[:12]:
        print(f"  +{it['folga']:>5} L folga | {it['km']:>3} km | {it['vol_est']:>4} L est | "
              f"{it['razao'][:36]:<36} | {it['cidade'][:12]:<12} | {it['telefone']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
