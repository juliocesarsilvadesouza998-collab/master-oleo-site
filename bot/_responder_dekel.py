#!/usr/bin/env python3
"""Responde ao lead Dekel AgroIndustria (lead industrial - negociação por tonelada)."""
import bot_oleo
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json
import os
from datetime import datetime

# Carregar dados do bot
bot = bot_oleo.BotOleo()
replies = bot.carregar_replies()

if not replies:
    print("0 replies pendentes — nada a fazer.")
    exit(0)

# Encontra a reply da Dekel
dekel = None
for r in replies:
    if 'dekel' in r.get('lead_nome', '').lower() or 'dekel' in r.get('to_email', '').lower():
        dekel = r
        break

if not dekel:
    print("Reply da Dekel não encontrada.")
    exit(0)

print(f"Respondendo: {dekel['lead_nome']} <{dekel['to_email']}>")

# Corpo da resposta — persona de COMPRA industrial
body_text = """Olá Rodolfo, obrigado pela resposta e pela transparência.

Entendo que R$ 6.000/ton FOB pagamento antecipado é uma referência de mercado — e reconheço que nossa abordagem anterior estava no formato errado. O valor que mencionei (R$/litro) é para óleo de fritura de restaurante/cozinha, que é um mercado diferente do industrial.

Para material industrial como o da Dekel, a negociação é por TONELADA e depende do laudo (índice de acidez, umidade, insolúveis, densidade). Cada linha de material (óleo fora de especificação, resíduo de refino, oleoquímico) tem valor diferente.

Podemos fazer o seguinte: me manda 1 litro de cada tipo de material que você tem disponível — frasco limpo identificado (data, linha, lote) — que eu faço a análise e te trago o número por tonelada. Nós buscamos os frascos ou você envia por transportadora com frete por nossa conta.

A diferença de modelo: a Master Óleo coleta na porta da sua indústria, emite certificado de destinação MTR e paga no PIX. É um serviço completo — não só compra spot. Empresas como a BSBIOS fecharam contratos de 55 mil L/mês nesse formato.

Podemos conversar rapidamente pelo WhatsApp para alinhar? (11) 96785-9631 — é mais rápido que email.

Abs,
Júlio — Master Óleo
(11) 96785-9631
masteroleo.eco.br"""

# Cria email
msg = MIMEMultipart('alternative')
msg['From'] = 'Master Óleo <masteroleo.eco@gmail.com>'
msg['To'] = dekel['to_email']
msg['Subject'] = 'Re: óleo usado Dekel — valor por tonelada com análise'
msg['In-Reply-To'] = dekel.get('message_id', '')
msg['References'] = dekel.get('message_id', '')

# Parte texto puro
msg.attach(MIMEText(body_text, 'plain', 'utf-8'))

# HTML
html_body = body_text.replace('\n', '<br>\n')
msg.attach(MIMEText(
    f'<div style="font-family:sans-serif;max-width:600px">{html_body}</div>',
    'html', 'utf-8'))

# Envia via SMTP do bot
smtp_config = bot.carregar_config().get('smtp', bot.carregar_config())
try:
    server = smtplib.SMTP(smtp_config.get('smtp_host', 'smtp.gmail.com'),
                          smtp_config.get('smtp_port', 587))
    server.starttls()
    server.login(smtp_config.get('smtp_user', 'masteroleo.eco@gmail.com'),
                 smtp_config.get('smtp_pass', ''))
    server.send_message(msg)
    server.quit()
    print("✅ Email enviado com sucesso!")
    
    # Remove do replies_pending.json
    reply_data = bot.carregar_replies()
    reply_data = [r for r in reply_data if r.get('to_email') != dekel['to_email']]
    with open(bot.REPLIES_FILE, 'w', encoding='utf-8') as f:
        json.dump(reply_data, f, ensure_ascii=False, indent=2)
    print(f"✅ lead removido de replies_pending.json ({len(reply_data)} restam)")
    
    # Marca lead como respondido no CSV
    leads = bot.carregar_leads()
    atualizados = 0
    for lead in leads:
        if lead.get('email', '').strip().lower() == dekel['to_email'].strip().lower():
            lead['status'] = 'respondido'
            lead['respondido_em'] = datetime.now().strftime('%Y-%m-%dT%H:%M:%S-03:00')
            atualizados += 1
    if atualizados:
        bot.salvar_leads(leads)
        print(f"✅ {atualizados} lead(s) atualizado(s) no CSV")
    
except Exception as e:
    print(f"❌ Erro: {e}")