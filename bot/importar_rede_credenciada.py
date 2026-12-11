#!/usr/bin/env python3
"""Importa leads da rede credenciada das prefeituras para a fila de prospecção."""
import json, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))

# Carrega os emails extraídos
with open(os.path.join(BASE, 'fila_rede_credenciada.json'), encoding='utf-8') as f:
    dados = json.load(f)

emails = dados['emails']
print(f"Total emails na fila: {len(emails)}")

# Carrega fila extra existente
extra_path = os.path.join(BASE, 'fila_prospeccao_extra.json')
existentes = set()
if os.path.exists(extra_path):
    with open(extra_path, encoding='utf-8') as f:
        extra = json.load(f)
    existentes = {e.get('email', '').strip().lower() for e in extra if e.get('email')}
    print(f"Fila extra existente: {len(extra)} leads")
else:
    extra = []
    print("Fila extra: nova")

# Carrega leads.csv para não duplicar
leads_path = os.path.join(BASE, 'leads.csv')
if os.path.exists(leads_path):
    import csv
    with open(leads_path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        leads_emails = {r.get('email', '').strip().lower() for r in reader if r.get('email')}
    print(f"Leads já no CSV: {len(leads_emails)}")
else:
    leads_emails = set()

# Categorias por domínio para estimar segmento
segmento_map = {
    'supermercado': 'Supermercado',
    'mercado': 'Mercado/Mercearia',
    'padaria': 'Padaria',
    'panificadora': 'Padaria',
    'confeitaria': 'Padaria/Confeitaria',
    'acougue': 'Acougue/Casa de Carnes',
    'restaurante': 'Restaurante',
    'lanchonete': 'Lanchonete',
    'pizzaria': 'Pizzaria',
    'hotel': 'Hotel',
    'hortifruti': 'Hortifruti',
    'distribuidora': 'Distribuidora de Alimentos',
    'atacado': 'Atacado',
    'frigorifico': 'Frigorifico',
}

def estimar_segmento(email, nome_fantasia=''):
    text = (nome_fantasia + ' ' + email).lower()
    for key, seg in segmento_map.items():
        if key in text:
            return seg
    return 'Alimentacao'

def extrair_nome(email):
    """Extrai nome fantasia do email quando possível"""
    local = email.split('@')[0]
    # Remove numeros e pontuacao
    nome = re.sub(r'[\d._-]+', ' ', local).strip()
    if len(nome) < 3:
        return email.split('@')[0][:20].capitalize()
    return nome[:30].title()

novos = 0
pulados_csv = 0
pulados_extra = 0

for email in emails:
    email_lower = email.strip().lower()
    
    # Pula se já existe
    if email_lower in existentes:
        pulados_extra += 1
        continue
    if email_lower in leads_emails:
        pulados_csv += 1
        continue
    
    nome = extrair_nome(email)
    segmento = estimar_segmento(email)
    cidade = 'Tiete/SP'  # default - a maioria é de Tietê
    
    # Tenta identificar cidade no email/nome
    cidades = ['Tiete', 'Cerquilho', 'Capivari', 'Itu', 'Sorocaba', 'Piracicaba', 
               'Tatui', 'Porto Feliz', 'Laranjal Paulista', 'Salto', 'Indaiatuba',
               'Campinas', 'Jundiai', 'Valinhos', 'Vinhedo', 'Louveira', 'Itupeva']
    email_text = (email + ' ' + nome).lower()
    for cid in cidades:
        if cid.lower() in email_text:
            cidade = f'{cid}/SP'
            break
    
    extra.append({
        'nome': nome,
        'empresa': nome,
        'email': email_lower,
        'cidade': cidade,
        'segmento': segmento,
        'fonte': 'rede_credenciada_prefeituras'
    })
    existentes.add(email_lower)
    novos += 1

print(f"\nNovos leads adicionados: {novos}")
print(f"Pulados (ja na fila extra): {pulados_extra}")
print(f"Pulados (ja no leads.csv): {pulados_csv}")
print(f"Total fila extra: {len(extra)}")

# Salva
with open(extra_path, 'w', encoding='utf-8') as f:
    json.dump(extra, f, ensure_ascii=False, indent=2)
print(f"\nSalvo em {extra_path}")

# Salva também metadados do processo
meta = {
    'fonte': 'rede_credenciada_prefeituras',
    'cidades_origem': dados['cidades'],
    'pdfs_processados': ['tiete_mega', 'tiete_sodexo', 'tiete_up', 'tiete_verocheque'],
    'novos_leads_importados': novos,
    'total_fila_extra': len(extra)
}
with open(os.path.join(BASE, 'importacao_rede_credenciada_meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print("Meta salva.")