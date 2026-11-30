#!/usr/bin/env python3
"""Send follow-up email to Concepta Ingredients (inbound lead, 5+ days no reply)"""
import json, os, ssl, smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, make_msgid

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE, "config.json")

cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))
e = cfg["email"]

msg = MIMEMultipart("alternative")
msg["From"] = formataddr((str(Header("Master Óleo", "utf-8")), e["usuario"]))
msg["To"] = "vendas@conceptaingredients.com"
msg["Subject"] = Header("Destinação de resíduos oleosos — Master Óleo (Salto/SP)", "utf-8")
msg["Message-ID"] = make_msgid()

texto = """Olá, equipe Concepta Ingredients!

Sou da Master Óleo, de Salto/SP. Entramos em contato pelo WhatsApp na semana passada sobre a destinação de materiais oleosos — óleo fora de especificação, resíduo de refino, oleoquímicos e produtos vencidos com alto teor de gordura.

Como a Concepta Ingredients declara zero waste e upcycling como parte do processo produtivo, acreditamos que podemos agregar com nossa solução completa: compra do material, coleta programada, descaracterização e emissão de MTR + certificado de destinação para biodiesel — tudo documentado para o ESG de vocês.

Conversamos brevemente sobre visita técnica para fazer a coleta de amostra (1 litro por linha de material) e enviar o laudo para avaliarmos o valor por tonelada. Ainda temos interesse em dar esse próximo passo.

Poderiam confirmar se há disponibilidade para receber nossa visita técnica esta semana? Ou podemos agendar a coleta de amostra via transportadora (frete por nossa conta)?

Atenciosamente,
Master Óleo · Compra de óleo e gordura vegetal usados · Salto/SP
WhatsApp (11) 96785-9631 · masteroleo.eco.br"""

html = """<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, equipe <b>Concepta Ingredients</b>!</p>
<p>Sou da <b>Master Óleo</b>, de Salto/SP. Entramos em contato pelo WhatsApp na semana passada sobre a <b>destinação de materiais oleosos</b> — óleo fora de especificação, resíduo de refino, oleoquímicos e produtos vencidos com alto teor de gordura.</p>
<p>Como a Concepta Ingredients declara <b>zero waste</b> e <b>upcycling</b> como parte do processo produtivo, acreditamos que podemos agregar com nossa solução completa: compra do material, coleta programada, descaracterização e emissão de <b>MTR + certificado de destinação</b> para biodiesel — tudo documentado para o ESG de vocês.</p>
<p>Conversamos brevemente sobre <b>visita técnica</b> para fazer a coleta de amostra (1 litro por linha de material) e enviar o laudo para avaliarmos o valor por tonelada. Ainda temos interesse em dar esse próximo passo.</p>
<p>Poderiam confirmar se há disponibilidade para receber nossa visita técnica esta semana? Ou podemos agendar a coleta de amostra via transportadora (frete por nossa conta)?</p>
<p>Atenciosamente,<br><b>Master Óleo</b> · Compra de óleo e gordura vegetal usados · Salto/SP<br>WhatsApp (11) 96785-9631 · <a href="https://masteroleo.eco.br">masteroleo.eco.br</a></p>
</div>"""

msg.attach(MIMEText(texto, "plain", "utf-8"))
msg.attach(MIMEText(html, "html", "utf-8"))

ctx = ssl.create_default_context()
with smtplib.SMTP_SSL(e["smtp_host"], e["smtp_port"], context=ctx, timeout=30) as s:
    s.login(e["usuario"], e["senha_app"].replace(" ",""))
    s.sendmail(e["usuario"], ["vendas@conceptaingredients.com"], msg.as_string())
print("Email enviado para vendas@conceptaingredients.com (follow-up Concepta)")