"""
Etapa 2 - Internos (dados SINTÉTICOS com proporções REAIS do SISDEPEN)

Para cada unidade:
  - quantos internos ela tem      -> 4.1 População prisional | Total
  - sexo de cada um               -> 5.1 (soma de todas as faixas, por sexo)
  - idade (data de nascimento)    -> 5.1 faixa etária, por sexo
  - raça/cor                      -> 5.2, por sexo
  - escolaridade                  -> 5.6, por sexo
Se uma unidade não informou alguma tabela, usa a proporção do Brasil inteiro.
O nome é sorteado de listas de nomes e sobrenomes comuns (às vezes com nome composto).

O SORTEIO É FIXO (semente = 2026): rodar o script de novo gera exatamente os
mesmos internos. Assim todo o grupo trabalha com os mesmos dados.

Uso:
    python 03_internos.py <planilha_sisdepen.xlsx> <pasta_saida>
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

planilha = sys.argv[1]
saida = Path(sys.argv[2])
saida.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2026)          # a "semente" do sorteio
DATA_REF = date(2025, 12, 31)               # fim do ciclo 2025/2 do SISDEPEN
NULO = "\\N"

df = pd.read_excel(planilha)
P51 = "5.1 Quantidade de pessoas privadas de liberdade por faixa etária"
P52 = "5.2 Quantidade de pessoas privadas de liberdade por cor de pele/raça/etnia"
P56 = "5.6 Quantidade de pessoas privadas de liberdade por grau de instrução"

# categoria na planilha -> (valor no banco, idade mínima, idade máxima)
FAIXAS = {
    "18 a 24 anos": (18, 24), "25 a 29 anos": (25, 29), "30 a 34 anos": (30, 34),
    "35 a 45 anos": (35, 45), "46 a 60 anos": (46, 60), "61 a 70 anos": (61, 70),
    "Mais de 70 anos": (71, 85),
}  # "Não informado" fica de fora: a data de nascimento é obrigatória no banco
RACAS = {
    "Branca": "BRANCA", "Preta": "PRETA", "Parda": "PARDA", "Amarela": "AMARELA",
    "Indígena": "INDIGENA", "Não informado": "NAO_INFORMADO",
}
ESCOLARIDADES = {
    "Analfabeto": "ANALFABETO",
    "Alfabetizado (sem cursos regulares)": "ALFABETIZADO",
    "Ensino Fundamental Incompleto": "FUND_INCOMPLETO",
    "Ensino Fundamental Completo": "FUND_COMPLETO",
    "Ensino Médio Incompleto": "MEDIO_INCOMPLETO",
    "Ensino Médio Completo": "MEDIO_COMPLETO",
    "Ensino Superior Incompleto": "SUPERIOR_INCOMPLETO",
    "Ensino Superior Completo": "SUPERIOR_COMPLETO",
    "Ensino acima de Superior Completo": "POS_GRADUACAO",
    "Não Informado": "NAO_INFORMADO",
}
SEXOS = {"M": "Masculino", "F": "Feminino"}


def colunas(prefixo, categorias, sexo):
    return [f"{prefixo} | {c} | {SEXOS[sexo]}" for c in categorias]


def contagens(linha, prefixo, categorias, sexo):
    """Quantidades daquela unidade para cada categoria (vazio = 0)."""
    return linha[colunas(prefixo, categorias, sexo)].fillna(0).to_numpy(dtype=float)


# Proporções do Brasil inteiro, usadas quando a unidade não informou
def nacional(prefixo, categorias, sexo):
    return df[colunas(prefixo, categorias, sexo)].fillna(0).sum().to_numpy(dtype=float)


NAC = {
    (p, s): nacional(p, cats, s)
    for p, cats in [(P51, FAIXAS), (P52, RACAS), (P56, ESCOLARIDADES)]
    for s in SEXOS
}


def sortear(n, categorias, pesos, chave_nacional):
    if pesos.sum() == 0:
        pesos = NAC[chave_nacional]
    return rng.choice(list(categorias), size=n, p=pesos / pesos.sum())


# ---- nomes ----
NOMES_M = ("José João Antônio Francisco Carlos Paulo Pedro Lucas Luiz Marcos Luis Gabriel Rafael "
          "Daniel Marcelo Bruno Eduardo Felipe Raimundo Rodrigo Manoel Mateus André Fernando Fábio "
          "Leonardo Gustavo Guilherme Leandro Tiago Anderson Ricardo Márcio Jorge Sebastião "
          "Alexandre Roberto Edson Diego Vitor Sérgio Cláudio Matheus Thiago Geraldo Adriano "
          "Luciano Júlio Renato Alex Vinícius Rogério Samuel Ronaldo Mário Flávio Douglas Igor Davi "
          "Wellington Jefferson Wesley Kaique Ryan Caio Arthur Heitor Bernardo Miguel Enzo Henrique "
          "Murilo Benjamin Lorenzo Theo Nicolas Joaquim Otávio Cauã Emanuel Erick Benício Isaac "
          "Lucca Vicente Valentim Yuri Breno Kauã Ian Raul Levi Ruan Juan Vinicius Jonas Josué "
          "Renan Washington Robson Reginaldo Reinaldo Valdir Valter Wagner William Wanderson Wendel "
          "Whelington Cleiton Cleber Clayton Denis Diogo Elias Elton Emerson Everton Ezequiel "
          "Fabrício Fabiano Gilberto Gilmar Gilson Hélio Hugo Humberto Ivan Jailson Jair Jonathan "
          "Jean Joel Juliano Júnior Lauro Lázaro Luan Maicon Marlon Maurício Max Michel Milton "
          "Moisés Nelson Nilton Orlando Osvaldo Patrick Rubens Saulo Silvio Tales Tomás Ulisses "
          "Vagner Valdemir Wallace Wilson Ademir Adilson Agnaldo Alan Alberto Alcides Alisson "
          "Altair Amauri Antenor Arnaldo Artur Ataíde Benedito Caetano Cícero Cristiano Dalton "
          "Danilo Edilson Edmilson Eliseu Emílio Erivaldo Euclides Evandro Expedito Fagner "
          "Genivaldo Gean Gerson Gildásio Irineu Ismael Ivanildo Jadson Jeferson Joelson Josias "
          "Juarez Kleber Laércio Leônidas Lindomar Manuel Marciano Messias Natanael Nivaldo Oziel "
          "Pablo Railson Ramon Rivaldo Sidnei Tarcísio Ubiratan Valdeci Wanderley Zacarias ").split()
NOMES_F = ("Maria Ana Francisca Antônia Adriana Juliana Márcia Fernanda Patrícia Aline Sandra Camila "
          "Amanda Bruna Jéssica Letícia Júlia Luciana Vanessa Mariana Gabriela Vera Vitória Larissa "
          "Cláudia Beatriz Luana Rita Sônia Renata Eliane Josefa Simone Natália Cristiane Carla "
          "Débora Rosângela Jaqueline Rosa Daniela Aparecida Raquel Tatiane Kátia Lúcia Michele "
          "Elaine Priscila Rafaela Carolina Raimunda Alice Helena Laura Manuela Valentina Sophia "
          "Isabella Heloísa Lorena Lívia Cecília Eloá Giovanna Yasmin Clara Isadora Mirela Sabrina "
          "Thaís Tainá Taís Viviane Kelly Karina Kamila Joana Jordana Ingrid Iara Irene Ivone Ivete "
          "Jussara Lidiane Lucimar Marlene Marta Mônica Nádia Neide Nilza Noemi Olga Paula Pâmela "
          "Regina Rose Roseli Sheila Silvana Solange Suely Tânia Telma Valéria Vânia Zilda Adélia "
          "Alessandra Andressa Angélica Bárbara Bianca Cátia Célia Cintia Cleide Creusa Dalva "
          "Denise Diana Edileusa Edna Elisângela Elza Érica Estela Eva Fabiana Flávia Gilvânia "
          "Glória Graça Hilda Inês Jaciara Janaína Jucilene Leila Lindalva Luzia Madalena Marilene "
          "Maristela Nair Rosilene Selma Socorro Tereza Valdirene Zuleide ").split()
SOBRENOMES = ("Silva Santos Oliveira Souza Rodrigues Ferreira Alves Pereira Lima Gomes Costa Ribeiro "
              "Martins Carvalho Almeida Lopes Soares Fernandes Vieira Barbosa Rocha Dias Nascimento "
              "Andrade Moreira Nunes Marques Machado Mendes Freitas Cardoso Ramos Gonçalves Santana "
              "Teixeira Araújo Pinto Correia Batista Moura Cavalcanti Monteiro Campos Bezerra Barros "
              "Reis Duarte Medeiros Nogueira Castro Fonseca Pires Rezende Sales Farias Brito Melo "
              "Coelho Cunha Borges Aguiar Amaral Antunes Assis Azevedo Bastos Bento Bittencourt Braga "
              "Brandão Bueno Caldeira Câmara Camargo Campelo Carneiro Cavalcante Chaves Cordeiro Cruz "
              "Dantas Domingues Esteves Falcão Feitosa Figueiredo Franco Frota Galvão Garcia Gentil "
              "Godoy Guedes Guerra Guimarães Henriques Jesus Lacerda Leal Leite Lemos Lins Macedo "
              "Magalhães Maia Matos Meireles Mesquita Miranda Moraes Morais Mota Neves Novaes Paiva "
              "Peixoto Pacheco Paixão Queiroz Rangel Rebouças Rios Sampaio Sá Serra Siqueira Tavares "
              "Toledo Torres Valente Vasconcelos Veloso Viana Vidal Xavier Prado Pimentel Portela "
              "Quintana Ramalho Resende Ribas Sobral Souto Tenório Uchôa Vale Bandeira Barreto Belo "
              "Bonfim Calado Caminha Cerqueira Conceição Couto Damasceno Diniz Fagundes Feitoza Fontes "
              "Fragoso Freire Gouveia Holanda Jardim Leão Linhares Lobo Loureiro Luz Malta Matias "
              "Medina Montenegro Muniz Nóbrega Novais Pessoa Pontes Porto Prates Rabelo Rosa Sarmento "
              "Seixas Severo Telles Trindade Varela Vaz Ventura Vilela ").split()


def nomes(n, sexo):
    """Primeiro nome + (às vezes) um segundo nome + dois sobrenomes.
    Ex.: "Carlos Eduardo Souza Lima". Isso aumenta muito as combinações
    e faz os nomes se repetirem bem pouco."""
    lista = NOMES_M if sexo == "M" else NOMES_F
    primeiro = rng.choice(lista, size=n)
    segundo = rng.choice(lista, size=n)
    tem_segundo = rng.random(n) < 0.35          # 35% têm nome composto
    s1 = rng.choice(SOBRENOMES, size=n)
    s2 = rng.choice(SOBRENOMES, size=n)
    return [f"{a} {b} {c} {d}" if t and a != b else f"{a} {c} {d}"
            for a, b, t, c, d in zip(primeiro, segundo, tem_segundo, s1, s2)]


def nascimentos(faixas_sorteadas):
    """Para cada faixa sorteada, sorteia uma idade e um dia de nascimento."""
    datas = []
    for faixa in faixas_sorteadas:
        ini, fim = FAIXAS[faixa]
        idade = rng.integers(ini, fim + 1)
        dias = int(rng.integers(0, 365))
        nasc = date(DATA_REF.year - idade, DATA_REF.month, DATA_REF.day) - timedelta(days=dias)
        datas.append(nasc.isoformat())
    return datas


# ---- geração ----
arquivo = saida / "interno.csv"
id_interno = 0
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_interno", "nome", "data_nascimento", "sexo", "escolaridade",
                "raca_cor", "id_unidade"])

    for i, linha in df.iterrows():
        id_unidade = i + 1                       # mesmo id do 01_unidades.py
        total = int(linha["4.1 População prisional | Total"])
        if total <= 0:
            continue

        # quantos homens e quantas mulheres (proporção da 5.1 da unidade)
        por_sexo = np.array([contagens(linha, P51, FAIXAS, s).sum() for s in SEXOS])
        if por_sexo.sum() == 0:                  # unidade sem a 5.1: usa a capacidade
            por_sexo = linha[["1.3 Capacidade do estabelecimento | Masculino | Total",
                              "1.3 Capacidade do estabelecimento | Feminino | Total"]
                             ].fillna(0).to_numpy(dtype=float)
        sexos = rng.choice(list(SEXOS), size=total, p=por_sexo / por_sexo.sum())

        for s in SEXOS:
            n = int((sexos == s).sum())
            if n == 0:
                continue
            faixas = sortear(n, FAIXAS, contagens(linha, P51, FAIXAS, s), (P51, s))
            racas = sortear(n, RACAS, contagens(linha, P52, RACAS, s), (P52, s))
            escol = sortear(n, ESCOLARIDADES, contagens(linha, P56, ESCOLARIDADES, s), (P56, s))

            for nome, nasc, rc, es in zip(nomes(n, s), nascimentos(faixas), racas, escol):
                id_interno += 1
                w.writerow([id_interno, nome, nasc, s, ESCOLARIDADES[es], RACAS[rc], id_unidade])

print(f"{id_interno} internos gravados em {arquivo}")