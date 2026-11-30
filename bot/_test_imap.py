#!/usr/bin/env python3
import imaplib, ssl, json, sys

cfg = json.load(open('C:/Users/julio/master-oleo-site/bot/config.json'))
e = cfg['email']
print(f'Testing IMAP: {e["imap_host"]}:{e["imap_port"]}')
ctx = ssl.create_default_context()
try:
    m = imaplib.IMAP4_SSL(e['imap_host'], e['imap_port'], ssl_context=ctx, timeout=20)
    print('Connected')
    m.login(e['usuario'], e['senha_app'].replace(' ',''))
    print('Logged in')
    m.select('INBOX')
    typ, data = m.search(None, '(UNSEEN FROM "noreply@formspree.io")')
    print(f'Search typ={typ}, count={len(data[0].split()) if data[0] else 0}')
    m.logout()
    print('Done')
except Exception as ex:
    print(f'Error: {type(ex).__name__}: {ex}')
    sys.exit(1)