-- ============================================================================
-- CONSULTA 9: Contar quantas condenações primárias (primeira_condenacao = TRUE)
-- estão associadas a cada infração penal, incluindo as que não têm nenhuma.
-- (Agregação sobre a junção de 2 relações: INFRACAO_PENAL e RESPONDE_POR)
-- ============================================================================

-- Versão 9A: Junção direta e agregação sobre o resultado da junção
SELECT
    ip.id_infracao,
    ip.descricao AS infracao,
    COUNT(rp.id_interno) AS condenacoes_primarias
FROM infracao_penal ip
LEFT JOIN responde_por rp ON ip.id_infracao = rp.id_infracao
                         AND rp.primeira_condenacao = TRUE
GROUP BY ip.id_infracao, ip.descricao
ORDER BY condenacoes_primarias DESC, ip.id_infracao;

-- Versão 9B: Agregação em subconsulta (tabela derivada) antes da junção
SELECT
    ip.id_infracao,
    ip.descricao AS infracao,
    COALESCE(rp_agg.qtd, 0) AS condenacoes_primarias
FROM infracao_penal ip
LEFT JOIN (
    SELECT id_infracao, COUNT(*) AS qtd
    FROM responde_por
    WHERE primeira_condenacao = TRUE
    GROUP BY id_infracao
) AS rp_agg ON ip.id_infracao = rp_agg.id_infracao
ORDER BY condenacoes_primarias DESC, ip.id_infracao;


-- ============================================================================
-- CONSULTA 10: Calcular a escolaridade mediana dos internos por região da
-- unidade prisional onde estão alocados. A ordem da escolaridade é a do ENUM,
-- 'NAO_INFORMADO' é desconsiderado e, com n par, usa-se a mediana inferior.
-- (Agregação sobre a junção de 2 relações: INTERNO e UNIDADE_PRISIONAL)
-- ============================================================================

-- Versão 10A: Numeração de cada interno na região (ROW_NUMBER) e posição central
WITH base AS (
    SELECT
        CASE
            WHEN u.uf IN ('AC','AM','AP','PA','RO','RR','TO')           THEN 'Norte'
            WHEN u.uf IN ('AL','BA','CE','MA','PB','PE','PI','RN','SE') THEN 'Nordeste'
            WHEN u.uf IN ('DF','GO','MS','MT')                          THEN 'Centro-Oeste'
            WHEN u.uf IN ('ES','MG','RJ','SP')                          THEN 'Sudeste'
            WHEN u.uf IN ('PR','RS','SC')                               THEN 'Sul'
        END AS regiao,
        i.escolaridade,
        i.escolaridade + 0 AS nivel
    FROM interno i
    INNER JOIN unidade_prisional u ON i.id_unidade = u.id_unidade
    WHERE i.escolaridade <> 'NAO_INFORMADO'
),
ordenado AS (
    SELECT
        regiao,
        escolaridade,
        ROW_NUMBER() OVER (PARTITION BY regiao ORDER BY nivel) AS pos,
        COUNT(*) OVER (PARTITION BY regiao) AS total
    FROM base
)
SELECT
    regiao,
    escolaridade AS escolaridade_mediana,
    total AS internos
FROM ordenado
WHERE pos = CEIL(total / 2)
ORDER BY regiao;

-- Versão 10B: Agregação prévia por (região, escolaridade) e frequência acumulada
WITH frequencia AS (
    SELECT
        CASE
            WHEN u.uf IN ('AC','AM','AP','PA','RO','RR','TO')           THEN 'Norte'
            WHEN u.uf IN ('AL','BA','CE','MA','PB','PE','PI','RN','SE') THEN 'Nordeste'
            WHEN u.uf IN ('DF','GO','MS','MT')                          THEN 'Centro-Oeste'
            WHEN u.uf IN ('ES','MG','RJ','SP')                          THEN 'Sudeste'
            WHEN u.uf IN ('PR','RS','SC')                               THEN 'Sul'
        END AS regiao,
        i.escolaridade,
        i.escolaridade + 0 AS nivel,
        COUNT(*) AS qtd
    FROM interno i
    INNER JOIN unidade_prisional u ON i.id_unidade = u.id_unidade
    WHERE i.escolaridade <> 'NAO_INFORMADO'
    GROUP BY regiao, i.escolaridade, nivel
),
acumulado AS (
    SELECT
        regiao,
        escolaridade,
        qtd,
        SUM(qtd) OVER (PARTITION BY regiao ORDER BY nivel) AS acumulado,
        SUM(qtd) OVER (PARTITION BY regiao) AS total
    FROM frequencia
)
SELECT
    regiao,
    escolaridade AS escolaridade_mediana,
    total AS internos
FROM acumulado
WHERE acumulado >= CEIL(total / 2)
  AND acumulado - qtd < CEIL(total / 2)
ORDER BY regiao;
