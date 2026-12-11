#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Valida MX dos emails em fila_prospeccao_extra.json e gera
fila_prospeccao_extra_mxvalido.json só com emails com MX válido.

Uso: python validar_mx_fila_extra.py              # valida tudo e salva
     python validar_mx_fila_extra.py --dry-run     # só simula
     python validar_mx_fila_extra.py --quick       # testa 20 primeiros
"""
import argparse, json, os, re, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
FILA_PATH = os.path.join(BASE, "fila_prospeccao_extra.json")
OUT_PATH = os.path.join(BASE, "fila_prospeccao_extra_mxvalido.json")
BOUNCE_PATH = os.path.join(BASE, "bounces.json")
LEADS_PATH = os.path.join(BASE, "leads.csv")

# Domínios de provedores confiáveis (não valida MX, só verifica domínio)
PROVEDORES = {"gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "uol.com.br",
              "ig.com.br", "bol.com.br", "terra.com.br", "globo.com", "live.com"}

def tem_mx(dominio):
    """Valida registro MX de um domínio via nslookup."""
    if dominio in PROVEDORES:
        return True
    try:
        r = subprocess.run(["nslookup", "-type=MX", dominio],
                           capture_output=True, timeout=15, text=True)
        out = r.stdout + r.stderr
        return bool(re.findall(r"mail exchanger = (\S+)", out, re.I))
    except Exception:
        return False

def email_plausivel(em):
    em = em.strip().lower()
    if not re.match(r"^[\w.+-]+@[\w-]+\.[\w.]+$", em):
        return False
    if any(x in em for x in ["example", "sentry", "wixpress", ".png", ".jpg",
                              "domain", "schema", "@2x", "@1x", "gov.br",
                              "jusbrasil", "duckduckgo", "error-lite",
                              "w3.org", "teste"]):
        return False
    return True

def carregar_bounces():
    if os.path.exists(BOUNCE_PATH):
        try:
            with open(BOUNCE_PATH, encoding="utf-8") as f:
                return {e.lower() for e in json.load(f)}
        except Exception:
            return set()
    return set()

def carregar_leads_emails():
    """Retorna set de emails já em leads.csv para evitar duplicatas."""
    if not os.path.exists(LEADS_PATH):
        return set()
    import csv
    with open(LEADS_PATH, newline="", encoding="utf-8-sig") as f:
        return {r.get("email","").strip().lower() for r in csv.DictReader(f) if r.get("email")}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--quick", action="store_true", help="só testa 20")
    args = ap.parse_args()

    if not os.path.exists(FILA_PATH):
        print(f"❌ Arquivo não encontrado: {FILA_PATH}")
        return

    with open(FILA_PATH, encoding="utf-8") as f:
        fila = json.load(f)

    print(f"Fila extra: {len(fila)} leads")
    bounces = carregar_bounces()
    print(f"Bounces cache: {len(bounces)}")
    leads_existentes = carregar_leads_emails()
    print(f"Emails já em leads.csv: {len(leads_existentes)}")

    validos = []
    invalidados = []
    ja_existem = []
    na_bounce = []
    limite = 20 if args.quick else len(fila)

    for i, lead in enumerate(fila):
        if i >= limite:
            break
        email = (lead.get("email") or "").strip().lower()
        if not email or not email_plausivel(email):
            invalidados.append((lead, "email inválido"))
            continue
        if email in leads_existentes:
            ja_existem.append((lead, "já em leads.csv"))
            continue
        if email in bounces:
            na_bounce.append((lead, "em bounces.json"))
            continue
        dominio = email.split("@")[1]
        if tem_mx(dominio):
            validos.append(lead)
        else:
            invalidados.append((lead, f"sem MX ({dominio})"))

        if (i + 1) % 50 == 0:
            print(f"  Progresso: {i+1}/{limite} — válidos: {len(validos)}")
        time.sleep(0.3)

    print(f"\n=== RESULTADO ===")
    print(f"Válidos (MX OK):  {len(validos)}")
    print(f"Inválidos/sem MX: {len(invalidados)}")
    print(f"Já em leads.csv:  {len(ja_existem)}")
    print(f"Em bounces.json:  {len(na_bounce)}")

    if not args.dry_run and validos:
        with open(OUT_PATH, "w", encoding="utf-8") as f:
            json.dump(validos, f, ensure_ascii=False, indent=2)
        print(f"\n✅ {len(validos)} leads MX-válidos salvos em fila_prospeccao_extra_mxvalido.json")

    if args.quick:
        print(f"\nNota: --quick ativo, só processou {limite} de {len(fila)}. Rode sem --quick para validar tudo.")

if __name__ == "__main__":
    main()
