USE sistema_prisional;

-- unidade_prisional
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.10/Uploads/unidade_prisional.csv'
INTO TABLE unidade_prisional
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_unidade, nome, logradouro, bairro, cep, municipio, uf, tipo_regime, capacidade, esfera_administrativa);

-- infracao_penal
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.10/Uploads/infracao_penal.csv'
INTO TABLE infracao_penal
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_infracao, descricao, diploma, artigo, paragrafo, inciso, alinea, natureza,
 pena_min_meses, pena_max_meses, hediondo, vigencia_inicio, vigencia_fim);

-- interno
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.10/Uploads/interno.csv'
INTO TABLE interno
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_interno, nome, data_nascimento, sexo, escolaridade, raca_cor, id_unidade);

-- tatuagem
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.10/Uploads/tatuagem.csv'
INTO TABLE tatuagem
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_interno, descricao);

-- responde_por
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.10/Uploads/responde_por.csv'
INTO TABLE responde_por
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_interno, id_infracao, numero_processo, primeira_condenacao);

-- transferencia
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 26.10/Uploads/transferencia.csv'
INTO TABLE transferencia
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(id_interno, numero_sequencial, id_unidade_origem, id_unidade_destino,
 data_hora_saida, data_hora_chegada, status, observacao);