# PLANO DE EXPANSÃO COMERCIAL — MASTER ÓLEO
Base: 30/11/2026 · Salto/SP · 8+ anos de operação · autor do plano: agente IA (com dados medidos no próprio sistema)

---

## PARTE 1 — ANÁLISE DA OPERAÇÃO (capacidade, custo e limite real)

### 1.1 O que a operação já tem montada

| Peça | Estado |
|---|---|
| Tabela comercial escalonada (200 → 10.000+ L/mês) | **pronta** — `bot/proposta_contrato.py`: R$ 1,20/L (200–499) até R$ 2,20/L (10.000+), +R$ 0,10 exclusividade, +R$ 0,05 consolidação |
| Proposta em PDF/HTML com assinatura | **pronta** — gerada automaticamente por lead |
| Relatório ESG / certificado de impacto | **pronto** — `bot/relatorio_esg.py` |
| Descaracterização (corte do passivo do gerador) | **serviço existente**, oferecido como cortesia |
| MTR + certificado de destinação | **opera** — é o argumento que fecha com indústria |
| Base de contatos | 521 no CRM + 229 industriais extraídos + 4 frentes minerando agora |
| Motor de prospecção por e-mail | **existe e está esgotado** (0,9% de resposta humana em 467 envios; 21% de bounce) |
| Canal de voz | **praticamente não usado** — 45 dias sem resposta humana e zero ligações registradas |

### 1.2 Custo real de uma coleta (modelo corrigido hoje)

O módulo de logística (`bot/logistica_rotas.py`) tratava o preço de **compra** (R$ 2,00/L) como se fosse
**receita** e ignorava o custo do material — mostrava "90% de margem" em qualquer distância. Corrigi para:
`margem = litros vendáveis × preço de venda − custo do material − logística`, com parâmetros explícitos.

Premissas (referências do próprio projeto): venda do UCO tratado **R$ 5.000/t ≈ R$ 4,60/L**; perda de
8% na decantação/filtragem; logística R$ 0,70/km + R$ 45/h (≈1h de carga/descarga por viagem).

### 1.3 O número que decide tudo: litros mínimos por viagem

**Comprando a R$ 2,00/L** (contribuição de R$ 2,23 por litro):

| Distância (ida) | Cidade de referência | Custo ida+volta | Litros para empatar |
|---|---|---|---|
| 10 km | Salto/Itu | R$ 79 | **35 L** |
| 22 km | Indaiatuba | R$ 120 | **54 L** |
| 25 km | Capivari | R$ 130 | **58 L** |
| 35 km | Cerquilho | R$ 164 | **73 L** |
| 45 km | Sorocaba / Americana | R$ 198 | **89 L** |
| 55 km | Campinas | R$ 232 | **104 L** |
| 62 km | Piracicaba | R$ 256 | **115 L** |
| 90 km | — | R$ 351 | **157 L** |
| 120 km | — | R$ 453 | **203 L** |
| 200 km | — | R$ 725 | **325 L** |

**O mesmo cálculo comprando a R$ 3,00/L** (seu teto em Itu e Indaiatuba): a contribuição cai de R$ 2,23
para **R$ 1,23/L** e o ponto de equilíbrio quase **dobra**: 64 L a 10 km · 97 L a 22 km · 106 L a 25 km.

> **Exemplo que resume o risco:** 100 litros coletados em Indaiatuba.
> A R$ 2,00/L → margem de **R$ 103** (24%). A R$ 3,00/L → margem de **R$ 3,40** (0,8%) — a viagem é trabalho de graça.
> **Conclusão operacional: o teto de R$ 3,00/L só se paga com volume alto ou com a parada dentro de rota com outros pontos.**

### 1.4 Limites e alavancas (o que a operação NÃO pode fazer)

1. **Não existe coleta isolada barata.** O gargalo não é o cliente pequeno — é a **densidade de paradas por km**.
   400 L a 10 km deixa R$ 814 de margem (+48%); os mesmos 400 L a 200 km deixam R$ 168 (+10%).
2. **Distância acima de 90 km** exige 157 L em um único ponto — na prática só indústria fecha essa conta.
3. **Receita que ninguém está vendendo:** material com **menos de 20% de óleo** deve ser cobrado como
   **retirada de resíduo (R$ 1,50/L, descontando o óleo recuperável)** — está na política comercial e não
   aparece em nenhum material de prospecção. É dinheiro entrando em vez de saindo.
4. **Perda de 8%** é a referência de trabalho: água e borra não se vendem, se pagam. Cliente que entrega
   óleo seco vale mais que cliente que entrega volume sujo — **precificar isso é alavanca de margem**.

---

## PARTE 2 — ONDE ESTÁ O DINHEIRO (mapa de segmentos)

Critério: **litros por visita** × **recorrência** × **densidade na região de Salto** × **facilidade de chegar
ao decisor** (compras/qualidade/meio ambiente). Ordem de prioridade comercial:

