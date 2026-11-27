"""
Etapa 1 - Unidades prisionais (dados REAIS do SISDEPEN)

Lê a planilha do SISDEPEN e gera o CSV da tabela unidade_prisional,
pronto para o LOAD DATA do MySQL.

Uso:
    python 01_unidades.py <planilha_sisdepen.xlsx> <pasta_saida>
"""
import csv
import sys
from pathlib import Path

import pandas as pd

planilha = sys.argv[1]
saida = Path(sys.argv[2])
saida.mkdir(parents=True, exist_ok=True)

df = pd.read_excel(planilha)

# 1.2 Tipo de estabelecimento (texto longo) -> valores do ENUM tipo_regime
TIPO_REGIME = {
    "Estabelecimento destinado ao recolhimento de presos provisórios": "PROVISORIO",
    "Estabelecimento destinado ao cumprimento de pena em regime fechado": "FECHADO",
    "Estabelecimento destinado ao cumprimento de pena em regime semiaberto": "SEMIABERTO",
    "Estabelecimento destinado ao cumprimento de pena em regime aberto ou de limitação de fim de semana": "ABERTO",
    "Estabelecimento destinado a diversos tipos de regime": "DIVERSOS",
    "Estabelecimento destinado ao cumprimento de medida de segurança de internação ou tratamento ambulatorial": "MEDIDA_SEGURANCA",
}

COL_TIPO = "1.2 Tipo de estabelecimento - originalmente destinado"
COL_CAP_M = "1.3 Capacidade do estabelecimento | Masculino | Total"
COL_CAP_F = "1.3 Capacidade do estabelecimento | Feminino | Total"

NULO = "\\N"  # é assim que o LOAD DATA do MySQL entende "vazio" (NULL)


def texto(valor):
    """Limpa espaços; célula vazia vira NULL."""
    if pd.isna(valor) or str(valor).strip() == "":
        return NULO
    return str(valor).strip()


def cep(valor):
    """O Excel guardou o CEP como número e comeu o zero da frente
    (ex.: 02300254 virou 2300254). Volta para 8 dígitos."""
    if pd.isna(valor):
        return NULO
    return str(int(valor)).zfill(8)


linhas = []
for i, r in df.iterrows():
    municipio = texto(r["Município"])
    if municipio == NULO:            # 2 unidades de GO vieram sem município
        municipio = "Não informado"  # a coluna é NOT NULL no banco

    capacidade = int((0 if pd.isna(r[COL_CAP_M]) else r[COL_CAP_M]) +
                     (0 if pd.isna(r[COL_CAP_F]) else r[COL_CAP_F]))

    linhas.append([
        i + 1,                                       # id_unidade (a base não tem id)
        texto(r["Nome do Estabelecimento"]),         # nome
        texto(r["Endereço"]),                        # logradouro
        texto(r["Bairro"]),                          # bairro
        cep(r["CEP"]),                               # cep
        municipio,                                   # municipio
        texto(r["UF"]),                              # uf
        TIPO_REGIME.get(str(r[COL_TIPO]).strip(), "OUTRO"),  # tipo_regime
        capacidade,                                  # capacidade
        str(r["Âmbito"]).strip().upper(),            # esfera_administrativa
    ])

arquivo = saida / "unidade_prisional.csv"
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_unidade", "nome", "logradouro", "bairro", "cep", "municipio",
                "uf", "tipo_regime", "capacidade", "esfera_administrativa"])
    w.writerows(linhas)

print(f"{len(linhas)} unidades gravadas em {arquivo}")
