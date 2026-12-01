"""Generate industrial call sheet from fila_prospeccao_extra.json"""
import json, datetime

with open('fila_prospeccao_extra.json') as f:
    fila = json.load(f)

OIL = ['oleo','oleos','gorduras','margarina','biodiesel','palma','abacate']
BIG = ['cargill','bunge','brf','pepsico','mars','cacau show','bauducco',
       'granol','agropalma','imcopa','jaguacy','ems','sanofi','eurofarma',
       'muffato','savegnago','tenda','carrefour','assai','atacadao',
       'pepsi','nestle','unilever','camil','dori','fugini','predilecta',
       'kopenhagen','ellos','unigra','aak','crista','oleon','oleo','select']

priority = []
for item in fila:
    seg = (item.get('segmento','')+' '+item.get('nome','')+' '+item.get('empresa','')).lower()
    score = 0
    if any(k in seg for k in OIL): score += 3
    for b in BIG:
        if b in seg: score += 2
    if score > 0:
        priority.append({'score': score, 'item': item})

priority.sort(key=lambda x: x['score'], reverse=True)
print(f"Prioridade: {len(priority)}/403")

now = datetime.datetime.now().strftime('%d/%m/%Y %H:%M')
lines = [
    "# Fila Industrial — Prioridade por Telefone",
    f"Gerado: {now}",
    f"Total prioridade: {len(priority)}/403 na fila extra",
    "**Instrucao:** Ligue antes de email. Nunca citar valor no 1o contato.",
    ""
]

for entry in priority[:40]:
    item = entry['item']
    lines.append(f"## {item['nome']} ({item['empresa']})")
    lines.append(f"- **Segmento:** {item.get('segmento','')}")
    lines.append(f"- **Cidade:** {item.get('cidade','')}")
    lines.append(f"- **Email:** {item.get('email','')}")
    lines.append(f"- **Prioridade:** {entry['score']}/5")
    lines.append("")

with open('folha_ligacao_industriais.md','w') as f:
    f.write('\n'.join(lines))

print("Call sheet: folha_ligacao_industriais.md generated")