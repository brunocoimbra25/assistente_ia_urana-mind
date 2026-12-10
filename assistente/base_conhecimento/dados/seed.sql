-- Dados de teste sintéticos, sem pessoas ou fatos municipais inventados.
-- As respostas pendentes não devem ser apresentadas como informação confirmada.
CREATE TABLE IF NOT EXISTS conteudos_teste (
    id INTEGER PRIMARY KEY,
    tema TEXT NOT NULL,
    pergunta_exemplo TEXT NOT NULL,
    resposta TEXT NOT NULL,
    fonte_url TEXT,
    data_da_fonte TEXT,
    status TEXT NOT NULL
);

DELETE FROM conteudos_teste;
INSERT INTO conteudos_teste
    (id, tema, pergunta_exemplo, resposta, fonte_url, data_da_fonte, status)
VALUES
    (1, 'localizacao', 'Onde fica Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (2, 'historia', 'Qual é a história de Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (3, 'mitos_lendas', 'Quais mitos e lendas são associados a Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (4, 'cultura', 'Quais manifestações culturais de Maués posso conhecer?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (5, 'atualidades', 'Que informações atuais há sobre Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (6, 'economia', 'O que movimenta a economia de Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (7, 'politica', 'Onde encontro informações oficiais sobre a administração municipal?', 'Consultar fontes oficiais; confirmar antes de responder.', NULL, NULL, 'revisar'),
    (8, 'guarana', 'O que posso saber sobre o guaraná de Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (9, 'festividades', 'Quais são as festas e eventos da cidade?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (10, 'empresas', 'Que empresas atuam em Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (11, 'perfis_publicos', 'Quais perfis públicos falam sobre Maués?', 'A PREENCHER', NULL, NULL, 'pendente'),
    (12, 'servicos_municipais', 'Como encontro um serviço municipal?', 'Consultar os canais públicos de 04_FLUXOS.MD e confirmar o contato.', NULL, NULL, 'revisar');
