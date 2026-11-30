#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update equipe/ecossistema.json and equipe/insights.md with tick #304."""
import json, os
from datetime import datetime

now_str = "2026-11-26 18:05"
tick_num = 304
tick_label = f"Tick #{tick_num}"

bot_dir = r"C:\Users\julio\master-oleo-site\bot"
eco_path = os.path.join(bot_dir, "equipe", "ecossistema.json")
insights_path = os.path.join(bot_dir, "equipe", "insights.md")

# Update equipe/ecossistema.json
with open(eco_path, "r", encoding="utf-8") as f:
    eco = json.load(f)

eco["atualizado_em"] = f"{now_str} ({tick_label} - quinta-feira)"
eco["leads"]["total"] = 518
eco["leads"]["por_status"]["novo"] = 322
eco["leads"]["por_status"]["bounce"] = 104
eco["leads"]["por_status"]["respondido"] = 24
eco["leads"]["por_status"]["encerrado"] = 15
eco["leads"]["por_status"]["descartado"] = 53

with open(eco_path, "w", encoding="utf-8") as f:
    json.dump(eco, f, ensure_ascii=False, indent=1)

# Append to equipe/insights.md
insight_entry = f"""
## {now_str} ({tick_label} - quinta-feira)

### Ações executadas
| Ação | Resultado |
|------|-----------|
| ✅ sync_formspree.py | 142 bounces cache, 0 notificações Formspree novas (OK) |
| ✅ corrigir_emails.py | 0 bounces novos (todos os 142 já tentados anteriormente) |
| ✅ prospecao_followup.py | 0 follow-ups processados (fila zerada) |
| ✅ bot_oleo.py send_sequence | Sequência processada, 0 envios novos (fila drenada) |
| ✅ bot_oleo.py check-replies | 0 respostas (replies_pending.json vazio) |
| ✅ _miniscan_inbox.py | INBOX: 0 não lidas |
| ⏭️ proposta_contrato/relatorio_ESG | Não acionados (0 leads com volume ou solicitação) |

### Diagnóstico
| Indicador | Valor |
|-----------|-------|
| Total leads | **518** |
| `novo` | 322 |
| `respondido` | 24 |
| `bounce` CSV | 104 (142 cache) |
| `descartado` | 53 |
| `encerrado` | 15 |
| Dias sem resposta humana | **62** (última: Tauste 30/09; 43 desde Pague Menos 14/10) |
| Respostas reais | **0** |
| Propostas de contrato | 0 |
| Relatórios ESG | 0 |

### Leads Quentes
1. 🔴🔴🔴 SAVEGNAGO (R$7,98bi, #1 interior SP) — 62+ dias sem ação humana
2. 🔴🔴🔴 PAGUE MENOS (R$4,33bi) — Ticket 407470, 43 dias sem retorno
3. 🔴🔴🔴 REDE CONFIANÇA (Sorocaba) — Proposta 2.500 L/mês
4. 🔴🔴🔴 COVABRA — Ação manual: cadastro isac.ivrim.com.br (69+ dias)
5. 🔴🔴 BRASFRIGO (Salto/SP) — Coleta-teste a agendar
6. 🔴🔴 QUEIJOS ITUPEVA — Coleta-teste a agendar
7. 🟡 SONDA (R$6,12bi) — (11) 2145-6200
8. 🟡 TAUSTE — Respondeu 30/09 (62 dias)
9. 🟡 SANOFI MEDLEY — Protocolo 03065348
10. 🟡 NAGUMO — Caso 00143542, proposta 5.000 L/mês
11. 🟡 PASTIFÍCIO SELMI — compras@selmi.com.br, 800 L/mês
12. 🟡 DU PORTO (Sorocaba) — 22 dias sem retorno
13. 🟡 LEAD INBOUND WHATSAPP — Indústria óleos/oleoquímicos (Júlio atendeu 25/11)

### Observação
62º dia sem respostas humanas. Sistema SMTP/IMAP OK. Nada novo — fila zerada, sem replies, sem follow-ups. Pipeline bloqueado em ação humana (WhatsApp/telefone). Lead inbound WhatsApp (indústria óleos/oleoquímicos 6-25t/ano) aguarda retorno do cliente.
"""

with open(insights_path, "a", encoding="utf-8") as f:
    f.write(insight_entry)

print("✅ equipe/ecossistema.json e equipe/insights.md atualizados")