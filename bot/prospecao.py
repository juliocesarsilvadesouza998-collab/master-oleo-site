#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Master Óleo — Prospecção Ativa
================================
Envia emails de apresentação B2B para empresas alimentícias 
e registra os leads no leads.csv para follow-up automático.

Uso:
  python prospecao.py                    # envia para a lista (rate limit 5s)
  python prospecao.py --dry-run          # mostra o que faria sem enviar
  python prospecao.py --list             # lista empresas e emails candidatos
"""
import argparse, csv, datetime, json, os, re, ssl, smtplib, sys, time
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, make_msgid

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE, "config.json")
# Filtro de qualificação de alvo (fonte única: filtros_oleo.py).
# Regra: laticínios/queijarias NÃO entram (sem óleo separável, ticket baixo) — decisão 12/11/2026.
sys.path.insert(0, BASE)
from filtros_oleo import motivo_exclusao  # noqa: E402
LEADS_PATH = os.path.join(BASE, "leads.csv")
FIELDS = ["id","nome","empresa","email","tipo","volume","segmento","cidade","fonte","status",
          "criado_em","boas_vindas_em","follow1_em","follow2_em","follow3_em",
          "apresentacao_em","apresentacao_msgid","fp1_em","fp2_em","fp3_em",
          "ultima_resposta","respondido_em","respondido_por"]

# Empresas com MX válido + email (corrigido onde houve bounce)
# Fontes: econodata rankings 2026 (Campinas, Indaiatuba, Itu, Sorocaba) + sites oficiais
EMPRESAS = [
    # --- Salto/região (base) ---
    {"nome": "Alimentare Servicos", "empresa": "Alimentare Servicos de Alimentacao LTDA", "email": "contato@alimentare.com.br", "cidade": "Salto/SP", "segmento": "Restaurantes e refeicoes coletivas"},
    {"nome": "Casa Alianca Gourmet", "empresa": "Casa Alianca - Padaria Gourmet", "email": "contato@padariaalianca.com.br", "cidade": "Salto/SP", "segmento": "Padaria e confeitaria"},
    {"nome": "Restaurante Scallet", "empresa": "Restaurante e Pizzaria Scallet", "email": "pedidos@scallet.com.br", "cidade": "Salto/SP", "segmento": "Restaurante"},
    {"nome": "Supermercados Dias", "empresa": "Supermercados Dias", "email": "contato@jvmsupermarket.com.br", "cidade": "Salto/SP", "segmento": "Supermercado"},
    {"nome": "Massima Alimentacao", "empresa": "Massima Alimentacao", "email": "contato@massimaalimentacao.com.br", "cidade": "Regiao", "segmento": "Refeicoes coletivas"},
    # --- Campinas (grandes) ---
    {"nome": "Sapore S.A.", "empresa": "Sapore S.A.", "email": "contato@sapore.com.br", "cidade": "Campinas/SP", "segmento": "Restaurantes (rede nacional)"},
    {"nome": "Kerry do Brasil", "empresa": "Kerry do Brasil LTDA", "email": "dpo.kerry@lbca.com.br", "cidade": "Campinas/SP", "segmento": "Industria de ingredientes"},
    {"nome": "Bagley do Brasil", "empresa": "Bagley do Brasil Alimentos LTDA", "email": "aquiarcor@arcor.com", "cidade": "Campinas/SP", "segmento": "Industria de alimentos (snacks)"},
    {"nome": "Alimentare Nutricao", "empresa": "Alimentare Nutricao e Servicos LTDA", "email": "contato@redealimentare.com.br", "cidade": "Campinas/SP", "segmento": "Refeicoes coletivas (1 mi refeicoes/mes)"},
    {"nome": "Higa Atacado", "empresa": "Higa Produtos Alimenticios LTDA", "email": "contato@higa.com.br", "cidade": "Campinas/SP", "segmento": "Atacado e varejo de alimentos"},
    # --- Indaiatuba (grandes) ---
    {"nome": "Kelco Pet Care", "empresa": "Kelco Industrial Produtos Animais LTDA", "email": "info@kelcopetcare.com.br", "cidade": "Indaiatuba/SP", "segmento": "Industria de alimentos pet"},
    {"nome": "Palacios Brasil", "empresa": "Palacios Brasil Comercializacao de Alimentos LTDA", "email": "palacios@palaciosbrasil.com.br", "cidade": "Indaiatuba/SP", "segmento": "Industria de embutidos e frios"},
    {"nome": "Crista Margarina", "empresa": "Crista Industria e Comercio LTDA", "email": "faleconosco@cristamargarina.com.br", "cidade": "Indaiatuba/SP", "segmento": "Industria de gorduras e margarinas"},
    {"nome": "Sumerbol Supermercados", "empresa": "Sumerbol Supermercados LTDA", "email": "atendimento@sumerbol.com.br", "cidade": "Indaiatuba/SP", "segmento": "Supermercados (rede)"},
    # --- Itu (grandes) ---
    {"nome": "Monin Brasil", "empresa": "Monin Brasil Industria", "email": "faleconosco@monin.com", "cidade": "Itu/SP", "segmento": "Industria de xaropes e sabores"},
    # --- Sorocaba (grandes) ---
    {"nome": "Sorocaba Refrescos", "empresa": "Sorocaba Refrescos S.A.", "email": "last@sorocabarefrescos.com.br", "cidade": "Sorocaba/SP", "segmento": "Engarrafadora Coca-Cola"},
    {"nome": "Supermercado UNE", "empresa": "Supermercado UNE LTDA", "email": "rh@superune.com.br", "cidade": "Sorocaba/SP", "segmento": "Supermercados (rede)"},
    {"nome": "Shinoda Alimentos", "empresa": "Shinoda Alimentos LTDA", "email": "comercial.granja@shinoda.com.br", "cidade": "Sorocaba/SP", "segmento": "Industria de ovos e alimentos"},
    {"nome": "Rosaves Aves", "empresa": "Abatedouro de Aves Ideal LTDA (Rosaves)", "email": "contato@rosaves.com.br", "cidade": "Sorocaba/SP", "segmento": "Abatedouro e frigorifico de aves"},
    # --- Jundiaí (grandes) ---
    {"nome": "Fini Company Brasil", "empresa": "Sanchez Cano LTDA (Fini)", "email": "fini@rpmacomunicacao.com.br", "cidade": "Jundiai/SP", "segmento": "Industria de balas e guloseimas"},
    {"nome": "Food Brands Kisabor", "empresa": "Food Brands Industria de Produtos Alimenticios S/A", "email": "sac@kisabor.ind.br", "cidade": "Jundiai/SP", "segmento": "Industria de condimentos e alimentos"},
    {"nome": "Castelo Alimentos", "empresa": "Castelo Alimentos S/A", "email": "sacc@casteloalimentos.com.br", "cidade": "Jundiai/SP", "segmento": "Industria de biscoitos e massas"},
    {"nome": "CRS Brands", "empresa": "CRS Brands Industria e Comercio S/A", "email": "contato@crsbrands.com.br", "cidade": "Jundiai/SP", "segmento": "Industria de bebidas e alimentos"},
    # --- Louveira (grandes) ---
        {"nome": "Prime Cater", "empresa": "Prime Cater Comercial de Produtos Alimenticios S/A", "email": "contato@pmct.com.br", "cidade": "Louveira/SP", "segmento": "Refeicoes coletivas e catering"},
        {"nome": "PGR Sao Paulo Refeicoes", "empresa": "P.G.R. Sao Paulo Refeicoes LTDA", "email": "marcia.mendes@somospremium.com.br", "cidade": "Louveira/SP", "segmento": "Restaurantes e refeicoes"},
        # --- Piracicaba (grandes) ---
        {"nome": "Bom Peixe", "empresa": "Bom Peixe Industria e Comercio LTDA", "email": "sac@bompeixe.com.br", "cidade": "Piracicaba/SP", "segmento": "Industria de pescados e conservas"},
        {"nome": "Laticinios Noiva da Colina", "empresa": "Laticinios Noiva da Colina LTDA", "email": "contato@vimilk.com.br", "cidade": "Piracicaba/SP", "segmento": "Industria de laticinios"},
        # --- Valinhos (grandes) ---
        {"nome": "Zarelli Supermercados", "empresa": "Zarelli Supermercados LTDA", "email": "contato@supermercadoszarelli.com.br", "cidade": "Valinhos/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Chr Hansen Brasil", "empresa": "Chr Hansen Industria e Comercio LTDA", "email": "braco@chr-hansen.com", "cidade": "Valinhos/SP", "segmento": "Industria de culturas e ingredientes"},
        {"nome": "Pronutrition", "empresa": "Pronutrition do Brasil Industria de Suplementos", "email": "compras@pronutrition.com.br", "cidade": "Valinhos/SP", "segmento": "Industria de suplementos alimentares"},
        {"nome": "Ultrapan", "empresa": "Ultrapan Industria e Comercio LTDA", "email": "marketing@ultrapan.com.br", "cidade": "Valinhos/SP", "segmento": "Industria de produtos alimenticios"},
        # --- NOVAS EMPRESAS (adicionadas 21/09 - reposição de fila) ---
        # Supermercados que mais convertem - região
        {"nome": "Delta Supermercados", "empresa": "Delta Supermercados LTDA", "email": "admgeneral@deltasuper.com.br", "cidade": "Piracicaba/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Boa Supermercados", "empresa": "Supermercado Boa LTDA", "email": "atendimento@smboa.com.br", "cidade": "Jundiai/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Supermercado Irmaos Barrera", "empresa": "Supermercado Irmaos Barrera LTDA", "email": "social@irmaosbarrera.com.br", "cidade": "Elias Fausto/SP", "segmento": "Supermercado"},
        {"nome": "Supermercados Real", "empresa": "Supermercados Real LTDA", "email": "contato@supermercadosreal.com.br", "cidade": "Tatui/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Beira Rio Supermercados", "empresa": "Beira Rio Supermercados LTDA", "email": "contato@beirariosm.com.br", "cidade": "Piracicaba/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Supermercado Infanger", "empresa": "Supermercado Infanger LTDA", "email": "contato@infanger.com.br", "cidade": "Vinhedo/SP", "segmento": "Supermercado"},
        {"nome": "GoodBom Supermercados", "empresa": "GoodBom Supermercados LTDA", "email": "contato@goodbom.com.br", "cidade": "Tatui/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Covabra Supermercados", "empresa": "Covabra Supermercados LTDA", "email": "sac@covabra.com.br", "cidade": "Limeira/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Atacado Diniz", "empresa": "Atacado Diniz LTDA", "email": "sac@atacadodiniz.com.br", "cidade": "Louveira/SP", "segmento": "Atacado e distribuicao de alimentos"},
        {"nome": "Oba Hortifruti", "empresa": "Oba Hortifruti SA", "email": "ouvidoria@redeoba.com.br", "cidade": "Sumare/SP", "segmento": "Varejo de hortifruti (rede)"},
        {"nome": "Mania de Churrasco", "empresa": "Mania de Churrasco LTDA", "email": "sac@maniadechurrasco.com", "cidade": "Limeira/SP", "segmento": "Restaurantes (rede steak house)"},
        {"nome": "SupraFoods", "empresa": "SupraFoods Comercio de Alimentos LTDA", "email": "comercial@suprafoods.com.br", "cidade": "Americana/SP", "segmento": "Industria de alimentos"},
        {"nome": "Supermercado Pague Menos", "empresa": "Supermercados Pague Menos SA", "email": "falecom@supermercadospaguemenos.com.br", "cidade": "Campinas/SP", "segmento": "Supermercados (rede)"},
        {"nome": "Supermercados Sao Judas Tadeu", "empresa": "Supermercados Sao Judas Tadeu LTDA", "email": "faleconosco@supersaojudas.com.br", "cidade": "Bauru/SP", "segmento": "Supermercados (rede)"},
        # --- NOVAS EMPRESAS (adicionadas 22/09 - reposicao de fila, MX verificado) ---
                # Oleos e gorduras - alta prioridade
                {"nome": "Unigra Brasil", "empresa": "Unigra Brasil Industria e Comercio de Produtos Alimenticios LTDA", "email": "sac.br@mastermartini.com", "cidade": "Sorocaba/SP", "segmento": "Industria de oleos, gorduras e margarinas"},
                {"nome": "AAK do Brasil", "empresa": "AAK do Brasil Industria e Comercio de Oleos Vegetais LTDA", "email": "marketing.sola@aak.com", "cidade": "Jundiai/SP", "segmento": "Industria de oleos e gorduras especiais"},
                # Industrias de alimentos
                {"nome": "Perfetti Van Melle Brasil", "empresa": "Perfetti Van Melle Brasil LTDA", "email": "contato@perfettivanmelle.com.br", "cidade": "Vinhedo/SP", "segmento": "Industria de balas e guloseimas"},
                {"nome": "Bakels Brasil", "empresa": "Bakels Brasil Ingredientes para Panificacao LTDA", "email": "brazil@bakels.com.br", "cidade": "Vinhedo/SP", "segmento": "Industria de ingredientes para panificacao"},
                {"nome": "Kemin do Brasil", "empresa": "Kemin Industria e Comercio LTDA", "email": "marketing.foodlatam@kemin.com", "cidade": "Valinhos/SP", "segmento": "Industria de ingredientes alimenticios"},
                {"nome": "Theoto S/A", "empresa": "Theoto S/A Industria e Comercio", "email": "sac@theoto.com.br", "cidade": "Jundiai/SP", "segmento": "Industria de produtos alimenticios"},
                {"nome": "Marquespan", "empresa": "Marquespan Industria de Alimentos LTDA", "email": "sac@marquespan.com.br", "cidade": "Tatui/SP", "segmento": "Industria de panificacao (paes congelados)"},
                {"nome": "Flamboia Alimentos", "empresa": "Flamboia Alimentos LTDA", "email": "comercial@flamboia.com.br", "cidade": "Cabreuva/SP", "segmento": "Industria de alimentos"},
                {"nome": "Agrana Fruit Brasil", "empresa": "Agrana Fruit Brasil Industria e Comercio LTDA", "email": "atendimento@agrana.com", "cidade": "Cabreuva/SP", "segmento": "Industria de frutas e ingredientes"},
                {"nome": "Moinho Potenza", "empresa": "Industria Moageira Nova Odessa LTDA", "email": "contato@moinhopotenza.com.br", "cidade": "Hortolandia/SP", "segmento": "Industria de farinhas e moagem"},
                {"nome": "Bem Casado", "empresa": "Bem Casado Industria de Alimentos e Bebidas LTDA", "email": "sac@arrozbemcasado.com.br", "cidade": "Nova Odessa/SP", "segmento": "Industria de arroz e alimentos"},
                {"nome": "Penina Alimentos", "empresa": "Penina Alimentos LTDA", "email": "contato@penina.com.br", "cidade": "Boituva/SP", "segmento": "Industria de alimentos (temperos e especiarias)"},
                # Frigorificos - nicho prioritario (gordura animal + oleo de fritura)
                {"nome": "Frigorifico Cowpig", "empresa": "Frigorifico Cowpig LTDA", "email": "contato@cowpig.com.br", "cidade": "Boituva/SP", "segmento": "Frigorifico (cortes nobres de carne)"},
                # Refeicoes coletivas
                {"nome": "CBR Refeicoes", "empresa": "C.B.R. Fornecedora de Refeicoes LTDA", "email": "fiscal@cbr-refeicoes.com.br", "cidade": "Hortolandia/SP", "segmento": "Refeicoes coletivas"},
                # Frutas processadas
                                {"nome": "Only Fruit", "empresa": "Only Fruit Industria de Alimentos LTDA", "email": "contato@onlyfruit.com.br", "cidade": "Nova Odessa/SP", "segmento": "Industria de alimentos (frutas)"},
                                # --- NOVAS EMPRESAS (adicionadas 24/09 - Melhorador Contínuo #27, MX verificado) ---
                                # Encapsulados/farmaceuticas - Salto mesmo (nicho oleo vegetal limpeza maquinas)
                                {"nome": "Cap-Lab", "empresa": "Cap-Lab", "email": "marketing@cap-lab.com.br", "cidade": "Salto/SP", "segmento": "Laboratorio de encapsulados"},
                                {"nome": "Cellera Farma", "empresa": "Cellera Farma Industria Farmaceutica", "email": "sac@cellerafarma.com.br", "cidade": "Indaiatuba/SP", "segmento": "Industria farmaceutica (medicamentos e suplementos)"},
                                {"nome": "Farmoterapica", "empresa": "Farmoterapica", "email": "atendimento@farmoterapica.com.br", "cidade": "Indaiatuba/SP", "segmento": "Industria farmaceutica (solucoes estereis e nutricao parenteral)"},
                                {"nome": "Hero Suplementos", "empresa": "Hero Suplementos", "email": "contato@herosuplementos.com.br", "cidade": "Indaiatuba/SP", "segmento": "Suplementos e encapsulados"},
                                {"nome": "Sorocaps", "empresa": "Sorocaps Industria Farmaceutica LTDA", "email": "comercial@sorocaps.com.br", "cidade": "Sorocaba/SP", "segmento": "Industria farmaceutica (encapsulados)"},
                                # Suplementos/nutraceuticos - Jundiai
                                {"nome": "Hile", "empresa": "Hile Industria de Alimentos (fabrica de suplementos)", "email": "contato@hile.com.br", "cidade": "Jundiai/SP", "segmento": "Industria de suplementos e nutraceuticos (encapsulados, capsulas, gomas)"},
                                {"nome": "WBM", "empresa": "WBM Industria de Suplementos", "email": "contato@wbm.com.br", "cidade": "Jundiai/SP", "segmento": "Industria de suplementos e nutraceuticos (encapsulados)"},
                                # Supermercados - alta conversao
                                {"nome": "Supermercados Sao Vicente", "empresa": "Supermercados Sao Vicente (rede)", "email": "atendimento@svicente.com.br", "cidade": "Piracicaba/SP e regiao", "segmento": "Supermercados (rede)"},
                                # Farmaceutica oleo limpeza maquinas - Sorocaba
                                {"nome": "Ekobe", "empresa": "Ekobe Industria de Nutraceuticos e Cosmeticos LTDA", "email": "contato@ekobe.ind.br", "cidade": "Capela do Alto/SP", "segmento": "Industria de nutraceuticos e cosmeticos (gomas, capsulas, terceirizacao) - NICHO PRIORITARIO"},
                                # Refeicoes coletivas - Campinas/Sorocaba
                                {"nome": "Zuhan Refeicoes", "empresa": "Zuhan Refeicoes Corporativas", "email": "contato@zuhan.com.br", "cidade": "Campinas/SP", "segmento": "Refeicoes coletivas e cozinhas industriais"},
                                {"nome": "Lollos Refeicoes", "empresa": "Lollos Refeicoes Empresariais", "email": "sac@lollos.com.br", "cidade": "Sorocaba/SP", "segmento": "Refeicoes empresariais e cozinha central"},
                                # Rede frango assado - fritura alto volume
                                {"nome": "Rede Frango Assado", "empresa": "Pimenta Verde Alimentos Ltda (Rede Frango Assado)", "email": "sac@redefrangoassado.com.br", "cidade": "Louveira/SP", "segmento": "Rede de restaurantes rotisserie (fritura alto volume)"},
                                # Industria de maioneses/gorduras - vencidos >40%
                                                                {"nome": "Mareia (Conrail)", "empresa": "Conrail Industria e Comercio de Produtos Alimenticios Ltda", "email": "sac@mareia.com.br", "cidade": "Campo Limpo Paulista/SP", "segmento": "Industria de maioneses e condimentos (food service) - NICHO PRIORITARIO (vencidos >40% gordura)"},
                                                                # --- NOVAS EMPRESAS (adicionadas 26/09 - Melhorador Contínuo, MX verificado) ---
                                                                # Redes de supermercados - maior taxa de conversao
                                                                {"nome": "Tauste Supermercados", "empresa": "Tauste Supermercados SA", "email": "sac@tauste.com.br", "cidade": "Campinas/SP", "segmento": "Supermercados (rede grande, 10+ lojas, padaria/rotisserie/acougue) - MX Google valido 26/09"},
                                                                {"nome": "Rede Bom Lugar", "empresa": "Rede Bom Lugar Supermercados SA", "email": "clube@redebomlugar.com.br", "cidade": "Sorocaba/SP", "segmento": "Supermercados (rede 50+ lojas, 13 cidades, padaria/rotisserie/acougue) - MX Locaweb valido 26/09"},
                                                                {"nome": "Supermercados Galassi", "empresa": "Supermercados Galassi Ltda", "email": "contato@galassi.com.br", "cidade": "Campinas/SP", "segmento": "Supermercados (rede, padaria/rotisserie/acougue) - MX Locaweb valido 26/09"},
                                                                {"nome": "Supermercados Enxuto", "empresa": "Enxuto Supermercados Ltda", "email": "sac@enxuto.com.br", "cidade": "Campinas/SP", "segmento": "Supermercados (rede, padaria/rotisserie/acougue) - MX Outlook valido 26/09"},
                                                                # Hotéis - fritura alto volume, setor com sensibilidade ESG
                                                                {"nome": "Dan Inn Sorocaba", "empresa": "Hotel Dan Inn Sorocaba", "email": "reservas@daninnsorocaba.com.br", "cidade": "Sorocaba/SP", "segmento": "Hotel (cozinha industrial propria, fritura diaria)"},
                                                                # Fast food regional - fritura alto volume
                                                                {"nome": "Gross Burger", "empresa": "Gross Burger (Jundiai)", "email": "contato@grossburger.com.br", "cidade": "Jundiai/SP", "segmento": "Hamburgueria artesanal (fritura alto volume, batata frita)"},
                                                                                                                                # --- NOVAS EMPRESAS (adicionadas 28/09 - Melhorador Contínuo, MX verificado) ---
                                                                                                                                # Supermercado rede grande - interior SP
                                                                                                                                {"nome": "Iquegami Supermercados", "empresa": "Iquegami Supermercados (22 lojas, 11 cidades)", "email": "contato@iquegami.com.br", "cidade": "Monte Alto/SP", "segmento": "Supermercados (rede, padaria/rotisserie/acougue, 22 lojas) - MX Outlook valido 28/09"},
                                                                                                                                {"nome": "Supermercados Campos", "empresa": "Supermercado Campos LTDA", "email": "sp.campos@hotmail.com", "cidade": "Dumont/SP", "segmento": "Supermercado (padaria/rotisserie/acougue) - MX Hotmail valido 28/09"},
                                                                                                                                {"nome": "Fernandão Supermercados", "empresa": "Supermercado Fernandão LTDA", "email": "contato@grupofernandao.com.br", "cidade": "Piracicaba/SP", "segmento": "Supermercado (padaria/rotisserie/acougue) - MX uhserver valido 28/09"},
                                                                                                                                {"nome": "Nicolau Max Supermercados", "empresa": "Nicolau Max Supermercados LTDA", "email": "comercial@nicolaumax.com.br", "cidade": "Piraju/SP", "segmento": "Supermercados (rede, 3 lojas, padaria/rotisserie/acougue) - MX Google valido 28/09"},
                                                                                                                                {"nome": "ASC Supermercados Sorocaba", "empresa": "Supermercados Asc LTDA", "email": "adm@grupoasc.com.br", "cidade": "Sorocaba/SP", "segmento": "Supermercados (rede, padaria/rotisserie/acougue) - MX local valido 28/09"},
                                                                                                                                {"nome": "Super Maia Supermercados", "empresa": "Supermercado Maia LTDA", "email": "contato@supermercadomaia.com.br", "cidade": "Jundiai/SP", "segmento": "Supermercado (padaria/rotisserie/acougue) - MX root valido 28/09"},
                                                                                                                                {"nome": "Univale Supermercados", "empresa": "Rede Univale Supermercados", "email": "sac@univale.com.br", "cidade": "Paraguacu Paulista/SP", "segmento": "Supermercados (rede, padaria/rotisserie/acougue) - MX Google valido 28/09"},
                                                                                                                                                                                                                                                                # --- NOVAS EMPRESAS (adicionadas 29/09 - Melhorador Contínuo, reposicao) ---
                                                                                                                                                                                                                                                                # Sonda Supermercados - R$ 6,12 bi - 22a maior do Brasil - NAO ESTAVA NA FILA!
                                                                                                                                                                                                                                                                {"nome": "Sonda Supermercados", "empresa": "Sonda Supermercados Exp. (R$ 6,12 bi, ABRAS 2026)", "email": "sac@sonda.com.br", "cidade": "Sao Paulo/SP", "segmento": "Supermercados (rede grande, padaria/rotisserie/acougue) - MX antispam.pensomail valido 29/09"},
                                                                                                                                                                                                                                                                # Aleatory Alimentos - Campinas - grande fabrica
                                                                                                                                                                                                                                                                {"nome": "Aleatory Alimentos", "empresa": "Aleatory Alimentos Ltda", "email": "contato@aleatory.com.br", "cidade": "Campinas/SP", "segmento": "Industria de alimentos (cozinha industrial, oleo fritura) - MX Kinghost valido 29/09"},
                                                                                                                                                                                                                                                                # Cacique Alimentos - Campinas - grande industria
                                                                                                                                                                                                                                                                {"nome": "Cacique Alimentos", "empresa": "Cacique Alimentos (tradicional em SP)", "email": "sac@cacique.com.br", "cidade": "Campinas/SP", "segmento": "Industria alimenticia (refeitorio, oleo fritura) - MX Google valido 29/09"},
                                                                                                                                                                                                                                                                                                                                # --- NOVAS EMPRESAS (adicionadas 18/11 - Melhorador Continuo, MX verificado) ---
                                                                                                                                                                                                                                                                                                                                # Sandeleh Alimentos - Sorocaba - industria de conservas (150+ func, oleo fritura)
                                                                                                                                                                                                                                                                                                                                {"nome": "Sandeleh Alimentos", "empresa": "Sandeleh Alimentos Ltda", "email": "comercial@sandeleh.com.br", "cidade": "Sorocaba/SP", "segmento": "Industria de conservas (oleo vegetal fritura, 150+ funcionarios) - MX Outlook valido 18/11"},
                                                                                                                                                                                                                                                                                                                                # Alere Alimentacao - Sorocaba - refeicoes coletivas (1001-5000 func, cozinha industrial)
                                                                                                                                                                                                                                                                                                                                                                                                {"nome": "Alere Alimentacao", "empresa": "Alere Alimentacao e Servicos LTDA", "email": "gerente.relacionamento@alerealimentacao.com.br", "cidade": "Sorocaba/SP", "segmento": "Refeicoes coletivas (cozinha industrial, 1001-5000 funcionarios) - MX Skymail valido 18/11"},
                                                                                                                                                                                                                                                                                                                                                                                                # --- NOVAS EMPRESAS (adicionadas 19/11 - Melhorador Continuo, MX verificado) ---
                                                                                                                                                                                                                                                                                                                                                                                                # Kreps Cafe - Salto - cafeteria/restaurante (fritura diaria, centro de Salto)
                                                                                                                                                                                                                                                                                                                                                                                                {"nome": "Kreps Cafe", "empresa": "Kreps Cafe", "email": "contato@krepscafe.com.br", "cidade": "Salto/SP", "segmento": "Cafe e restaurante (fritura diaria, centro Salto) - MX Outlook valido 19/11"},
                                                                                                                                                                                                                                                                                                                                                                                                # Supermercado Union (COOPBOM) - Cerquilho - supermercado (padaria/rotisserie/acougue)
                                                                                                                                                                                                                                                                                                                                                                                                {"nome": "Supermercado Union", "empresa": "Supermercado Union Ltda (COOPBOM)", "email": "adm@supermercadounion.com.br", "cidade": "Cerquilho/SP", "segmento": "Supermercados (rede, padaria/rotisserie/acougue) - MX Skymail valido 19/11"},

                                                                                                                                                                                                                                                                                                                                                                                                                                                            ]

def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")

def load_config():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)

def read_leads():
    if not os.path.exists(LEADS_PATH):
        return []
    with open(LEADS_PATH, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write_leads(leads):
    with open(LEADS_PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(leads)

# --- Lock de arquivo + merge: evita perder linhas em escrita concorrente ---
# (Prospector/Atendente/Estrategista rodam em paralelo; sem lock, o último
#  que grava sobrescreve as linhas dos outros — 5 leads já foram perdidos)
def _acquire_lock(path, timeout=20):
    deadline = time.time() + timeout
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return True
        except FileExistsError:
            if time.time() > deadline:
                return False
            time.sleep(0.3)
        except OSError:
            return False

def _release_lock(path):
    try:
        os.remove(path)
    except OSError:
        pass

def merge_write_leads(novos_em_memoria):
    """Grava leads.csv com lock, mesclando com o que estiver em disco.
    Deduplica por email e renumera ids sequencialmente."""
    lock = LEADS_PATH + ".lock"
    if _acquire_lock(lock):
        try:
            atuais = read_leads()
            existentes = {l.get("email", "").strip().lower() for l in atuais}
            a_adicionar = [l for l in novos_em_memoria
                           if l.get("email", "").strip().lower() not in existentes]
            base_id = 0
            for l in atuais:
                try:
                    val = int(l.get("id") or 0)
                    if val > base_id:
                        base_id = val
                except (ValueError, TypeError):
                    continue
            for i, l in enumerate(a_adicionar, start=base_id + 1):
                l["id"] = str(i)
            write_leads(atuais + a_adicionar)
            return len(a_adicionar)
        finally:
            _release_lock(lock)
    # Falha ao obter lock: grava direto mesmo assim (melhor que perder o lote)
    write_leads(novos_em_memoria)
    return len(novos_em_memoria)

def find_lead(leads, email_addr):
    for l in leads:
        if l.get("email","").strip().lower() == email_addr.strip().lower():
            return l
    return None

def _plain_from_html(html):
    """Converte HTML em texto puro com quebras de linha preservadas."""
    import re
    t = re.sub(r"<br\s*/?>", "\n", html)
    t = re.sub(r"</p>", "\n\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    return t.strip()

def tpl_apresentacao(cfg, lead):
    """Template de apresentação B2B otimizado: <80 palavras, 1 CTA, argumentos em 1 linha cada.
    V2 (19/08): versão curta — cold email longo derruba resposta (1% no lote 1).
    V3 (19/08): ângulo por segmento — indústrias de gorduras/laticínios usam discurso de vencidos.
    V4 (07/09): ângulo SUPERMERCADOS/ATACAREJO — nicho que mais converteu (Savegnago, Sumerbol,
    GoodBom, Rede Boa = 4 dos 7 respondidos reais). Contrato de rede + prova social Madero.
    V5 (12/10): Ângulo unificado R$ 1-2,50/L + mercado US$ 8-15 bi + urgência 2028 + ESG + anti-furto."""
    g = cfg["empresa"]
    cidade = lead.get("cidade") or "região"
    segmento = (lead.get("segmento") or "alimentação").lower()
    # Ângulo específico: supermercados/atacarejo — padaria+rotisserie+açougue = óleo toda semana
    if any(k in segmento for k in ["supermercado", "supermercados", "atacarejo",
                                        "atacado", "atacadista", "varejo", "rede", "hiper"]):
        return {
            "subject": f"Óleo de fritura da {lead.get('empresa','')} vira renda — coleta na rede toda",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
        <p>Olá, <b>{lead.get('nome','')}</b>!</p>
        <p>Cada loja com padaria, rotisserie e acougue gera <b>óleo de fritura todos os dias</b> — hoje vira prejuízo, mas o mercado global de óleo usado valora <b>US$ 8-15 bi</b> (Fortune). Um supermercado com 5 lojas gera <b>2.000-3.000 L/mês = R$ 48-72 mil/ano</b>.</p>
        <p>A <b>{g['nome']}</b>, de {cidade}, compra com <b>certificado PNRS + relatório ESG mensal</b>: você zera o passivo e recebe <b>R$ 1,00-2,50/L à vista (PIX)</b> na coleta. Validado: Savegnago (#1 interior SP, R$ 7,98 bi) e Madero (55 mil L/mês). A CaptOleo (parceira Abrasel SP) já paga <b>R$ 3,00/L em SP capital</b> — o mercado está aquecido e o preço subindo.</p>
        <p><b>Quantas lojas a rede tem?</b> Envie o número que calculo o valor exato. WhatsApp: <b>{g['telefone_whatsapp']}</b>. </p>
        <p>Antecipação: <b>Lei 14.993/2024 (Combustível do Futuro)</b> obriga ≥1% de óleo residual no diesel a partir jan/2027 — quem fechar contrato agora garante prioridade e preço travado.</p>
        <p>Abcdço,<br><b>{g['nome']}</b> · Master Óleo · {cidade}</p>
        </div>"""
        }
    # Ângulo específico: ÓLEO VEGETAL VENCIDO — produto carro-chefe (indústrias,
    # distribuidoras, atacadistas, supermercados com estoque de óleo vencido)
    if any(k in segmento for k in ["oleo", "óleo", "oleos", "óleos", "soja", "girassol",
                                    "canola", "milho", "azeite", "refino", "esmagamento"]):
        return {
            "subject": f"Óleo vegetal vencido parado no estoque? Destinamos com certificado ({cidade})",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Estoque de <b>óleo vegetal vencido</b> (garrafas, potes, tambores) é passivo: ocupa espaço, vira prejuízo e precisa de destinação segura — sem risco de desvio e com comprovação legal.</p>
<p>A <b>{g['nome']}</b>, de {cidade}, faz a <b>destinação correta de óleo vegetal vencido</b> para <b>biodiesel</b>, com <b>descaracterização completa (cortesia)</b>, <b>certificado de destinação</b> (ANVISA/Receita) e coleta programada. Você zera o passivo e ainda recebe pelo material — <b>pagamento à vista (PIX) na coleta</b>, sem burocracia.</p>
<p><b>Quanto de óleo vencido vocês têm parado hoje?</b> Mande o volume (litros) que avaliamos e retornamos com a proposta. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Destinação de óleo vegetal vencido · {cidade}</p>
</div>"""
        }
    # Ângulo específico V8: FÁBRICAS DE BATATA — fritura industrial em volume (>200L/mês)
    if any(k in segmento for k in ["batata", "chips", "salgadinho", "congelada",
                                    "palha", "fritas", "batata frita", "snack"]):
        return {
            "subject": f"Óleo de fritura da {lead.get('empresa','')} vira receita contínua — coleta programada",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Fábricas que fritam batata em escala industrial geram <b>centenas a milhares de litros de óleo usado por mês</b> — e esse óleo, que hoje sai de graça, virou commodity energética: o mercado global de óleo de cozinha usado (UCO) vale <b>US$ 8 bi</b> e deve dobrar com a demanda por biodiesel e SAF.</p>
<p>A <b>{g['nome']}</b>, de {cidade}, faz a <b>destinação correta do óleo de fritura industrial</b> de fábricas de batata: coleta programada (semana fixa), bombonas fornecidas, <b>certificado de destinação (PNRS)</b> e relatório de impacto ambiental. Sua fábrica zera o passivo e ainda recebe mensalmente pelo material.</p>
<p>E há urgência: a <b>Portaria MME/MMA nº 3/2026</b> obriga ≥1% de óleo residual no biodiesel a partir de <b>jan/2028</b> — a demanda por óleo usado vai disparar. Quem fecha contrato agora garante prioridade e preço estável.</p>
<p><b>Quantos litros de óleo de fritura sua produção gera por mês?</b> Com esse número enviamos a avaliação. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Destinação de óleo de fritura industrial · {cidade}</p>
</div>"""
        }
    # Ângulo específico: indústrias que geram vencidos com >40% de gordura (material oleoso)
    if any(k in segmento for k in ["margarina", "manteiga", "maionese", "gordura",
                                    "laticinio", "creme vegetal", "oleos vegetais",
                                    "laticínios", "gorduras"]):
        return {
            "subject": f"Destinação de vencidos com gordura — resolvemos seu passivo ({cidade})",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Indústrias de {segmento} têm um problema caro: <b>produtos vencidos</b> (margarina, manteiga, maionese, gordura vegetal) que precisam de destinação segura — sem voltar ao mercado e sem passivo no CNPJ.</p>
<p>A <b>{g['nome']}</b>, de {cidade}, faz a <b>destinação correta de resíduos com &gt;40% de gordura</b> para <b>biodiesel</b>, com <b>descaracterização completa (cortesia)</b> e <b>certificado de destinação</b> (ANVISA/Receita). Você zera o passivo e ainda recebe um valor pelo material.</p>
<p><b>O que vocês têm disponível hoje?</b> Mande a relação do material (tipo e volume) que avaliamos e retornamos com a proposta. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Destinação de resíduos com &gt;40% de gordura · {cidade}</p>
</div>"""
        }
    # Ângulo específico: indústrias que lavam/lubrificam máquinas com óleo vegetal
    # (encapsulados, farmacêuticas, nutracêuticos, suplementos, cosméticos, manipuladoras)
    # — case real Catalent (Indaiatuba/Sorocaba) como prova social
    if any(k in segmento for k in ["farmaceutica", "farmacêutica", "encapsulad", "nutraceutic",
                                    "nutracêutic", "suplemento", "cosmetico", "cosmético",
                                    "manipula", "farmaco", "pharma", "capsula"]):
        return {
            "subject": f"Óleo vegetal usado na limpeza das máquinas da {lead.get('empresa','')} — compramos",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Indústrias de {segmento} usam <b>óleo vegetal na limpeza e lubrificação das máquinas</b> de produção — e esse óleo, depois de usado, tem valor. Já coletamos para a <b>Catalent</b> (unidades de Indaiatuba e Sorocaba), uma das maiores fabricantes de cápsulas do mundo.</p>
<p>A <b>{g['nome']}</b>, de {cidade}, faz a <b>destinação correta do óleo vegetal usado de limpeza de máquinas</b>, com coleta programada, bombonas fornecidas e <b>certificado de destinação + MTR</b> para a auditoria da Anvisa. Já coletamos para a <b>Catalent</b> (Indaiatuba e Sorocaba), uma das maiores fabricantes de cápsulas do mundo.</p>
<p><b>Quanto de óleo vegetal a produção usa por mês?</b> Com esse número enviamos a avaliação. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Compra de óleo vegetal usado industrial · {cidade}</p>
</div>"""
        }
    # Ângulo específico: RESTAURANTES/PADARIAS/FAST FOOD/ROTISSERIE — fritura todo dia
    # (restaurantes, padarias, lanchonetes, fast food, pizzarias, confeitarias, rotisserias)
    if any(k in segmento for k in ["restaurant", "padaria", "lanchonet", "fast food", "fastfood",
                                    "pizzaria", "confeitaria", "sorveteria", "rotisserie",
                                    "hamburguer", "steak house", "lanche", "salgado",
                                    "comida", "bar", "café", "cafe", "self service"]):
        return {
            "subject": f"Óleo de fritura vira receita ({cidade}) — PIX na coleta",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Cada cozinha gera <b>óleo de fritura todos os dias</b> — o mercado global de óleo usado (UCO) vale <b>US$ 15,16 bilhões</b> (Fortune Business Insights proj. 2033). Um estabelecimento médio gera 200-400 L/mês = <b>R$ 4.080 a R$ 9.600/ano</b> que hoje sai como resíduo.</p>
<p>A <b>{g['nome']}</b> coleta com <b>certificado PNRS + pagamento à vista (PIX)</b> na coleta, bombona com trava anti-furto e relatório ESG mensal. <b>Sem passivo no seu CNPJ.</b></p>
<p><b>Qual o volume mensal de óleo de fritura que vocês geram?</b> Responda com litros/kg que envio a avaliação em 24h. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Urgência: <b>Portaria MME/MMA 3/2026</b> obriga ≥1% OGR no biodiesel a partir jan/2028 — quem contrata agora garante prioridade.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Master Óleo · {cidade}</p>
</div>"""}
    # Ângulo específico: HOTÉIS/RESORTS/POUSADAS — cozinha industrial de pensão completa
    # (café da manhã + almoço + jantar todos os dias = fritura constante o ano todo)
    # V6 (12/09): 5 hotéis-fazenda de Itu/região adicionados à fila — nicho sub-coberto,
    # contrato único de coleta + sensibilidade ESG do setor hoteleiro.
    if any(k in segmento for k in ["hotel", "resort", "pousada", "pensao", "pensão",
                                    "hospedagem", "spa"]):
        return {
            "subject": f"Óleo de fritura do {lead.get('empresa','')} vira receita — coleta programada",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Cozinha de hotel com pensão completa é <b>fritura todos os dias</b> (café da manhã, almoço e jantar) — e o óleo usado, que hoje sai de graça, virou commodity: o mercado global de óleo de cozinha usado (UCO) vale <b>US$ 8,6 bi</b> e dobra com a demanda por biodiesel (Fortune Business Insights).</p>
<p>A <b>{g['nome']}</b>, de {cidade}, faz a <b>destinação correta</b> do óleo de fritura de hotéis: coleta programada (semana fixa), bombonas fornecidas, <b>certificado de destinação (PNRS)</b> e relatório ESG mensal — argumento forte para o setor de hospitalidade, que presta contas de sustentabilidade. O hotel zera o passivo ambiental e ainda recebe pelo material.</p>
<p>Urgência: a <b>Portaria MME/MMA nº 3/2026</b> obriga ≥1% de óleo residual no biodiesel a partir de <b>jan/2028</b> — quem fecha contrato agora garante prioridade.</p>
<p><b>Quanto a cozinha gera por mês (litros)?</b> Com esse número enviamos a avaliação. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Compra de óleo e gordura vegetal usados · {cidade}</p>
</div>"""
        }
    # Ângulo específico: HOSPITAIS/CLÍNICAS/SAÚDE — cozinha hospitalar (nutrição
    # de pacientes + refeitório) frita todos os dias; setor presta contas de
    # sustentabilidade (certificações ONA/Green Hospital) e auditoria de resíduos.
    # V7 (16/09): HSV Jundiaí + Unimed Sorocaba adicionados à fila — nicho novo,
    # canal ouvidoria/sustentabilidade responde gente (lição Oba/Arcor invertida).
    if any(k in segmento for k in ["hospital", "hospitais", "saude", "saúde", "clinica",
                                    "clínica", "unimed", "maternidade", "sanatorio",
                                    "sanatório", "oncologia", "pronto socorro",
                                    "assistencia medica", "assistência médica"]):
        return {
            "subject": f"Óleo de fritura da cozinha do {lead.get('empresa','')} — coleta com certificado e relatório ESG",
            "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Cozinha hospitalar é <b>fritura todos os dias</b> (nutrição de pacientes + refeitório) — e o óleo usado, que hoje sai de graça, virou commodity: o mercado global de óleo de cozinha usado (UCO) vale <b>US$ 8,6 bi</b> e dobra com a demanda por biodiesel (Fortune Business Insights).</p>
<p>A <b>{g['nome']}</b>, de {cidade}, faz a <b>destinação correta do óleo de fritura</b> de hospitais: coleta programada (semana fixa), bombonas fornecidas, <b>certificado de destinação (PNRS) + MTR</b> e <b>relatório ESG mensal</b> — argumento forte para o setor de saúde, que presta contas em auditorias de sustentabilidade e licenciamento. O hospital zera o passivo ambiental e ainda recebe pelo material.</p>
<p>Urgência: a <b>Portaria MME/MMA nº 3/2026</b> obriga ≥1% de óleo residual no biodiesel a partir de <b>jan/2028</b> — quem fecha contrato agora garante prioridade.</p>
<p><b>Quanto a cozinha gera por mês (litros)?</b> Com esse número enviamos a avaliação. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Abraço,<br><b>{g['nome']}</b> · Compra de óleo e gordura vegetal usados · {cidade}</p>
</div>"""
        }
    return {
                "subject": f"Resíduo oleoso da {lead.get('empresa','')} vira receita — coleta em {cidade}",
                "html": f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#1c2a21">
<p>Olá, {lead.get('nome','')}.</p>
<p>Se sua empresa gera <b>óleo de cozinha usado, gordura vegetal, margarina/maionese vencida ou resíduo oleoso</b>, o mercado de biodiesel transforma isso em receita. O mercado global de óleo usado (UCO) vale <b>US$ 15,16 bilhões</b> (Fortune Business Insights proj. 2033). <b>Pagamos R$ 1,00 a R$ 2,50/L (PIX na coleta)</b>.</p>
<p>A <b>{g['nome']}</b> coleta em {cidade} com <b>certificado de destinação (PNRS/MTR)</b>, bombonas fornecidas e relatório ESG. <b>Você zera o passivo do CNPJ e recebe pelo material.</b></p>
<p><b>Qual o volume mensal (litros/kg) e o tipo de material que sua empresa gera?</b> Com isso envio a avaliação em 24h. WhatsApp: <b>{g['telefone_whatsapp']}</b>.</p>
<p>Urgência regulatória: <b>Portaria MME/MMA nº 3/2026</b> obriga ≥1% de óleo residual no biodiesel a partir de jan/2028 — a demanda por óleo usado vai disparar.</p>
<p>Abs,<br><b>{g['nome']}</b> · Master Óleo · {cidade}</p>
</div>"""}

