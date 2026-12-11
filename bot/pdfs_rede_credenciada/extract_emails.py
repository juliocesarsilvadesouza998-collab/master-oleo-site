#!/usr/bin/env python3
"""Extract emails from Tietê prefeitura rede credenciada PDFs"""
import re, subprocess, json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
emails_set = set()

pdfs = ['tiete_mega2.pdf', 'tiete_sodexo2.pdf', 'tiete_up2.pdf', 'tiete_verocheque2.pdf']

for pdf in pdfs:
    path = os.path.join(BASE, pdf)
    if not os.path.exists(path):
        print(f"SKIP {pdf}: not found")
        continue
    r = subprocess.run(['pdftotext', path, '-'], capture_output=True, text=True, timeout=30)
    text = r.stdout
    emails = re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', text.lower())
    unique = set(emails)
    print(f'{pdf}: {len(emails)} found, {len(unique)} unique')
    emails_set.update(unique)

# Filter
blocked = {'sememail', 'teste', 'test', 'example', 'naotememail', '@.'}
valid = [e for e in emails_set if not any(b in e for b in blocked) and '.' in e.split('@')[1:]]

print(f'\nTotal unique valid: {len(valid)}')
for e in sorted(valid)[:20]:
    print(f'  {e}')

outpath = os.path.join(BASE, '..', 'fila_rede_credenciada.json')
data = {
    'fonte': 'rede_credenciada_prefeituras',
    'cidades': ['Tiete/SP', 'Cerquilho/SP', 'Capivari/SP', 'Itu/SP', 'Sorocaba/SP', 'Piracicaba/SP', 'Tatui/SP', 'Porto Feliz/SP', 'Laranjal Paulista/SP'],
    'total_emails': len(valid),
    'emails': sorted(valid)
}
with open(outpath, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(f'\nSaved to {outpath}')