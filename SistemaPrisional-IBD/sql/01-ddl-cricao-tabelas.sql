DROP DATABASE IF EXISTS sistema_prisional;
CREATE DATABASE sistema_prisional
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE sistema_prisional;

CREATE TABLE unidade_prisional (
    id_unidade             INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    nome                   VARCHAR(150)  NOT NULL,
    logradouro             VARCHAR(150),
    bairro                 VARCHAR(60),
    cep                    CHAR(8),
    municipio              VARCHAR(60)   NOT NULL,
    uf                     CHAR(2)       NOT NULL,
    tipo_regime            ENUM('PROVISORIO', 'FECHADO', 'SEMIABERTO', 'ABERTO',
                                'DIVERSOS', 'MEDIDA_SEGURANCA', 'OUTRO') NOT NULL,
    capacidade             INT UNSIGNED  NOT NULL,
    esfera_administrativa  ENUM('ESTADUAL', 'FEDERAL') NOT NULL,
    CONSTRAINT pk_unidade PRIMARY KEY (id_unidade)
)

CREATE TABLE infracao_penal (
    id_infracao      SMALLINT UNSIGNED  NOT NULL AUTO_INCREMENT,
    descricao        VARCHAR(120)       NOT NULL,
    diploma          VARCHAR(60)        NOT NULL,
    artigo           VARCHAR(50)        NOT NULL,
    paragrafo        VARCHAR(30),
    inciso           VARCHAR(10),
    alinea           CHAR(1),
    natureza         VARCHAR(80)        NOT NULL,
    pena_min_meses   SMALLINT UNSIGNED  NOT NULL,
    pena_max_meses   SMALLINT UNSIGNED  NOT NULL,
    hediondo         BOOLEAN            NOT NULL DEFAULT FALSE,
    vigencia_inicio  DATE,
    vigencia_fim     DATE,
    CONSTRAINT pk_infracao PRIMARY KEY (id_infracao),
    CONSTRAINT ck_infracao_pena CHECK (pena_min_meses <= pena_max_meses),
    CONSTRAINT ck_infracao_vigencia CHECK (vigencia_fim IS NULL OR vigencia_fim >= vigencia_inicio)
)

CREATE TABLE interno (
    id_interno       INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    nome             VARCHAR(100)  NOT NULL,
    data_nascimento  DATE          NOT NULL,
    sexo             ENUM('M', 'F') NOT NULL,
    escolaridade     ENUM('ANALFABETO', 'ALFABETIZADO', 'FUND_INCOMPLETO', 'FUND_COMPLETO',
                          'MEDIO_INCOMPLETO', 'MEDIO_COMPLETO', 'SUPERIOR_INCOMPLETO',
                          'SUPERIOR_COMPLETO', 'POS_GRADUACAO', 'NAO_INFORMADO') NOT NULL,
    raca_cor         ENUM('BRANCA', 'PRETA', 'PARDA', 'AMARELA', 'INDIGENA', 'NAO_INFORMADO') NOT NULL,
    id_unidade       INT UNSIGNED  NOT NULL,
    CONSTRAINT pk_interno PRIMARY KEY (id_interno),
    CONSTRAINT fk_interno_unidade FOREIGN KEY (id_unidade)
        REFERENCES unidade_prisional (id_unidade)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
)

CREATE TABLE tatuagem (
    id_interno  INT UNSIGNED  NOT NULL,
    descricao   VARCHAR(100)  NOT NULL,
    CONSTRAINT pk_tatuagem PRIMARY KEY (id_interno, descricao),
    CONSTRAINT fk_tatuagem_interno FOREIGN KEY (id_interno)
        REFERENCES interno (id_interno)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) 

CREATE TABLE responde_por (
    id_interno           INT UNSIGNED       NOT NULL,
    id_infracao          SMALLINT UNSIGNED  NOT NULL,
    numero_processo      CHAR(25)           NOT NULL,
    primeira_condenacao  BOOLEAN            NOT NULL,
    CONSTRAINT pk_responde_por PRIMARY KEY (id_interno, id_infracao, numero_processo),
    CONSTRAINT fk_rp_interno FOREIGN KEY (id_interno)
        REFERENCES interno (id_interno)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_rp_infracao FOREIGN KEY (id_infracao)
        REFERENCES infracao_penal (id_infracao)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
)

CREATE TABLE transferencia (
    id_interno          INT UNSIGNED       NOT NULL,
    numero_sequencial   SMALLINT UNSIGNED  NOT NULL,
    id_unidade_origem   INT UNSIGNED       NOT NULL,
    id_unidade_destino  INT UNSIGNED       NOT NULL,
    data_hora_saida     DATETIME           NOT NULL,
    data_hora_chegada   DATETIME,
    status              ENUM('AGENDADA', 'EM_TRANSITO', 'CONCLUIDA', 'CANCELADA') NOT NULL,
    observacao          VARCHAR(255),
    CONSTRAINT pk_transferencia PRIMARY KEY (id_interno, numero_sequencial),
    CONSTRAINT ck_transf_datas CHECK (data_hora_chegada IS NULL OR data_hora_chegada >= data_hora_saida),
    CONSTRAINT ck_transf_unidades CHECK (id_unidade_origem <> id_unidade_destino),
    CONSTRAINT fk_transf_interno FOREIGN KEY (id_interno)
        REFERENCES interno (id_interno)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_transf_origem FOREIGN KEY (id_unidade_origem)
        REFERENCES unidade_prisional (id_unidade),
    CONSTRAINT fk_transf_destino FOREIGN KEY (id_unidade_destino)
        REFERENCES unidade_prisional (id_unidade)
)