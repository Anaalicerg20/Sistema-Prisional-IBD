"""
Etapa 1 - Infrações penais (dados REAIS: SISDEPEN + lei)

As 52 infrações são as colunas "5.14 Quantidade de incidências por tipo penal"
do SISDEPEN (cada infração aparece em 2 colunas: Masculino e Feminino).
O SISDEPEN dá o NOME e o GRUPO de cada infração; artigo, penas, se é hediondo
e vigência foram preenchidos manualmente a partir da lei (coluna "Manual").

Regras usadas no preenchimento manual:
  - pena_min/max_meses: faixa da pena prevista na lei (para os grupos "Outros",
    uma faixa aproximada que cobre os artigos do grupo).
  - hediondo: Lei 8.072/90 (com as alterações até 2024). Tráfico de drogas e
    tortura são "equiparados a hediondos" pela Constituição e foram marcados como 1.
  - vigencia_inicio: data em que o DIPLOMA (a lei) entrou em vigor.
  - vigencia_fim: preenchido só para os artigos revogados (214, 231 e 231-A).

Uso:
    python 02_infracoes.py <planilha_sisdepen.xlsx> <pasta_saida>
"""
import csv
import sys
from pathlib import Path

import pandas as pd

planilha = sys.argv[1]
saida = Path(sys.argv[2])
saida.mkdir(parents=True, exist_ok=True)

NULO = "\\N"

CP = "Código Penal (DL 2.848/1940)"
DROGAS = "Lei 11.343/2006"
ARMAS = "Lei 10.826/2003"
TRANSITO = "Lei 9.503/1997"
ECA = "Lei 8.069/1990"
GENOCIDIO = "Lei 2.889/1956"
TORTURA = "Lei 9.455/1997"
AMBIENTAL = "Lei 9.605/1998"
OUTRAS = "Legislação específica"

VIGENCIA = {
    CP: "1942-01-01", DROGAS: "2006-10-08", ARMAS: "2003-12-23",
    TRANSITO: "1998-01-22", ECA: "1990-10-14", GENOCIDIO: "1956-10-01",
    TORTURA: "1997-04-08", AMBIENTAL: "1998-02-13", OUTRAS: None,
}

