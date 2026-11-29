USE sistema_prisional;

--Consulta 1 - Versão 1: uma seleção com OR
SELECT id_interno, nome, data_nascimento, escolaridade
FROM interno
WHERE (escolaridade = 'SUPERIOR_COMPLETO' OR escolaridade = 'POS_GRADUACAO')
  AND data_nascimento >= '1990-01-01';

--Consulta 1 - Versão 2: UNION de duas seleções
(SELECT id_interno, nome, data_nascimento, escolaridade
 FROM interno
 WHERE escolaridade = 'SUPERIOR_COMPLETO'
   AND data_nascimento >= '1990-01-01')
UNION
(SELECT id_interno, nome, data_nascimento, escolaridade
 FROM interno
 WHERE escolaridade = 'POS_GRADUACAO'
   AND data_nascimento >= '1990-01-01');

--Consulta 2 - Versão 1: uma seleção com AND
SELECT id_interno, numero_sequencial, id_unidade_origem, id_unidade_destino, data_hora_saida
FROM transferencia
WHERE status = 'CONCLUIDA'
  AND data_hora_saida >= '2023-01-01 00:00:00'
  AND data_hora_saida <  '2024-01-01 00:00:00';

--Consulta 2 - Versão 2: consulta aninhada (IN sobre tuplas)
SELECT id_interno, numero_sequencial, id_unidade_origem, id_unidade_destino, data_hora_saida
FROM transferencia
WHERE data_hora_saida >= '2023-01-01 00:00:00'
  AND data_hora_saida <  '2024-01-01 00:00:00'
  AND (id_interno, numero_sequencial) IN (SELECT id_interno, numero_sequencial
                                          FROM transferencia
                                          WHERE status = 'CONCLUIDA');