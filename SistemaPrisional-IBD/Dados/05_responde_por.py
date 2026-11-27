"""
Etapa 2 - Responde_por (relacionamento M:N INTERNO x INFRACAO_PENAL), SINTÉTICO

Regras:
  - Quantas infrações cada interno responde (SUPOSIÇÃO, média ~1,4, próxima da
    média das unidades que preencheram a 5.14 do SISDEPEN):
        1 infração: 70% | 2: 20% | 3: 7% | 4: 3%
  - QUAIS infrações: sorteadas com os pesos da 5.14 (incidências por tipo penal)
    da unidade do interno, separadas por sexo. Unidade sem 5.14 -> pesos do Brasil.
    O mesmo interno não repete infração.
  - numero_processo: formato do CNJ  NNNNNNN-DD.AAAA.J.TR.OOOO
        NNNNNNN = número sorteado      DD   = dígito verificador (cálculo real do CNJ)
        AAAA    = ano do processo      J    = 8 (Justiça Estadual)
        TR      = tribunal da UF       OOOO = comarca de origem (sorteada)
    Quando o interno tem mais de uma infração, 30% das vezes ela entra no
    MESMO processo da anterior (é comum um processo ter vários crimes).
  - primeira_condenacao (SUPOSIÇÃO): 60% dos internos são "primários": o processo
    mais antigo deles é marcado como 1; todo o resto é 0.

Uso:
    python 05_responde_por.py <planilha.xlsx> <interno.csv> <unidade_prisional.csv> <pasta_saida>
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

planilha, arq_internos, arq_unidades = sys.argv[1], sys.argv[2], sys.argv[3]
saida = Path(sys.argv[4])
saida.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2028)

QTD = [1, 2, 3, 4]
CHANCE_QTD = [0.70, 0.20, 0.07, 0.03]
CHANCE_MESMO_PROCESSO = 0.30
CHANCE_PRIMARIO = 0.60
ANO_REF = 2025

# Código de cada Tribunal de Justiça estadual no número do CNJ
TR = {"AC": "01", "AL": "02", "AP": "03", "AM": "04", "BA": "05", "CE": "06", "DF": "07",
      "ES": "08", "GO": "09", "MA": "10", "MT": "11", "MS": "12", "MG": "13", "PA": "14",
      "PB": "15", "PR": "16", "PE": "17", "PI": "18", "RJ": "19", "RN": "20", "RS": "21",
      "RO": "22", "RR": "23", "SC": "24", "SE": "25", "SP": "26", "TO": "27"}

# ---- pesos da 5.14 (colunas na mesma ordem dos ids 1..52 do 02_infracoes.py) ----
df = pd.read_excel(planilha)
COLS = {s: [c for c in df.columns if c.startswith("5.14") and c.endswith(f"| {nome}")]
        for s, nome in [("M", "Masculino"), ("F", "Feminino")]}
PESOS = {s: df[COLS[s]].fillna(0).to_numpy(dtype=float) for s in COLS}   # [unidade, infração]
NACIONAL = {s: PESOS[s].sum(axis=0) for s in PESOS}
IDS_INFRACAO = np.arange(1, 53)

uf_da_unidade = pd.read_csv(arq_unidades, usecols=["id_unidade", "uf"]).set_index("id_unidade")["uf"]
internos = pd.read_csv(arq_internos, usecols=["id_interno", "data_nascimento", "sexo", "id_unidade"])


def numero_cnj(ano, uf):
    n = int(rng.integers(0, 10_000_000))
    origem = int(rng.integers(1, 10_000))
    j, tr = "8", TR[uf]
    # dígito verificador do CNJ (Resolução 65/2008): módulo 97
    resto = int(f"{n:07d}{ano}{j}{tr}{origem:04d}00") % 97
    dd = 98 - resto
    return f"{n:07d}-{dd:02d}.{ano}.{j}.{tr}.{origem:04d}"


arquivo = saida / "responde_por.csv"
total = 0
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_interno", "id_infracao", "numero_processo", "primeira_condenacao"])

    qtds = rng.choice(QTD, size=len(internos), p=CHANCE_QTD)
    primarios = rng.random(len(internos)) < CHANCE_PRIMARIO

    for (id_interno, nasc, sexo, id_unidade), qtd, primario in zip(
            internos.itertuples(index=False), qtds, primarios):
        pesos = PESOS[sexo][id_unidade - 1]
        if pesos.sum() == 0:
            pesos = NACIONAL[sexo]
        qtd = min(qtd, int((pesos > 0).sum()))
        infracoes = rng.choice(IDS_INFRACAO, size=qtd, replace=False, p=pesos / pesos.sum())

        # anos dos processos: entre os 18 anos do interno (ou 2000) e 2025, do mais antigo ao mais novo
        ano_min = max(int(nasc[:4]) + 18, 2000)
        anos = np.sort(rng.integers(ano_min, ANO_REF + 1, size=qtd))
        uf = uf_da_unidade[id_unidade]

        processo = None
        for k, (id_infracao, ano) in enumerate(zip(infracoes, anos)):
            if processo is None or rng.random() >= CHANCE_MESMO_PROCESSO:
                processo = numero_cnj(int(ano), uf)
            primeira = 1 if (primario and k == 0) else 0
            w.writerow([id_interno, id_infracao, processo, primeira])
            total += 1

print(f"{total} linhas de responde_por gravadas em {arquivo}")