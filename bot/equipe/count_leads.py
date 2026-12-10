import csv, json
from collections import Counter

c = Counter()
with open('C:/Users/julio/master-oleo-site/bot/leads.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        c[row.get('status','?')] += 1

print('Total:', sum(c.values()))
for k,v in c.most_common():
    print(f'  {k}: {v}')
