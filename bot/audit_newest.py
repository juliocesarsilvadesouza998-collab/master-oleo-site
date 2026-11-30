import csv

with open('C:/Users/julio/master-oleo-site/bot/leads.csv', 'r', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

print(f'Total leads: {len(rows)}')
newest = sorted(rows, key=lambda x: int(x.get('id','0').split('_')[0].split('-')[0]) if x.get('id','0').isdigit() else 0, reverse=True)[:5]
for r in newest:
    print(f"  ID {r['id']} | {r.get('empresa','')[:40]} | {r['email']} | status={r['status']}")

# Count changes from 518 to 521
novo_count = sum(1 for r in rows if r.get('status','').strip() == 'novo')
bounce_count = sum(1 for r in rows if r.get('status','').strip() == 'bounce')
resp_count = sum(1 for r in rows if r.get('status','').strip() == 'respondido')
desc_count = sum(1 for r in rows if r.get('status','').strip() == 'descartado')
enc_count = sum(1 for r in rows if r.get('status','').strip() == 'encerrado')
print(f'\nnovo={novo_count} bounce={bounce_count} respondido={resp_count} descartado={desc_count} encerrado={enc_count}')