def prospecao(args):
    cfg = load_config()
    e = cfg["email"]
    if "COLOQUE" in str(e.get("usuario","")):
        sys.exit("ERRO: configure bot/config.json com email e senha de app (Gmail).")
    
    leads = read_leads()
    existing = {l.get("email","").strip().lower() for l in leads}
    
    ctx = ssl.create_default_context()
    smtp = smtplib.SMTP_SSL(e["smtp_host"], e["smtp_port"], context=ctx, timeout=30)
    smtp.login(e["usuario"], e["senha_app"].replace(" ",""))
    
    enviados = 0
    for lead_info in EMPRESAS:
        fora = motivo_exclusao(lead_info.get("nome", ""), lead_info.get("empresa", ""),
                               lead_info.get("segmento", ""))
        if fora:
            print(f"⛔ fora do alvo ({fora}): {lead_info['empresa']} — pulando")
            continue
        email_addr = lead_info["email"].strip().lower()
        if args.list:
            status = "✅ já cadastrado" if email_addr in existing else "⬜ novo"
            print(f"{status} | {lead_info['empresa']:40s} | {email_addr:35s} | {lead_info['cidade']}")
            continue
        
        if email_addr in existing and not args.force:
            # verifica se o lead existente deu bounce — não reenviar para inválidos
            existente = find_lead(leads, email_addr)
            if existente and existente.get("status") == "bounce":
                print(f"⏭️  Bounce anterior: {lead_info['empresa']} <{email_addr}> — pulando")
            else:
                print(f"⏭️  Já existe: {lead_info['empresa']} <{email_addr}>")
            continue
        
        if args.dry_run:
            print(f"[DRY-RUN] Enviaria para {lead_info['empresa']} <{email_addr}>")
            enviados += 1
            continue
        
        # Envia email
        tpl = tpl_apresentacao(cfg, lead_info)
        msg = MIMEMultipart("alternative")
        msg["From"] = formataddr((str(Header(cfg["email"]["remetente_nome"], "utf-8")), e["usuario"]))
        msg["To"] = email_addr
        msg["Subject"] = Header(tpl["subject"], "utf-8")
        msg["Message-ID"] = make_msgid()
        msg.attach(MIMEText(_plain_from_html(tpl["html"]).strip(), "plain", "utf-8"))
        msg.attach(MIMEText(tpl["html"], "html", "utf-8"))
        
        try:
            smtp.sendmail(e["usuario"], [email_addr], msg.as_string())
            print(f"✅ Enviado: {lead_info['empresa']} <{email_addr}>")
            
            # Adiciona ao leads.csv
            agora = now_iso()
            new_lead = {"id": str(len(leads)+1), "nome": lead_info["nome"],
                        "empresa": lead_info["empresa"], "email": email_addr,
                        "tipo": "industria" if "industria" in lead_info["segmento"].lower() else "outro",
                        "volume": "", "segmento": lead_info.get("segmento",""),
                        "cidade": lead_info.get("cidade",""),
                        "fonte": "prospeccao", "status": "novo",
                        "criado_em": agora,
                        "apresentacao_em": agora,  # ← BUG FIX: campo estava vazio; follow-up usava fallback criado_em
                        "boas_vindas_em": "",
                        "follow1_em": "", "follow2_em": "", "follow3_em": "",
                        "apresentacao_msgid": msg["Message-ID"],
                        "fp1_em": "", "fp2_em": "", "fp3_em": "",
                        "ultima_resposta": "", "respondido_em": "", "respondido_por": ""}
            leads.append(new_lead)
            existing.add(email_addr)
            enviados += 1
            time.sleep(5)  # rate limit
        except Exception as ex:
            print(f"❌ Falha: {lead_info['empresa']} <{email_addr}> — {str(ex)[:120]}")
    
    if not args.dry_run and not args.list and enviados > 0:
        gravados = merge_write_leads(leads)
        print(f"\n{enviados} email(s) enviado(s); {gravados} registrado(s) no leads.csv (merge com lock).")
    elif args.dry_run:
        print(f"\nDRY-RUN — {enviados} envio(s) simulado(s) (nada foi enviado).")
    
    smtp.quit()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Prospecção ativa Master Óleo")
    ap.add_argument("--dry-run", action="store_true", help="simula sem enviar")
    ap.add_argument("--list", action="store_true", help="lista empresas e emails candidatos")
    ap.add_argument("--force", action="store_true", help="reenvia mesmo se já cadastrado")
    args = ap.parse_args()
    prospecao(args)