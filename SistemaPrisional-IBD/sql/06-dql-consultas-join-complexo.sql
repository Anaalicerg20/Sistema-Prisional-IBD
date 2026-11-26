-- ============================================================================
-- CONSULTA 1: Listar o nome do interno, a unidade prisional onde está alocado,
-- o número do processo e a descrição do crime para infrações hediondas 
-- cometidas por internos de unidades federais.
-- (Junção de 4 relações: INTERNO, UNIDADE_PRISIONAL, RESPONDE_POR, INFRACAO_PENAL)
-- ============================================================================

-- Versão 1A: Utilizando INNER JOIN explícito (Padrão ANSI)
SELECT 
    i.nome AS nome_interno,
    u.nome AS unidade_prisional,
    rp.numero_processo,
    ip.descricao AS infracao
FROM interno i
INNER JOIN unidade_prisional u ON i.id_unidade = u.id_unidade
INNER JOIN responde_por rp ON i.id_interno = rp.id_interno
INNER JOIN infracao_penal ip ON rp.id_infracao = ip.id_infracao
WHERE u.esfera_administrativa = 'FEDERAL' 
  AND ip.hediondo = TRUE;

-- Versão 1B: Utilizando junção implícita na cláusula WHERE e ordem inversa no FROM
SELECT 
    i.nome AS nome_interno,
    u.nome AS unidade_prisional,
    rp.numero_processo,
    ip.descricao AS infracao
FROM infracao_penal ip, responde_por rp, interno i, unidade_prisional u
WHERE ip.id_infracao = rp.id_infracao
  AND rp.id_interno = i.id_interno
  AND i.id_unidade = u.id_unidade
  AND u.esfera_administrativa = 'FEDERAL'
  AND ip.hediondo = TRUE;


-- ============================================================================
-- CONSULTA 2: Exibir o histórico de transferências concluídas, mostrando o nome
-- do interno, a data de saída, o nome da unidade de origem e o nome da unidade 
-- de destino.
-- (Junção de 3 relações: TRANSFERENCIA, INTERNO e UNIDADE_PRISIONAL usada 2x)
-- ============================================================================

-- Versão 2A: Utilizando múltiplos INNER JOINs (Auto-junção na tabela de unidades)
SELECT 
    i.nome AS nome_interno,
    t.data_hora_saida,
    u_orig.nome AS unidade_origem,
    u_dest.nome AS unidade_destino
FROM transferencia t
INNER JOIN interno i ON t.id_interno = i.id_interno
INNER JOIN unidade_prisional u_orig ON t.id_unidade_origem = u_orig.id_unidade
INNER JOIN unidade_prisional u_dest ON t.id_unidade_destino = u_dest.id_unidade
WHERE t.status = 'CONCLUIDA';

-- Versão 2B: Utilizando Subconsultas Correlacionadas na cláusula SELECT
SELECT 
    i.nome AS nome_interno,
    t.data_hora_saida,
    (SELECT u1.nome FROM unidade_prisional u1 WHERE u1.id_unidade = t.id_unidade_origem) AS unidade_origem,
    (SELECT u2.nome FROM unidade_prisional u2 WHERE u2.id_unidade = t.id_unidade_destino) AS unidade_destino
FROM transferencia t
INNER JOIN interno i ON t.id_interno = i.id_interno
WHERE t.status = 'CONCLUIDA';


-- ============================================================================
-- CONSULTA 3: Buscar o nome, a descrição da tatuagem e a unidade prisional 
-- de internos que possuem tatuagens contendo a palavra 'Dragão' e estão 
-- alocados em unidades de regime fechado no estado de Minas Gerais (MG).
-- (Junção de 3 relações: INTERNO, TATUAGEM e UNIDADE_PRISIONAL)
-- ============================================================================

-- Versão 3A: Junção direta sem índices secundários nas colunas de filtro
SELECT 
    i.nome AS nome_interno,
    tat.descricao AS tatuagem,
    u.nome AS unidade_prisional
FROM interno i
INNER JOIN tatuagem tat ON i.id_interno = tat.id_interno
INNER JOIN unidade_prisional u ON i.id_unidade = u.id_unidade
WHERE u.uf = 'MG' 
  AND u.tipo_regime = 'FECHADO'
  AND tat.descricao LIKE '%Dragão%';

-- Versão 3B: Criando índice composto na tabela de unidades e invertendo a ordem 
-- de filtragem via subconsulta (CTE / Tabela Derivada)
CREATE INDEX idx_unidade_uf_regime ON unidade_prisional(uf, tipo_regime);

SELECT 
    i.nome AS nome_interno,
    tat.descricao AS tatuagem,
    u_filtrada.nome AS unidade_prisional
FROM (
    SELECT id_unidade, nome 
    FROM unidade_prisional 
    WHERE uf = 'MG' AND tipo_regime = 'FECHADO'
) AS u_filtrada
INNER JOIN interno i ON u_filtrada.id_unidade = i.id_unidade
INNER JOIN tatuagem tat ON i.id_interno = tat.id_interno
WHERE tat.descricao LIKE '%Dragão%';

-- Comando para remover o índice caso precise repetir os testes da Versão 3A:
-- DROP INDEX idx_unidade_uf_regime ON unidade_prisional;