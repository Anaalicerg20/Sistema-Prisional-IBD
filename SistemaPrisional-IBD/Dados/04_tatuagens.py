"""
Etapa 2 - Tatuagens (dados SINTÉTICOS)

O SISDEPEN não tem dados de tatuagem, então aqui as regras são SUPOSIÇÕES nossas:
  - 63% dos internos têm pelo menos uma tatuagem;
  - quem tem, tem de 1 a 5 (quanto mais tatuagens, menos gente);
  - cada tatuagem = um desenho + um lugar do corpo. Ex.: "Dragão no braço direito".
O mesmo interno não repete a mesma tatuagem (é a chave primária da tabela).

Lê o interno.csv (gerado pelo 03_internos.py) só para saber os ids dos internos.

Uso:
    python 04_tatuagens.py <interno.csv> <pasta_saida>
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

arquivo_internos = sys.argv[1]
saida = Path(sys.argv[2])
saida.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2027)

PROPORCAO_COM_TATUAGEM = 0.63
QUANTIDADES = [1, 2, 3, 4, 5]
CHANCE_QUANTIDADE = [0.40, 0.27, 0.17, 0.10, 0.06]

DESENHOS = [
    "Dragão", "Dragão oriental", "Dragão tribal", "Rosa", "Terço", "Nome da mãe",
    "Nome do filho", "Nome da filha", "Data de nascimento", "Coração", "Estrela",
    "Cruz", "Leão", "Tigre", "Águia", "Caveira", "Asas", "Infinito", "Âncora",
    "Relógio", "Tribal", "Escrita Fé", "Pomba", "Borboleta", "Lua", "Sol",
    "Mandala", "Carpa", "Cobra", "Escorpião", "Coroa", "Bússola", "Flor de lótus",
    "Lobo", "Coruja", "Pena", "Raposa", "Escrita Família", "Notas musicais", "Fênix",
]
LOCAIS = [
    "no braço direito", "no braço esquerdo", "no antebraço direito",
    "no antebraço esquerdo", "no peito", "nas costas", "no pescoço",
    "na mão direita", "na mão esquerda", "na perna direita", "na perna esquerda",
    "na panturrilha", "no ombro direito", "no ombro esquerdo",
]
TATUAGENS = [f"{d} {l}" for d in DESENHOS for l in LOCAIS]   # 40 x 14 = 560 opções

ids = pd.read_csv(arquivo_internos, usecols=["id_interno"])["id_interno"].to_numpy()

# quem tem tatuagem, e quantas
tem = rng.random(len(ids)) < PROPORCAO_COM_TATUAGEM
ids_tatuados = ids[tem]
qtds = rng.choice(QUANTIDADES, size=len(ids_tatuados), p=CHANCE_QUANTIDADE)

arquivo = saida / "tatuagem.csv"
total = 0
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_interno", "descricao"])
    for id_interno, qtd in zip(ids_tatuados, qtds):
        # replace=False: sorteia SEM repetir, para não violar a chave primária
        for desc in rng.choice(TATUAGENS, size=qtd, replace=False):
            w.writerow([id_interno, desc])
            total += 1

print(f"{total} tatuagens de {len(ids_tatuados)} internos gravadas em {arquivo}")