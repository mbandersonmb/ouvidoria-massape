BEGIN TRANSACTION;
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
INSERT INTO "acoes_prefeitura" VALUES(1,9,1,'Recapeamento da Av. Principal','Obras de recapeamento começam na próxima semana.','A Prefeitura iniciará o recapeamento da avenida principal, com previsão de 30 dias.',NULL,'Obra','2026-12-02 10:00:00');
INSERT INTO "acoes_prefeitura" VALUES(2,1,1,'Campanha de vacinação','Vacinação contra a gripe nos postos de saúde.','A campanha acontece de segunda a sexta, das 8h às 16h, em todos os postos.',NULL,'Saúde','2026-12-04 08:00:00');
INSERT INTO "acoes_prefeitura" VALUES(3,11,1,'Mutirão de limpeza','Mutirão de limpeza nos bairros neste sábado.','Participe do mutirão: ponto de encontro na praça central às 7h.',NULL,'Evento','2026-12-05 09:00:00');
INSERT INTO "acoes_prefeitura" VALUES(4,5,1,'Matrículas abertas','Matrículas da rede municipal abertas até janeiro.','Procure a escola mais próxima com documentos do aluno e comprovante de residência.',NULL,'Educação','2026-12-06 09:00:00');
CREATE TABLE apoios_denuncia (
    id_apoio     INTEGER PRIMARY KEY AUTOINCREMENT,
    id_denuncia  INTEGER NOT NULL REFERENCES denuncias(id_denuncia) ON DELETE CASCADE,
    id_usuario   INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    data_apoio   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id_denuncia, id_usuario)
);
INSERT INTO "apoios_denuncia" VALUES(1,1,3,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(2,1,4,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(3,1,5,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(4,2,2,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(5,2,4,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(6,2,5,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(7,3,2,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(8,3,5,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(9,4,2,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(10,4,3,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(11,4,4,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(12,5,3,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(13,5,4,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(14,8,2,'2026-12-12 02:23:28');
INSERT INTO "apoios_denuncia" VALUES(15,8,3,'2026-12-12 02:23:28');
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
INSERT INTO "denuncias" VALUES(1,2,9,'Buraco enorme na rua principal','Buraco grande causando acidentes com motos.','Centro','Próximo à praça da matriz',NULL,0,'Pendente','2026-11-20 09:15:00');
INSERT INTO "denuncias" VALUES(2,3,9,'Poste sem iluminação','Rua totalmente escura há semanas, risco de assaltos.','Cohab Nova','Em frente à quadra',NULL,1,'Em Andamento','2026-11-22 19:40:00');
INSERT INTO "denuncias" VALUES(3,4,11,'Lixo acumulado na esquina','Coleta não passa há mais de 10 dias.','Centro','Esquina do mercado público',NULL,0,'Pendente','2026-11-25 07:30:00');
INSERT INTO "denuncias" VALUES(4,5,1,'Posto de saúde sem médico','Falta de atendimento médico pela manhã.','Santa Úrsula','Posto do bairro',NULL,0,'Pendente','2026-11-28 10:00:00');
INSERT INTO "denuncias" VALUES(5,2,5,'Ônibus escolar atrasando','Alunos chegando atrasados todos os dias.','Distrito de Mumbaba','Parada da escola municipal',NULL,1,'Pendente','2026-12-01 06:50:00');
INSERT INTO "denuncias" VALUES(6,3,9,'Calçada quebrada','Calçada destruída dificulta a passagem de cadeirantes.','Santa Úrsula','Ao lado da padaria',NULL,0,'Resolvido','2026-10-05 14:20:00');
INSERT INTO "denuncias" VALUES(7,4,11,'Mato alto em terreno público','Mato alto atraindo mosquitos e animais.','Campos Belos','Terreno atrás da igreja',NULL,0,'Resolvido','2026-10-12 08:10:00');
INSERT INTO "denuncias" VALUES(8,5,12,'Falta de faixa de pedestres','Cruzamento perigoso em frente à escola.','Cruzeiro','Cruzamento da escola',NULL,0,'Em Andamento','2026-12-03 11:25:00');
CREATE TABLE interacoes_solucao (
    id_interacao    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_solucao      INTEGER NOT NULL REFERENCES solucoes(id_solucao) ON DELETE CASCADE,
    id_usuario      INTEGER NOT NULL REFERENCES usuarios(id_usuario),
    curtiu          BOOLEAN NOT NULL DEFAULT 0 CHECK (curtiu IN (0, 1)),
    comentario      TEXT,
    data_interacao  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO "interacoes_solucao" VALUES(1,1,2,1,'Ficou ótimo, obrigado!','2026-12-12 02:23:28');
INSERT INTO "interacoes_solucao" VALUES(2,1,4,1,NULL,'2026-12-12 02:23:28');
INSERT INTO "interacoes_solucao" VALUES(3,1,5,0,'Demorou, mas ficou bom.','2026-12-12 02:23:28');
INSERT INTO "interacoes_solucao" VALUES(4,2,2,1,'Agora sim, bairro mais limpo.','2026-12-12 02:23:28');
CREATE TABLE secretarias (
    id_secretaria    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_secretaria  VARCHAR(100) NOT NULL UNIQUE,
    sigla            VARCHAR(20)  NOT NULL UNIQUE,
    descricao        TEXT
);
INSERT INTO "secretarias" VALUES(1,'Secretaria de Saúde','SESAU','Postos de saúde, vacinação e vigilância sanitária');
INSERT INTO "secretarias" VALUES(2,'Secretaria Social e Habitação','SESH','Programas sociais, atendimento às famílias e moradia');
INSERT INTO "secretarias" VALUES(3,'Secretaria de Comunicação','SECOM','Divulgação oficial e comunicação com a população');
INSERT INTO "secretarias" VALUES(4,'Secretaria de Cultura, Turismo e Lazer','SECTUR','Eventos culturais, turismo e espaços de lazer');
INSERT INTO "secretarias" VALUES(5,'Secretaria de Educação','SEDUC','Escolas, transporte escolar e merenda');
INSERT INTO "secretarias" VALUES(6,'Secretaria de Esporte e Juventude','SEJUV','Quadras, campos, projetos esportivos e juventude');
INSERT INTO "secretarias" VALUES(7,'Secretaria de Finanças','SEFIN','Tributos, orçamento e finanças municipais');
INSERT INTO "secretarias" VALUES(8,'Secretaria de Gestão e Articulação Política','SEGAP','Gestão administrativa e articulação institucional');
INSERT INTO "secretarias" VALUES(9,'Secretaria de Infraestrutura','SEINFRA','Ruas, calçadas, iluminação pública e drenagem');
INSERT INTO "secretarias" VALUES(10,'Secretaria de Planejamento','SEPLAN','Planejamento urbano e projetos do município');
INSERT INTO "secretarias" VALUES(11,'Secretaria de Produção Rural, Recursos Hídricos e Meio Ambiente','SEPRHMA','Zona rural, açudes, poços, limpeza urbana e meio ambiente');
INSERT INTO "secretarias" VALUES(12,'Secretaria de Segurança, Trânsito e Defesa Civil','SESTDC','Sinalização, trânsito, segurança e defesa civil');
CREATE TABLE solucoes (
    id_solucao         INTEGER PRIMARY KEY AUTOINCREMENT,
    id_denuncia        INTEGER NOT NULL UNIQUE REFERENCES denuncias(id_denuncia) ON DELETE CASCADE,
    descricao_solucao  TEXT NOT NULL,
    foto_depois_url    VARCHAR(255),
    data_resolucao     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO "solucoes" VALUES(1,6,'Calçada reconstruída com rampa de acessibilidade.',NULL,'2026-11-02 16:00:00');
INSERT INTO "solucoes" VALUES(2,7,'Roçagem e limpeza completa do terreno realizada.',NULL,'2026-10-20 09:00:00');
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
INSERT INTO "usuarios" VALUES(1,'Administrador','000.000.000-00','admin@massape.ce.gov.br','(88) 90000-0000','Centro','pbkdf2_sha256$200000$ab3e383b176223e7c9224206bb998119$038712b2817eaad27af4cd4382ad013157b4ca188d9fad6ae40a95baecb704fc','admin','2026-12-12 02:23:28');
INSERT INTO "usuarios" VALUES(2,'Maria Souza','111.111.111-11','maria@email.com','(88) 91111-1111','Centro','pbkdf2_sha256$200000$8aa64001423c974ab9438db3e4f5b97d$709dc39d65dd80efab66617603a48f6e1cf3573210cf2ad446ab94fa36bfb71f','cidadao','2026-12-12 02:23:28');
INSERT INTO "usuarios" VALUES(3,'João Lima','222.222.222-22','joao@email.com','(88) 92222-2222','Cohab Nova','pbkdf2_sha256$200000$cefef60588529b58fadd61e6d322db87$d1c7da29a25ad5c35affe03ab4c3bf8f2fbbfe8907ca6316e54c474ea0c72db3','cidadao','2026-12-12 02:23:28');
INSERT INTO "usuarios" VALUES(4,'Ana Pereira','333.333.333-33','ana@email.com','(88) 93333-3333','Santa Úrsula','pbkdf2_sha256$200000$9fc888441538875800c251440edb3521$595739968421f6394233996969c40f5dc78a9aaa90ff0d6a0eb8b6c6c0ffa31a','cidadao','2026-12-12 02:23:28');
INSERT INTO "usuarios" VALUES(5,'Carlos Alves','444.444.444-44','carlos@email.com','(88) 94444-4444','Cruzeiro','pbkdf2_sha256$200000$06726e73cacc8a2abd8332d1cb7ec287$4ffe5f8877ea3780701821559dc6523d8a24e76fe6892e620f13cf4b021978b0','cidadao','2026-12-12 02:23:28');
CREATE INDEX idx_denuncias_secretaria ON denuncias(id_secretaria);
CREATE INDEX idx_denuncias_status     ON denuncias(status);
CREATE INDEX idx_apoios_denuncia      ON apoios_denuncia(id_denuncia);
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('usuarios',5);
INSERT INTO "sqlite_sequence" VALUES('secretarias',12);
INSERT INTO "sqlite_sequence" VALUES('denuncias',8);
INSERT INTO "sqlite_sequence" VALUES('apoios_denuncia',15);
INSERT INTO "sqlite_sequence" VALUES('solucoes',2);
INSERT INTO "sqlite_sequence" VALUES('interacoes_solucao',4);
INSERT INTO "sqlite_sequence" VALUES('acoes_prefeitura',4);
COMMIT;
