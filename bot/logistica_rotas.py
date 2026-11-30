#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Master Óleo — RENTABILIDADE DE ROTAS E REGIÕES
==============================================
Analisa a rentabilidade por região/fornecedor antes de fechar contrato,
evitando coleta que não cobre o custo de deslocamento.

Regras comerciais preservadas (fonte: política comercial):
  - Compra de óleo coletado: R$ 2,00/L
  - Retirada de água com soda: óleo recuperável abate o serviço
  - Material <20% de óleo: avaliar como retirada de resíduo a R$ 1,50/L,
    descontando o óleo recuperável

Uso:
  python logistica_rotas.py --regioes          # lista regiões conhecidas
  python logistica_rotas.py --calcular REGIAO VOLUME_MENSAL_L --distancia KM
  python logistica_rotas.py --tabela           # tabela de referência por distância
"""
import argparse, os

# Custo de deslocamento (referência: caminhonete/van — diesel R$ 6,30/L, 9 km/L)
CUSTO_KM = 0.70          # R$ por km rodado (combustível + manutenção)
TEMPO_H = 45.0           # custo hora (operação) em R$ — ajustável
VELOC_MEDIA = 45.0       # km/h em área urbana/interior

REGIOES = {
    "Salto (base)": 0,
    "Itu": 12,
    "Indaiatuba": 22,
    "Sorocaba": 45,
    "Campinas": 55,
    "Jundiaí": 40,
    "Piracicaba": 62,
    "Americana": 45,
    "Hortolândia": 40,
    "Valinhos": 48,
    "Vinhedo": 42,
    "Capivari": 25,
    "Cerquilho": 35,
    "Tietê": 42,
    "Salto de Pirapora": 60,
    "Itapetininga": 110,
    "São José do Rio Preto": 380,  # desmoldante (viagem dedicada)
}


def rentabilidade(regiao, volume_l, distancia_km, preco_compra=2.00, preco_venda=4.60,
                  perda_pct=0.08, custo_extra=0.0, ida_volta=True):
    """Margem REAL de uma coleta — corrigido em 30/11/2026.

    O modelo antigo chamava de "receita" o que na verdade é o preço de COMPRA do óleo
    (R$ 2,00/L) e ignorava o custo do material e o preço de venda — por isso mostrava
    "90% de margem" em qualquer distância. Aqui:

      preco_compra = o que PAGAMOS ao gerador por litro (tabela comercial; teto R$ 3,00 só em Itu/Indaiatuba)
      preco_venda  = o que a usina paga pelo material tratado (referência do projeto: R$ 5.000/t ≈ R$ 4,60/L)
      perda_pct    = fração perdida na decantação/filtragem (água e borra) — 8% é o padrão de trabalho
      custo_extra  = soda/tratamento/embalagem por litro, quando houver
    """
    km_total = distancia_km * 2 if ida_volta else distancia_km
    custo_km_total = km_total * CUSTO_KM
    horas = km_total / VELOC_MEDIA + 1.0  # +1h para carga/descarga/documentação
    custo_tempo = horas * TEMPO_H
    custo_logistica = custo_km_total + custo_tempo

    litros_vendaveis = volume_l * (1 - perda_pct)
    receita = litros_vendaveis * preco_venda
    custo_material = volume_l * preco_compra
    custo_tratamento = volume_l * custo_extra
    custo_total = custo_logistica + custo_material + custo_tratamento
    margem = receita - custo_total
    margem_l = (margem / volume_l) if volume_l else 0.0

    return {
        "regiao": regiao, "distancia_km": distancia_km, "km_total": round(km_total),
        "custo_km": round(custo_km_total, 2), "custo_tempo": round(custo_tempo, 2),
        "custo_logistica": round(custo_logistica, 2),
        "custo_material": round(custo_material, 2),
        "custo_total": round(custo_total, 2), "volume_l": volume_l,
        "litros_vendaveis": round(litros_vendaveis, 1),
        "receita": round(receita, 2), "margem": round(margem, 2),
        "margem_por_litro": round(margem_l, 2),
        "margem_pct": round(margem / receita * 100, 1) if receita else 0.0,
    }


def litros_minimos(distancia_km, preco_compra=2.00, preco_venda=4.60, perda_pct=0.08,
                   custo_extra=0.0, margem_alvo=0.0):
    """Quantos litros por viagem essa distância exige para fechar no zero (ou na margem alvo)."""
    km_total = distancia_km * 2
    custo_logistica = km_total * CUSTO_KM + (km_total / VELOC_MEDIA + 1.0) * TEMPO_H
    contrib = preco_venda * (1 - perda_pct) - preco_compra - custo_extra
    if contrib <= 0:
        return None, contrib, round(custo_logistica, 2)
    return (custo_logistica + margem_alvo) / contrib, contrib, round(custo_logistica, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--regioes", action="store_true")
    ap.add_argument("--tabela", action="store_true")
    ap.add_argument("--breakeven", action="store_true", help="litros mínimos por viagem, por distância")
    ap.add_argument("--calcular", nargs=3, metavar=("REGIAO", "VOLUME_L", "DIST_KM"))
    ap.add_argument("--compra", type=float, default=2.00, help="preço pago ao gerador (R$/L)")
    args = ap.parse_args()

    if args.regioes:
        print("=== DISTÂNCIAS DE REFERÊNCIA (km de Salto/SP) ===")
        for reg, km in sorted(REGIOES.items(), key=lambda x: x[1]):
            bar = "#" * min(int(km / 5), 30)
            print(f"  {reg:28s} {km:3d} km {bar}")
        return

    if args.breakeven:
        print(f"=== LITROS MÍNIMOS POR VIAGEM (compra R$ {args.compra:.2f}/L · venda R$ 4,60/L · perda 8%) ===")
        print(f"  {'distância':>10} | {'custo ida+volta':>16} | {'contrib./L':>11} | {'litros p/ empatar':>18}")
        for km in [10, 12, 22, 25, 35, 45, 55, 62, 90, 120, 200, 380]:
            lit, contrib, custo = litros_minimos(km, preco_compra=args.compra)
            lim = "— (não paga nem com volume)" if lit is None else f"{lit:,.0f} L"
            print(f"  {km:>8} km | R$ {custo:>13.2f} | R$ {contrib:>8.2f} | {lim:>18}")
        return

    if args.tabela:
        print(f"=== MARGEM REAL POR DISTÂNCIA (400 L · compra R$ {args.compra:.2f}/L · venda R$ 4,60/L · perda 8%) ===")
        for km in [10, 25, 45, 60, 90, 120, 200]:
            r = rentabilidade("—", 400, km, preco_compra=args.compra)
            print(f"  {km:3d} km: custo R$ {r['custo_total']:7.2f} | "
                  f"receita R$ {r['receita']:7.2f} | margem R$ {r['margem']:8.2f} "
                  f"({r['margem_pct']:+.1f}%) | R$ {r['margem_por_litro']:+.2f}/L")
        return

    if args.calcular:
        regiao, volume, dist = args.calcular[0], int(args.calcular[1]), int(args.calcular[2])
        r = rentabilidade(regiao, volume, dist, preco_compra=args.compra)
        print(f"=== RENTABILIDADE — {r['regiao']} ===")
        print(f"  Distância (ida)         : {r['distancia_km']} km   (ida e volta: {r['km_total']} km)")
        print(f"  Custo logística         : R$ {r['custo_logistica']:.2f} "
              f"(km R$ {r['custo_km']:.2f} + tempo R$ {r['custo_tempo']:.2f})")
        print(f"  Custo do material       : R$ {r['custo_material']:.2f}  (R$ {args.compra:.2f}/L pagos ao gerador)")
        print(f"  Custo total             : R$ {r['custo_total']:.2f}")
        print(f"  Volume coletado         : {r['volume_l']} L  →  vendáveis {r['litros_vendaveis']} L")
        print(f"  Receita (R$ 4,60/L)     : R$ {r['receita']:.2f}")
        print(f"  MARGEM                  : R$ {r['margem']:.2f} ({r['margem_pct']:+.1f}% | "
              f"R$ {r['margem_por_litro']:+.2f}/L)")
        if r["margem"] < 0:
            print("  ⚠️  COLETA PREJUDICA — renegociar valor, agrupar com outra ou cobrar como serviço.")
        elif r["margem_pct"] < 20:
            print("  ⚠️  Margem apertada — agrupar coleta na região para diluir custo.")
        else:
            print("  ✅ Margem saudável.")
        return

    print("Uso: --regioes | --tabela | --breakeven | --calcular REGIAO VOLUME_L DIST_KM [--compra 2.00]")


if __name__ == "__main__":
    main()