| # | Segmento | Litros por visita | Recorrência | Decisor | Por que está nesta posição |
|---|---|---|---|---|---|
| **1** | **Indústrias de óleos vegetais, gorduras e margarinas** (CNAE 1041-4/00, 1042-2/00, 1043-1/00) | 500–2.270 L/mês | contínua | qualidade / meio ambiente | Caso real (Concepta: 6–25 t/ano). Fora de especificação e vencido = passivo que eles querem documentar. Densidade em Campinas/Valinhos/Itu/Indaiatuba. |
| **2** | **Fritura industrial**: snacks, salgadinhos, batata congelada, empanados, salgados congelados | 200–2.000 L/mês | diária | qualidade / PCP | Óleo trocado por tempo, não por acidez — geração previsível. Volume por fábrica é o maior do setor alimentício. |
| **3** | **Cozinhas industriais e refeições coletivas** (catering, refeitórios de indústria) | 100–800 L/mês | diária | compras / gestor do contrato | Alto volume, decisor acessível, contrato recorrente de longo prazo. |
| **4** | **Atacadistas, distribuidores e cash & carry** | 100–600 L/mês | semanal | compras / qualidade | Onde aparece **estoque vencido** (margarina, maionese, óleo) — passivo que eles não conseguem jogar fora legalmente. |
| **5** | **Redes de restaurantes, fast-food e padarias de grande porte** | 100–500 L/mês por unidade | diária | operações / franqueado | Já é o pão de cada dia da operação; valor está em **consolidar várias unidades num contrato** (bônus de consolidação). |
| **6** | **Hotéis, resorts e buffets** | 60–300 L/mês | diária/sazonal | A&B / gerente geral | Bom volume, sazonalidade forte, decisor único. |
| **7** | **Fábricas de massas, biscoitos e sorvetes** | 80–400 L/mês | semanal | qualidade | Usam margarina/gordura em volume; resíduo fora de spec é frequente. |
| **8** | **Supermercados com rotisserie/fritura** | 40–200 L/mês por loja | semanal | operações | Volume menor por loja, mas **rede = consolidação**. |
| — | **Fertilizantes, bioestimulantes e biológicos** | — | — | — | Muitos **usam** óleo residual como insumo: são **concorrentes de compra ou parceiros**, não geradores. Prospecção reversa: vender para eles o material tratado. |

**Tese comercial central:** o dinheiro desta operação está em **volume industrial + densidade de rota**,
não em número de restaurantes. Um único gerador industrial substitui dezenas de pontos pequenos — e o
discurso que abre a porta é **passivo e documento (MTR/certificado)**, não preço.

---

## PARTE 3 — A MÁQUINA DE PROSPECÇÃO (construída, não sugerida)

| Canal | Como está sendo usado | Estado |
|---|---|---|
| **Mineração por CNAE** (base pública) | 1041-4/00, 1042-2/00, 1043-1/00 + fritura industrial | **4 frentes rodando agora**; Prospector do cron fará isso todo dia às 09:00 |
| **Telefone** (o canal que funciona) | Folha de ligações priorizada com script | **pronta** — `ops/folha_ligacoes.py` (Agenda Cheia) e `comercial/abordagem-industrial.md` (Master Óleo) |
| **Google Maps / Google** | Busca por segmento + cidade com telefone | operando nas frentes de mineração |
| **Instagram / Facebook** | Carrinho de fritura visível, bio com WhatsApp | usado na mineração |
| **LinkedIn** | Localizar com quem falar (compras, qualidade, meio ambiente) | **frente nova rodando** |
| **Associações e eventos** | ABIA, ABRAS, ABAD, Sindicatos, FISPAL Food Service/Tecnologia | **frente nova rodando** |
| **E-mail** | Só como cartão de visita **depois** da ligação | canal esgotado (0,9%) — não será usado para volume |
| **Parcerias** | Representantes de equipamentos de fritura, distribuidores de alimento, contabilidades industriais, instaladores de cozinha industrial | a estruturar |

**Regra de prospecção que passa a valer:** nenhum alvo novo entra na fila sem **telefone** e sem a indicação
da área a procurar (qualidade, meio ambiente, compras). Alvo sem telefone é alvo inútil.

---

## PARTE 4 — O QUE ESTOU EXECUTANDO AGORA

1. **4 frentes de mineração industrial** (do ciclo anterior): telefone das 229 da base + indústrias novas
   por CNAE na região, no interior de SP e na linha "estoque vencido".
2. **3 frentes novas** (nesta missão): massas/biscoitos/batata congelada/congelados; atacadistas,
   distribuidores, catering, fast-food, hotéis e supermercados de grande porte; e o mapa de **quem procurar**
   (LinkedIn) + associações/eventos do setor.
3. **Modelo de rentabilidade corrigido** (`logistica_rotas.py`) — a partir de agora nenhuma coleta é fechada
   sem passar por `--breakeven`: se o ponto não paga a viagem, ou entra em rota, ou vira serviço cobrado.
4. **Playbook industrial** (`comercial/abordagem-industrial.md`) e persona de atendimento atualizada.

### Indicadores que passam a ser medidos (semanais)

Ligações feitas · conversas com decisor · amostras pedidas · amostras recebidas · laudos emitidos ·
contratos fechados · litros/mês contratados · **litros por viagem** · **margem por litro** ·
**litros mínimos vs coletados** (a viagem pagou?) · receita de retirada de resíduo (R$ 1,50/L).

### Metas de atividade (30 dias) — atividade, não promessa

- 150 alvos industriais no banco, **com telefone** e área de contato.
- 60 ligações (6/dia em 10 dias úteis), 15 conversas com decisor, 8 pedidos de amostra.
- 2 contratos de coleta recorrente com indústria/atacadista (500+ L/mês cada) ou 5 consolidados em rota.
- 1 receita nova de serviço (retirada de material <20% de óleo) — linha que não existe hoje.
