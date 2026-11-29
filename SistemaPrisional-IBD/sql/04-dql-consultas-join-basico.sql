-- ============================================================================
-- CONSULTA 3: Listar o nome e a data de nascimento dos internos que possuem
-- tatuagem cuja descrição começa com 'Dragão'.
-- (Junção de 2 relações: INTERNO e TATUAGEM)
-- ============================================================================

-- Versão 3A: Junção direta sem índice na coluna descricao
SELECT
    i.nome AS nome_interno,
    i.data_nascimento,
    tat.descricao AS tatuagem
FROM interno i
INNER JOIN tatuagem tat ON i.id_interno = tat.id_interno
WHERE tat.descricao LIKE 'Dragão%';

-- Versão 3B: Criando índice na coluna descricao (o LIKE por prefixo permite usá-lo)
CREATE INDEX idx_tatuagem_descricao ON tatuagem(descricao);

SELECT
    i.nome AS nome_interno,
    i.data_nascimento,
    tat.descricao AS tatuagem
FROM interno i
INNER JOIN tatuagem tat FORCE INDEX (idx_tatuagem_descricao) ON i.id_interno = tat.id_interno
WHERE tat.descricao LIKE 'Dragão%';


-- ============================================================================
-- CONSULTA 4: Listar o interno, o número do processo e a descrição do crime
-- de todos os processos por infrações hediondas.
-- (Junção de 2 relações: RESPONDE_POR e INFRACAO_PENAL)
-- ============================================================================

-- Versão 4A: Utilizando INNER JOIN explícito
SELECT
    rp.id_interno,
    rp.numero_processo,
    ip.descricao AS infracao
FROM responde_por rp
INNER JOIN infracao_penal ip ON rp.id_infracao = ip.id_infracao
WHERE ip.hediondo = TRUE;

-- Versão 4B: Sem JOIN, utilizando subconsultas (IN no WHERE e correlacionada no SELECT)
SELECT
    rp.id_interno,
    rp.numero_processo,
    (SELECT ip.descricao FROM infracao_penal ip WHERE ip.id_infracao = rp.id_infracao) AS infracao
FROM responde_por rp
WHERE rp.id_infracao IN (SELECT id_infracao FROM infracao_penal WHERE hediondo = TRUE);


-- ============================================================================
-- CONSULTA 5: Listar o nome do interno e a unidade, o município e a UF onde
-- está alocado, para internos de unidades federais de regime fechado.
-- (Junção de 2 relações: INTERNO e UNIDADE_PRISIONAL)
-- ============================================================================

-- Versão 5A: Unidade prisional primeiro no FROM (STRAIGHT_JOIN força a ordem)
SELECT
    i.nome AS nome_interno,
    u.nome AS unidade_prisional,
    u.municipio,
    u.uf
FROM unidade_prisional u
STRAIGHT_JOIN interno i ON u.id_unidade = i.id_unidade
WHERE u.esfera_administrativa = 'FEDERAL'
  AND u.tipo_regime = 'FECHADO';

-- Versão 5B: Ordem inversa no FROM, interno primeiro (STRAIGHT_JOIN força a ordem)
SELECT
    i.nome AS nome_interno,
    u.nome AS unidade_prisional,
    u.municipio,
    u.uf
FROM interno i
STRAIGHT_JOIN unidade_prisional u ON i.id_unidade = u.id_unidade
WHERE u.esfera_administrativa = 'FEDERAL'
  AND u.tipo_regime = 'FECHADO';
