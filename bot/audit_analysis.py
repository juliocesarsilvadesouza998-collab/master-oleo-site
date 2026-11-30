import csv, json
from collections import Counter

# 1) Count leads by status
with open('C:/Users/julio/master-oleo-site/bot/leads.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    statuses = Counter()
    bounce_with_welcome = []
    all_leads = list(reader)

for row in all_leads:
    s = row.get('status','').strip()
    statuses[s] += 1
    if s == 'bounce' and row.get('boas_vindas_em','').strip():
        bounce_with_welcome.append((row.get('id',''), row.get('email',''), row.get('boas_vindas_em','')))

print('=== LEADS POR STATUS ===')
for k,v in sorted(statuses.items(), key=lambda x:-x[1]):
    print(f'  {k}: {v}')
print(f'  Total: {sum(statuses.values())}')
print()

# 2) Bounce with boas_vindas_em
print('=== BOUNCE COM BOAS_VINDAS_EM ===')
if bounce_with_welcome:
    for item in bounce_with_welcome:
        print(f'  ID {item[0]} - {item[1]} - boas_vindas_em: {item[2]}')
else:
    print('  Nenhum - consistente.')
print()

# 3) Check bounces.json vs leads.csv
with open('C:/Users/julio/master-oleo-site/bot/bounces.json', 'r', encoding='utf-8') as f:
    bounces = json.load(f)

leads_bounce_set = set()
for row in all_leads:
    if row.get('status','').strip() == 'bounce':
        leads_bounce_set.add(row.get('email','').strip().lower())

not_marked = []
for email in bounces:
    if email.lower() not in leads_bounce_set:
        not_marked.append(email)

print('=== VERIFICAÇÃO BOUNCE CACHE vs CSV ===')
print(f'  Emails em bounces.json: {len(bounces)}')
print(f'  Leads com status bounce no CSV: {len(leads_bounce_set)}')
if not_marked:
    print(f'  DISCREPÂNCIA - {len(not_marked)} em bounces.json sem bounce no CSV:')
    for e in not_marked:
        print(f'    {e}')
else:
    print('  OK - Todos consistentes.')
print()

# 4) Respondidos summary
respondidos = [r for r in all_leads if r.get('status','').strip() == 'respondido']
print(f'=== LEADS RESPONDIDOS: {len(respondidos)} ===')
for r in respondidos:
    print(f'  ID {r.get("id","")} - {r.get("empresa","")} - {r.get("email","")}')