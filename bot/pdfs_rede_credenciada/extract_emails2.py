#!/usr/bin/env python3
"""Extract emails using pymupdf (fitz)"""
import json, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))

try:
    import fitz
except ImportError:
    print("pymupdf not available, trying pdfplumber")
    try:
        import pdfplumber
        fitz = None
    except ImportError:
        print("No PDF library available!")
        sys.exit(1)

emails_set = set()
pdfs = ['tiete_mega2.pdf', 'tiete_sodexo2.pdf', 'tiete_up2.pdf', 'tiete_verocheque2.pdf']

for pdf in pdfs:
    path = os.path.join(BASE, pdf)
    if not os.path.exists(path):
        continue
    text = ""
    if fitz:
        doc = fitz.open(path)
        for page in doc:
            text += page.get_text()
        doc.close()
    else:
        with pdfplumber.open(path) as doc:
            for page in doc.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
    
    emails = re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', text.lower())
    unique = set(emails)
    print(f'{pdf}: {len(unique)} unique emails')
    emails_set.update(unique)

# Filter out non-food-business and invalid
skip_patterns = ['sememail', 'teste', 'test@', 'example', 'naotememail', '@.']
valid = [e for e in emails_set if not any(s in e for s in skip_patterns) and '.' in e.split('@')[-1]]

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