# Na MESMA ordem das colunas 5.14 da planilha.
# (descricao, diploma, artigo, paragrafo, inciso, pena_min, pena_max, hediondo, vigencia_fim)
INFRACOES = [
    ("Homicídio simples", CP, "121", "caput", None, 72, 240, 0, None),
    ("Homicídio culposo", CP, "121", "§ 3º", None, 12, 36, 0, None),
    ("Homicídio qualificado", CP, "121", "§ 2º", None, 144, 360, 1, None),
    ("Aborto", CP, "124 a 127", None, None, 12, 120, 0, None),
    ("Lesão corporal", CP, "129", "caput, §§ 1º, 2º, 3º e 6º", None, 3, 144, 0, None),
    ("Violência doméstica", CP, "129", "§ 9º", None, 24, 60, 0, None),
    ("Sequestro e cárcere privado", CP, "148", None, None, 12, 96, 0, None),
    ("Outros crimes contra a pessoa", CP, "122 a 154-A", None, None, 1, 96, 0, None),
    ("Furto simples", CP, "155", "caput", None, 12, 48, 0, None),
    ("Furto qualificado", CP, "155", "§§ 4º e 5º", None, 24, 96, 0, None),
    ("Roubo simples", CP, "157", "caput", None, 48, 120, 0, None),
    ("Roubo qualificado", CP, "157", "§ 2º", None, 64, 180, 0, None),
    ("Latrocínio", CP, "157", "§ 3º", None, 240, 360, 1, None),
    ("Extorsão", CP, "158", None, None, 48, 120, 0, None),
    ("Extorsão mediante sequestro", CP, "159", None, None, 96, 360, 1, None),
    ("Apropriação indébita", CP, "168", None, None, 12, 48, 0, None),
    ("Apropriação indébita previdenciária", CP, "168-A", None, None, 24, 60, 0, None),
    ("Estelionato", CP, "171", None, None, 12, 60, 0, None),
    ("Receptação", CP, "180", "caput", None, 12, 48, 0, None),
    ("Receptação qualificada", CP, "180", "§ 1º", None, 36, 96, 0, None),
    ("Outros crimes contra o patrimônio", CP, "156 a 179", None, None, 1, 60, 0, None),
    ("Estupro", CP, "213", None, None, 72, 360, 1, None),
    ("Atentado violento ao pudor", CP, "214", None, None, 72, 120, 1, "2009-08-10"),
    ("Estupro de vulnerável", CP, "217-A", None, None, 96, 360, 1, None),
    ("Corrupção de menores", CP, "218", None, None, 24, 60, 0, None),
    ("Tráfico internacional de pessoa para fim de exploração sexual", CP, "231", None, None, 36, 96, 0, "2016-11-21"),
    ("Tráfico interno de pessoa para fim de exploração sexual", CP, "231-A", None, None, 24, 72, 0, "2016-11-21"),
    ("Outros crimes contra a dignidade sexual", CP, "215, 216-A, 218-A, 218-B, 227 a 230", None, None, 12, 120, 0, None),
    ("Quadrilha ou bando", CP, "288", None, None, 12, 36, 0, None),
    ("Moeda falsa", CP, "289", None, None, 36, 144, 0, None),
    ("Falsificação de papéis, selos, sinal e documentos públicos", CP, "293 a 297", None, None, 24, 96, 0, None),
    ("Falsidade ideológica", CP, "299", None, None, 12, 60, 0, None),
    ("Uso de documento falso", CP, "304", None, None, 24, 72, 0, None),
    ("Peculato", CP, "312 e 313", None, None, 12, 144, 0, None),
    ("Concussão e excesso de exação", CP, "316", None, None, 24, 144, 0, None),
    ("Corrupção passiva", CP, "317", None, None, 24, 144, 0, None),
    ("Corrupção ativa", CP, "333", None, None, 24, 144, 0, None),
    ("Contrabando ou descaminho", CP, "334 e 334-A", None, None, 12, 60, 0, None),
    ("Tráfico de drogas", DROGAS, "33", "caput", None, 60, 180, 1, None),
    ("Associação para o tráfico", DROGAS, "35", None, None, 36, 120, 0, None),
    ("Tráfico internacional de drogas", DROGAS, "33 c/c 40", None, "I", 70, 300, 1, None),
    ("Porte ilegal de arma de fogo de uso permitido", ARMAS, "14", None, None, 24, 48, 0, None),
    ("Disparo de arma de fogo", ARMAS, "15", None, None, 24, 48, 0, None),
    ("Posse ou porte ilegal de arma de fogo de uso restrito", ARMAS, "16", None, None, 36, 72, 0, None),
    ("Comércio ilegal de arma de fogo", ARMAS, "17", None, None, 72, 144, 1, None),
    ("Tráfico internacional de arma de fogo", ARMAS, "18", None, None, 96, 192, 1, None),
    ("Homicídio culposo na condução de veículo automotor", TRANSITO, "302", None, None, 24, 48, 0, None),
    ("Outros crimes de legislação específica", OUTRAS, "303 a 312", None, None, 6, 60, 0, None),
    ("Crimes do Estatuto da Criança e do Adolescente", ECA, "228 a 244-B", None, None, 6, 96, 0, None),
    ("Genocídio", GENOCIDIO, "1º", None, None, 144, 360, 1, None),
    ("Tortura", TORTURA, "1º", None, None, 24, 192, 1, None),
    ("Crimes contra o meio ambiente", AMBIENTAL, "29 a 69-A", None, None, 1, 60, 0, None),
]

# Pega da planilha o GRUPO (natureza) de cada infração e confere se as 52
# colunas batem com a lista acima.
df = pd.read_excel(planilha, nrows=0)
colunas = [c for c in df.columns if c.startswith("5.14") and c.endswith("| Masculino")]
assert len(colunas) == len(INFRACOES) == 52, f"esperava 52 infrações, achei {len(colunas)}"


def natureza(coluna):
    # "5.14 ... | GRUPO: CÓDIGO PENAL | Grupo: Crimes contra a pessoa | Homicídio ... | Masculino"
    parte = [p.strip() for p in coluna.split("|")][2]
    return parte.replace("Grupo:", "").strip()


def v(x):
    return NULO if x is None else x


linhas = []
for i, (col, inf) in enumerate(zip(colunas, INFRACOES), start=1):
    desc, diploma, artigo, paragrafo, inciso, pmin, pmax, hed, fim = inf
    linhas.append([i, desc, diploma, artigo, v(paragrafo), v(inciso), NULO,
                   natureza(col), pmin, pmax, hed, v(VIGENCIA[diploma]), v(fim)])

arquivo = saida / "infracao_penal.csv"
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_infracao", "descricao", "diploma", "artigo", "paragrafo", "inciso",
                "alinea", "natureza", "pena_min_meses", "pena_max_meses", "hediondo",
                "vigencia_inicio", "vigencia_fim"])
    w.writerows(linhas)

print(f"{len(linhas)} infrações gravadas em {arquivo}")