"""
Etapa 2 - Transferências (entidade fraca), SINTÉTICO

O SISDEPEN não tem histórico de transferências, então as regras são SUPOSIÇÕES:
  - 20% dos internos já foram transferidos; quem foi, tem de 1 a 4 transferências
        1: 65% | 2: 22% | 3: 9% | 4: 4%
  - O histórico é COERENTE: as transferências formam uma "corrente" que termina
    na unidade onde o interno está hoje (id_unidade da tabela interno).
        unidade A -> unidade B -> unidade ATUAL
  - 85% das transferências são para outra unidade do MESMO estado.
  - Datas entre 2015 e 2025, em ordem; a viagem dura de 2 a 12 horas
    (mesmo estado) ou de 1 a 3 dias (outro estado).
  - Status: o histórico é CONCLUIDA; 5% das vezes entra também uma CANCELADA
    (o interno não saiu do lugar). Além disso, 2% dos internos têm uma
    transferência AGENDADA para 2026 e 0,5% está EM_TRANSITO agora.
  - numero_sequencial = 1, 2, 3... na ordem das datas (chave parcial da entidade fraca).

Uso:
    python 06_transferencias.py <interno.csv> <unidade_prisional.csv> <pasta_saida>
"""
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

arq_internos, arq_unidades = sys.argv[1], sys.argv[2]
saida = Path(sys.argv[3])
saida.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2029)
NULO = "\\N"

CHANCE_TRANSFERIDO = 0.20
QTD = [1, 2, 3, 4]
CHANCE_QTD = [0.65, 0.22, 0.09, 0.04]
CHANCE_MESMA_UF = 0.85
CHANCE_CANCELADA = 0.05
CHANCE_AGENDADA = 0.02
CHANCE_EM_TRANSITO = 0.005
INICIO = datetime(2015, 1, 1)
FIM = datetime(2025, 12, 31)

OBSERVACOES = [
    "Transferência por superlotação", "Apresentação em audiência", "Progressão de regime",
    "Pedido da família", "Aproximação familiar", "Transferência por segurança",
    "Escolta reforçada", "Tratamento de saúde", "Remoção para unidade de origem",
]

unidades = pd.read_csv(arq_unidades, usecols=["id_unidade", "uf"])
UF = dict(zip(unidades.id_unidade, unidades.uf))
POR_UF = {uf: g.id_unidade.to_numpy() for uf, g in unidades.groupby("uf")}
TODAS = unidades.id_unidade.to_numpy()

internos = pd.read_csv(arq_internos, usecols=["id_interno", "data_nascimento", "id_unidade"])


def outra_unidade(atual):
    """Sorteia uma unidade diferente da atual (85% no mesmo estado)."""
    candidatas = POR_UF[UF[atual]] if rng.random() < CHANCE_MESMA_UF else TODAS
    if len(candidatas) == 1:
        candidatas = TODAS
    while True:
        u = int(rng.choice(candidatas))
        if u != atual:
            return u


def momento_saida(dia):
    return dia.replace(hour=int(rng.integers(4, 11)), minute=int(rng.choice([0, 15, 30, 45])))


def duracao(origem, destino):
    if UF[origem] == UF[destino]:
        return timedelta(hours=int(rng.integers(2, 13)))
    return timedelta(days=int(rng.integers(1, 4)), hours=int(rng.integers(0, 12)))


def observacao():
    return str(rng.choice(OBSERVACOES)) if rng.random() < 0.30 else NULO


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


arquivo = saida / "transferencia.csv"
total = 0
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_interno", "numero_sequencial", "id_unidade_origem", "id_unidade_destino",
                "data_hora_saida", "data_hora_chegada", "status", "observacao"])

    sorteio = rng.random(len(internos))
    qtds = rng.choice(QTD, size=len(internos), p=CHANCE_QTD)
    extra = rng.random(len(internos))

    for (id_interno, nasc, atual), s, qtd, e in zip(
            internos.itertuples(index=False), sorteio, qtds, extra):
        transferido = s < CHANCE_TRANSFERIDO
        agendada = e < CHANCE_AGENDADA
        em_transito = CHANCE_AGENDADA <= e < CHANCE_AGENDADA + CHANCE_EM_TRANSITO
        if not (transferido or agendada or em_transito):
            continue

        eventos = []   # (origem, destino, saida, chegada, status)
        if transferido:
            # monta a corrente DE TRÁS PARA FRENTE, terminando na unidade atual
            corrente = [atual]
            for _ in range(qtd):
                corrente.insert(0, outra_unidade(corrente[0]))
            # datas: qtd dias diferentes, em ordem, depois dos 18 anos e a partir de 2015
            inicio = max(INICIO, datetime(int(nasc[:4]) + 18, 1, 1))
            if inicio >= FIM:
                inicio = FIM - timedelta(days=60)
            dias = np.sort(rng.choice((FIM - inicio).days, size=qtd, replace=False))
            ultima_chegada = inicio
            for k in range(qtd):
                origem, destino = corrente[k], corrente[k + 1]
                saida_dt = momento_saida(inicio + timedelta(days=int(dias[k])))
                if saida_dt <= ultima_chegada:          # não sai antes de ter chegado
                    saida_dt = ultima_chegada + timedelta(days=1)
                if rng.random() < CHANCE_CANCELADA:
                    # tentativa cancelada antes desta transferência (não sai do lugar)
                    cancel_dt = saida_dt - timedelta(days=int(rng.integers(1, 30)))
                    if cancel_dt > ultima_chegada:
                        eventos.append((origem, outra_unidade(origem), cancel_dt, None, "CANCELADA"))
                ultima_chegada = saida_dt + duracao(origem, destino)
                eventos.append((origem, destino, saida_dt, ultima_chegada, "CONCLUIDA"))

        if agendada:
            dia = datetime(2026, 1, 1) + timedelta(days=int(rng.integers(0, 180)))
            eventos.append((atual, outra_unidade(atual), momento_saida(dia), None, "AGENDADA"))
        elif em_transito:
            saida_dt = momento_saida(FIM)
            eventos.append((atual, outra_unidade(atual), saida_dt, None, "EM_TRANSITO"))

        eventos.sort(key=lambda ev: ev[2])
        for seq, (origem, destino, saida_dt, chegada_dt, status) in enumerate(eventos, start=1):
            w.writerow([id_interno, seq, origem, destino, fmt(saida_dt),
                        fmt(chegada_dt) if chegada_dt else NULO, status, observacao()])
            total += 1

print(f"{total} transferências gravadas em {arquivo}")