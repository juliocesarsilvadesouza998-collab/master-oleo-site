#!/usr/bin/env python3
"""Update ecossistema.json with current tick."""
import json, os
from datetime import datetime

tick_num = 299
now = datetime.now()
ts = now.strftime("%Y-%m-%d %H:%M")
tick_id = f"{now.strftime('%Y_%m_%d_%H%M')}_cron_atendente_{tick_num}"

eco_path = os.path.join(os.path.dirname(__file__), "ecossistema.json")

with open(eco_path, "r", encoding="utf-8") as f:
    eco = json.load(f)

entry = {
    "timestamp": f"{ts} (Atendente IA - cron tick #{tick_num} - quinta-feira)",
    "acoes": [
        "sync_formspree.py — 142 bounces cache, 0 notificações Formspree novas (OK)",
        "corrigir_emails.py — 0 bounces novos (todos os 142 já tentados; nenhum bounce novo)",
        "prospecao_followup.py — 0 follow-ups processados (fila zerada)",
        "bot_oleo.py send_sequence — sequência processada, 0 envios novos (fila drenada)",
        "bot_oleo.py check-replies — 0 respostas (replies_pending.json vazio)",
        "_miniscan_inbox.py — INBOX: 0 não lidas",
        "proposta_contrato/relatorio_ESG — não acionados (0 leads com volume ou solicitação)"
    ],
    "diagnostico": {
        "total_leads_csv": 518,
        "status_csv": "novo 322 | bounce 104 | respondido 24 | descartado 53 | encerrado 15",
        "bounce_cache_json": 142,
        "dias_sem_resposta_humana_fluxo_oleo": "62 (última: Tauste 30/09; 43 desde Pague Menos 14/10)",
        "respostas_reais": 0,
        "respostas_humanas_fluxo_oleo": "Nenhuma — replies_pending.json vazio, INBOX sem respostas novas",
        "respostas_auto": 0,
        "propostas_contrato_geradas": 0,
        "relatorios_esg_gerados": 0,
        "observacao": "62º dia sem respostas humanas. Sistema SMTP/IMAP OK. 518 leads (322 ativos), 142 bounces cache, 53 descartados. Nada novo: fila zerada, sem replies, sem follow-ups. Pipeline bloqueado em ação humana — WhatsApp (11) 96785-9631 é o próximo passo para todos os leads quentes. Lead inbound WhatsApp (indústria óleos/oleoquímicos 6-25t/ano) atendido por Júlio — aguardando retorno 26/11."
    },
    "leads_quentes": [
        "🔴🔴🔴 SAVEGNAGO (R$7,98bi, #1 interior SP) — WhatsApp (11) 96785-9631. 62+ dias sem ação humana.",
        "🔴🔴🔴 PAGUE MENOS (R$4,33bi) — Ticket 407470 (Josiane Marinho). 43 dias sem retorno.",
        "🔴🔴🔴 REDE CONFIANÇA (Sorocaba) — Proposta 2.500 L/mês enviada.",
        "🔴🔴🔴 COVABRA — AÇÃO HUMANA: cadastro fornecedor isac.ivrim.com.br. 69+ dias.",
        "🔴🔴 BRASFRIGO (Salto/SP) — Coleta-teste a agendar. Local.",
        "🔴🔴 QUEIJOS ITUPEVA (Rafael) — Coleta-teste a agendar.",
        "🟡 SONDA (R$6,12bi) — (11) 2145-6200.",
        "🟡 TAUSTE — (15) 3324-4680. Respondeu 30/09 (62 dias).",
        "🟡 SANOFI MEDLEY — Protocolo 03065348 (29/10).",
        "🟡 NAGUMO — Caso 00143542, proposta 5.000 L/mês.",
        "🟡 PASTIFÍCIO SELMI — compras@selmi.com.br, proposta 800 L/mês (23 dias sem retorno).",
        "🟡 DU PORTO (Sorocaba) — sac@duporto.com.br, 22 dias sem retorno.",
        "🟡 LEAD INBOUND WHATSAPP — Indústria óleos/oleoquímicos 6-25t/ano (respondido por Júlio 25/11, aguarda retorno 26/11)"
    ]
}

eco[f"ciclo_{tick_id}"] = entry
eco["atualizado_em"] = f"{ts} (Atendente IA - cron tick #{tick_num} - quinta-feira)"
eco["hots"] = eco.get("hots", [])
eco["fila_prospeccao"] = {"total": 837, "pendentes": 357}
eco["aprendizados"] = f"Tick #{tick_num} - 62º dia sem resposta humana. Nada novo: 0 replies, 0 envios novos, 0 follow-ups. 518 leads (322 ativos). Pipeline bloqueado em ação humana — WhatsApp e único caminho para leads quentes."
eco["ultima_execucao"] = f"{ts}:00-03:00"

with open(eco_path, "w", encoding="utf-8") as f:
    json.dump(eco, f, ensure_ascii=False, indent=2)

print(f"✅ ecossistema.json atualizado com tick #{tick_num}")