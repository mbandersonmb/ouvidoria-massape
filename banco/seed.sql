-- Dados de teste da Ouvidoria de Massapê (usuários são criados pelo init_db.py, com senha em hash)
INSERT INTO secretarias (nome_secretaria, sigla, descricao) VALUES
 ('Secretaria de Saúde', 'SESAU', 'Postos de saúde, vacinação e vigilância sanitária'),
 ('Secretaria Social e Habitação', 'SESH', 'Programas sociais, atendimento às famílias e moradia'),
 ('Secretaria de Comunicação', 'SECOM', 'Divulgação oficial e comunicação com a população'),
 ('Secretaria de Cultura, Turismo e Lazer', 'SECTUR', 'Eventos culturais, turismo e espaços de lazer'),
 ('Secretaria de Educação', 'SEDUC', 'Escolas, transporte escolar e merenda'),
 ('Secretaria de Esporte e Juventude', 'SEJUV', 'Quadras, campos, projetos esportivos e juventude'),
 ('Secretaria de Finanças', 'SEFIN', 'Tributos, orçamento e finanças municipais'),
 ('Secretaria de Gestão e Articulação Política', 'SEGAP', 'Gestão administrativa e articulação institucional'),
 ('Secretaria de Infraestrutura', 'SEINFRA', 'Ruas, calçadas, iluminação pública e drenagem'),
 ('Secretaria de Planejamento', 'SEPLAN', 'Planejamento urbano e projetos do município'),
 ('Secretaria de Produção Rural, Recursos Hídricos e Meio Ambiente', 'SEPRHMA', 'Zona rural, açudes, poços, limpeza urbana e meio ambiente'),
 ('Secretaria de Segurança, Trânsito e Defesa Civil', 'SESTDC', 'Sinalização, trânsito, segurança e defesa civil');

-- id_usuario 1 = admin, 2..5 = cidadãos (criados pelo init_db.py)
INSERT INTO denuncias (id_usuario, id_secretaria, titulo, descricao, bairro, endereco_referencia, foto_url, anonima, status, data_criacao) VALUES
 (2, 9, 'Buraco enorme na rua principal', 'Buraco grande causando acidentes com motos.', 'Centro', 'Próximo à praça da matriz', NULL, 0, 'Pendente', '2026-11-20 09:15:00'),
 (3, 9, 'Poste sem iluminação', 'Rua totalmente escura há semanas, risco de assaltos.', 'Cohab Nova', 'Em frente à quadra', NULL, 1, 'Em Andamento', '2026-11-22 19:40:00'),
 (4, 11, 'Lixo acumulado na esquina', 'Coleta não passa há mais de 10 dias.', 'Centro', 'Esquina do mercado público', NULL, 0, 'Pendente', '2026-11-25 07:30:00'),
 (5, 1, 'Posto de saúde sem médico', 'Falta de atendimento médico pela manhã.', 'Santa Úrsula', 'Posto do bairro', NULL, 0, 'Pendente', '2026-11-28 10:00:00'),
 (2, 5, 'Ônibus escolar atrasando', 'Alunos chegando atrasados todos os dias.', 'Distrito de Mumbaba', 'Parada da escola municipal', NULL, 1, 'Pendente', '2026-12-01 06:50:00'),
 (3, 9, 'Calçada quebrada', 'Calçada destruída dificulta a passagem de cadeirantes.', 'Santa Úrsula', 'Ao lado da padaria', NULL, 0, 'Resolvido', '2026-10-05 14:20:00'),
 (4, 11, 'Mato alto em terreno público', 'Mato alto atraindo mosquitos e animais.', 'Campos Belos', 'Terreno atrás da igreja', NULL, 0, 'Resolvido', '2026-10-12 08:10:00'),
 (5, 12, 'Falta de faixa de pedestres', 'Cruzamento perigoso em frente à escola.', 'Cruzeiro', 'Cruzamento da escola', NULL, 0, 'Em Andamento', '2026-12-03 11:25:00');

INSERT INTO apoios_denuncia (id_denuncia, id_usuario) VALUES
 (1,3),(1,4),(1,5),(2,2),(2,4),(2,5),(3,2),(3,5),(4,2),(4,3),(4,4),(5,3),(5,4),(8,2),(8,3);

INSERT INTO solucoes (id_denuncia, descricao_solucao, foto_depois_url, data_resolucao) VALUES
 (6, 'Calçada reconstruída com rampa de acessibilidade.', NULL, '2026-11-02 16:00:00'),
 (7, 'Roçagem e limpeza completa do terreno realizada.', NULL, '2026-10-20 09:00:00');

INSERT INTO interacoes_solucao (id_solucao, id_usuario, curtiu, comentario) VALUES
 (1, 2, 1, 'Ficou ótimo, obrigado!'),
 (1, 4, 1, NULL),
 (1, 5, 0, 'Demorou, mas ficou bom.'),
 (2, 2, 1, 'Agora sim, bairro mais limpo.');

INSERT INTO acoes_prefeitura (id_secretaria, id_admin, titulo, resumo, conteudo, categoria, data_publicacao) VALUES
 (9, 1, 'Recapeamento da Av. Principal', 'Obras de recapeamento começam na próxima semana.', 'A Prefeitura iniciará o recapeamento da avenida principal, com previsão de 30 dias.', 'Obra', '2026-12-02 10:00:00'),
 (1, 1, 'Campanha de vacinação', 'Vacinação contra a gripe nos postos de saúde.', 'A campanha acontece de segunda a sexta, das 8h às 16h, em todos os postos.', 'Saúde', '2026-12-04 08:00:00'),
 (11, 1, 'Mutirão de limpeza', 'Mutirão de limpeza nos bairros neste sábado.', 'Participe do mutirão: ponto de encontro na praça central às 7h.', 'Evento', '2026-12-05 09:00:00'),
 (5, 1, 'Matrículas abertas', 'Matrículas da rede municipal abertas até janeiro.', 'Procure a escola mais próxima com documentos do aluno e comprovante de residência.', 'Educação', '2026-12-06 09:00:00');
