#!/usr/bin/env python3
"""Analyze leads.csv and report counts by status."""
import csv, os
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(BASE, 'leads.csv')

leads = []
statuses = Counter()
sources = Counter()

with open(path, newline='', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        leads.append(row)
        statuses[row.get('status','')] += 1
        src = row.get('fonte','')
        if src:
            sources[src] += 1

print(f'Total leads: {len(leads)}')
print(f'\n--- Status ---')
for k, v in sorted(statuses.items()):
    print(f'  {k}: {v}')

print(f'\n--- Fontes (top 10) ---')
for k, v in sources.most_common(10):
    print(f'  {k}: {v}')

print(f'\n--- Últimos 5 respondidos ---')
responded = [l for l in leads if l.get('status') == 'respondido']
for l in responded[-5:]:
    print(f'  {l.get("empresa","?")} | {l.get("email","?")} | {l.get("cidade","?")}')

# Count novos without criado_em (unprocessed)
novos = [l for l in leads if l.get('status') == 'novo']
sem_data = [l for l in novos if not l.get('criado_em','').strip()]
print(f'\n--- Novos sem criado_em: {len(sem_data)} (nunca processados) ---')

# Novos com data (já receberam boas-vindas?)
com_data = [l for l in novos if l.get('criado_em','').strip()]
print(f'--- Novos com criado_em: {len(com_data)} ---')
for l in com_data[:3]:
    print(f'  {l.get("empresa","?")} | criado: {l.get("criado_em","?")}')

# Check if any lead changed since last run
print(f'\n--- Últimos 5 "sequencia" ---')
seq = [l for l in leads if l.get('status') == 'sequencia']
for l in seq[-5:]:
    print(f'  {l.get("empresa","?")} | boas_vindas: {l.get("boas_vindas_em","")[:10]}')
