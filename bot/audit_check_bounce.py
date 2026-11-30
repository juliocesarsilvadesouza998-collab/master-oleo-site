import csv, json

# Check bounces.json emails that exist in leads.csv but are NOT marked bounce
with open('C:/Users/julio/master-oleo-site/bot/bounces.json', 'r', encoding='utf-8') as f:
    bounces = json.load(f)

with open('C:/Users/julio/master-oleo-site/bot/leads.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    all_leads = list(reader)

# Build email->[rows] map
email_to_leads = {}
for row in all_leads:
    e = row.get('email','').strip().lower()
    if e:
        email_to_leads.setdefault(e, []).append(row)

print("=== BOUNCE.JSON EMAILS QUE EXISTEM NO CSV MAS STATUS != BOUNCE ===")
found_any = False
for email in bounces:
    el = email.lower()
    if el in email_to_leads:
        for row in email_to_leads[el]:
            st = row.get('status','').strip()
            if st != 'bounce':
                found_any = True
                print(f"  {email} -> ID {row.get('id','')} | {row.get('empresa','')} | status={st}")

if not found_any:
    print("  Nenhum - todos os emails que existem no CSV já estão como bounce.")

# Also check emails in bounces.json that don't exist in CSV at all
print()
print("=== BOUNCE.JSON EMAILS SEM CORRESPONDENCIA NO CSV ===")
no_match = [e for e in bounces if e.lower() not in email_to_leads]
if no_match:
    print(f"  {len(no_match)} emails em bounces.json sem lead correspondente:")
    for e in no_match:
        print(f"    {e}")
else:
    print("  Todos os emails em bounces.json têm lead correspondente.")