-- Ouvidoria Pública Digital de Massapê - Estrutura (SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE usuarios (
    id_usuario     INTEGER PRIMARY KEY AUTOINCREMENT,
    nome           VARCHAR(120) NOT NULL,
    cpf            VARCHAR(14)  NOT NULL UNIQUE,
    email          VARCHAR(120) NOT NULL UNIQUE,
    telefone       VARCHAR(20),
    bairro         VARCHAR(80)  NOT NULL,
    senha_hash     VARCHAR(255) NOT NULL,
    tipo_perfil    VARCHAR(20)  NOT NULL DEFAULT 'cidadao'
                   CHECK (tipo_perfil IN ('cidadao', 'admin')),
    data_cadastro  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE secretarias (
    id_secretaria    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_secretaria  VARCHAR(100) NOT NULL UNIQUE,
    sigla            VARCHAR(20)  NOT NULL UNIQUE,
    descricao        TEXT
);

CREATE TABLE denuncias (
    id_denuncia          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario           INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    id_secretaria        INTEGER NOT NULL REFERENCES secretarias(id_secretaria),
    titulo               VARCHAR(150) NOT NULL,
    descricao            TEXT NOT NULL,
    bairro               VARCHAR(80) NOT NULL,
    endereco_referencia  VARCHAR(150),
    foto_url             VARCHAR(255),
    anonima              BOOLEAN NOT NULL DEFAULT 0 CHECK (anonima IN (0, 1)),
    status               VARCHAR(30) NOT NULL DEFAULT 'Pendente'
                         CHECK (status IN ('Pendente', 'Em Andamento', 'Resolvido')),
    data_criacao         TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE apoios_denuncia (
    id_apoio     INTEGER PRIMARY KEY AUTOINCREMENT,
    id_denuncia  INTEGER NOT NULL REFERENCES denuncias(id_denuncia) ON DELETE CASCADE,
    id_usuario   INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    data_apoio   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id_denuncia, id_usuario)
);

CREATE TABLE solucoes (
    id_solucao         INTEGER PRIMARY KEY AUTOINCREMENT,
    id_denuncia        INTEGER NOT NULL UNIQUE REFERENCES denuncias(id_denuncia) ON DELETE CASCADE,
    descricao_solucao  TEXT NOT NULL,
    foto_depois_url    VARCHAR(255),
    data_resolucao     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE interacoes_solucao (
    id_interacao    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_solucao      INTEGER NOT NULL REFERENCES solucoes(id_solucao) ON DELETE CASCADE,
    id_usuario      INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    curtiu          BOOLEAN NOT NULL DEFAULT 0 CHECK (curtiu IN (0, 1)),
    comentario      TEXT,
    data_interacao  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE acoes_prefeitura (
    id_acao          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_secretaria    INTEGER NOT NULL REFERENCES secretarias(id_secretaria),
    id_admin         INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    titulo           VARCHAR(150) NOT NULL,
    resumo           VARCHAR(255) NOT NULL,
    conteudo         TEXT NOT NULL,
    foto_capa_url    VARCHAR(255),
    categoria        VARCHAR(30) NOT NULL
                     CHECK (categoria IN ('Obra', 'Saúde', 'Educação', 'Evento', 'Comunicado')),
    data_publicacao  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_denuncias_secretaria ON denuncias(id_secretaria);
CREATE INDEX idx_denuncias_status     ON denuncias(status);
CREATE INDEX idx_apoios_denuncia      ON apoios_denuncia(id_denuncia);
