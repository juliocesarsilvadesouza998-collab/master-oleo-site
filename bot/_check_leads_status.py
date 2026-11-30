#!/usr/bin/env python3
import csv, os
base = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(base, 'leads.csv')
if not os.path.exists(path):
    print("leads.csv nao encontrado")
    exit()
rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
print(f"Total leads: {len(rows)}")
counts = {}
for r in rows:
    s = r.get('status','')
    counts[s] = counts.get(s,0)+1
for k,v in sorted(counts.items(), key=lambda x:-x[1]):
    print(f"  {k}: {v}")
print("---")
# Mostra leads com status interesse/negociacao/respondido que tem volume
for r in rows:
    s = r.get('status','')
    if s in ('respondido','interesse','negociacao'):
        vol = r.get('volume','') or '-'
        empresa = (r.get('empresa','') or '')[:40]
        ult = (r.get('ultima_resposta','') or '')[:80]
        email = (r.get('email','') or '')
        print(f"  {s:15s} | {empresa:40s} | vol:{vol:10s} | {email:35s} | {ult}")