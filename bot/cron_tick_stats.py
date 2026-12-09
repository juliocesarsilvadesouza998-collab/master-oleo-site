"""Quick stats for cron tick - run once per cycle"""
import csv, json
from collections import Counter

with open('leads.csv', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    leads = list(reader)

total = len(leads)
status = Counter(l.get('status','') for l in leads)
fonte = Counter(l.get('fonte','') for l in leads)
respondidos = [l for l in leads if l.get('status') == 'respondido']
bounce_total = sum(1 for l in leads if l.get('status') == 'bounce')

print(json.dumps({
    'total': total,
    'status': dict(status),
    'fonte': dict(fonte),
    'respondidos': len(respondidos),
    'bounce_total': bounce_total
}, ensure_ascii=False, indent=2))
