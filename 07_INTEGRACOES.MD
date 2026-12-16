# Integrações do assistente

## Integrações previstas

A integração será local e híbrida. Perguntas com campos exatos passam pelo roteador para consultas diretas. Perguntas abertas consultam o índice local do RAG; o Ollama gera a resposta somente com o contexto recuperado. As fontes não estão conectadas a sistemas municipais reais.

~~~text
Navegador no computador
  └─ HTTP local: POST /chat
       └─ FastAPI e roteador de intents
            ├─ Consulta direta: SQLite (somente leitura)
            ├─ Consulta direta: API simulada local (GET /api/v1/temas)
            ├─ Consulta direta: CSV com campos exatos
            └─ RAG local
                 ├─ Chroma: índice de FAQ, PDF e CSV em texto
                 ├─ Ollama /api/embed: embeddings locais
                 └─ Ollama /api/chat: resposta com contexto recuperado

Atualização manual, separada do chat:
Coletor local → GET HTTPS em fontes oficiais aprovadas → pasta local pendente → revisão do autor → aprovação explícita → atualização manual da base → reindexação
~~~

| Origem | Destino | Tipo | O que a integração faz |
|---|---|---|---|
| Site responsivo | Assistente FastAPI | HTTP local, POST | Envia pergunta por texto ou texto transcrito da voz; recebe texto, fontes e indicador de handoff. |
| Assistente FastAPI | Ollama | HTTP local, POST /api/chat | Envia instruções, pergunta e contexto recuperado ao modelo local qwen3.5:2b. |
| Ingestor/RAG | Ollama | HTTP local, POST /api/embed | Gera embeddings de trechos e consultas com nomic-embed-text-v2-moe. |
| Roteador | Chroma | Chamada interna Python | Recupera trechos próximos da pergunta no índice persistido em assistente/indice/. |
| Roteador | SQLite de teste | Consulta local somente leitura | Procura registros estruturados por tema e status. O banco contém dados de teste; as respostas municipais estão pendentes. |
| Roteador | API simulada | HTTP local, GET | Obtém temas e estados de preenchimento na rota preparada /api/v1/temas. |
| Roteador | Planilha CSV | Leitura local | Pesquisa campos exatos. O conteúdo textual do CSV também pode ser indexado no RAG. |
| Ingestor/RAG | PDF e FAQ Markdown | Leitura local | Extrai texto e metadados, divide em trechos, gera embeddings e grava-os no índice Chroma. |
| Coletor local | URLs HTTPS já aprovadas no registro | HTTP, GET | Busca uma cópia para revisão em uma execução manual e salva em `assistente/base_conhecimento/pendentes/`; não altera a base ativa nem o índice. |

Os endpoints documentados do Ollama são POST /api/chat para gerar mensagem e POST /api/embed para gerar embeddings. [API de chat do Ollama](https://docs.ollama.com/api/chat), [API de embeddings do Ollama](https://docs.ollama.com/api/embed).

**Plano em três passos**

1. Começar com os materiais simulados deste repositório, sem fatos municipais não confirmados.
2. Substituir marcadores por planilha, banco e API de teste com dados fictícios e fontes verificáveis.
3. Conectar a sistema real somente se houver tempo, acesso autorizado, fonte apropriada e revisão de privacidade. Não encaminhar perguntas, áudio ou histórico do usuário.

## Primeira integração a implementar

Implementar **Site → Assistente → Ollama → FAQ via RAG**. Esse caminho valida a entrada e a resposta do site, a chamada local ao modelo e a recuperação de fontes antes de adicionar consultas diretas.

O FAQ contém apoio sobre o próprio projeto; os fatos municipais aprovados estão em oito recortes locais de fontes oficiais. O fluxo de teste cobre esses recortes, mas não representa todos os temas da cidade.

## Dados enviados e recebidos

Os exemplos abaixo descrevem contratos planejados, com dados de demonstração. Não indicam que os endpoints já estejam implementados ou testados, exceto GET /api/v1/temas, cuja rota está preparada no mock local. O campo texto será mostrado na interface; fontes serão apresentadas junto da resposta; handoff fará a interface mostrar os canais públicos de 04_FLUXOS.MD. O sistema não afirmará que transferiu a conversa para um atendente.

| Integração | Método e endereço local | Dados de entrada e saída | Campo usado |
|---|---|---|---|
| Site → assistente | POST http://127.0.0.1:8000/chat | JSON com pergunta e, se necessário, contexto temporário da sessão; devolve texto, fontes e handoff. | texto, fontes, handoff |
| Assistente → Ollama chat | POST http://127.0.0.1:11434/api/chat | Envia modelo e mensagens com instruções, pergunta e trechos recuperados. Ollama devolve message e done. | message.content |
| Ingestor/consulta → Ollama embeddings | POST http://127.0.0.1:11434/api/embed | Envia modelo e texto ou lista de textos; Ollama devolve embeddings. | Vetores para Chroma; não são exibidos à pessoa. |
| Roteador → Chroma | Chamada interna planejada, sem HTTP | Recebe pergunta e configuração de resultados; devolve trechos e metadados. | Trechos, título, caminho/URL e data da fonte. |
| Roteador → SQLite | Consulta SQL local parametrizada, modo somente leitura | Procura o tema e devolve campos estruturados. | Só responder quando status e fonte permitirem. |
| Roteador → API simulada | GET http://127.0.0.1:8000/api/v1/temas | Sem corpo de entrada; devolve temas de demonstração e estado de preenchimento. | itens para consulta interna; mostrar aviso de demonstração. |
| Roteador → CSV | Leitura local de assistente/base_conhecimento/planilha/temas_teste.csv | Filtra tema, status, fonte_url e data_da_fonte. | Responder somente com fonte verificada; A PREENCHER não é fato. |
| Ingestor → PDF/FAQ | Leitura local de assistente/base_conhecimento/pdf/ e faq/ | Extrai texto e metadados para indexação. | Trechos do RAG; marcadores pendentes nunca são resposta factual. |

### Exemplo: Site → Assistente

Requisição:

~~~json
{
  "mensagem": "O que posso perguntar sobre Maués?"
}
~~~

Resposta ilustrativa:

~~~json
{
  "texto": "Posso ajudar com localização, história, cultura, lendas, guaraná e outros temas de Maués. 😊",
  "fontes": [
    {
      "titulo": "FAQ de desenvolvimento",
      "origem_local": "assistente/base_conhecimento/faq/faq.md",
      "url_original": null,
      "data": null
    }
  ],
  "handoff": false
}
~~~

O exemplo usa o FAQ local sobre o escopo do projeto. data: null significa que a fonte ainda não tem data cadastrada; o sistema não deve inventá-la.

### Exemplo: Assistente → Ollama

Requisição planejada para POST /api/chat:

~~~json
{
  "model": "qwen3.5:2b",
  "messages": [
    {
      "role": "system",
      "content": "Siga assistente/instrucoes.md. Use somente o contexto recuperado."
    },
    {
      "role": "user",
      "content": "Pergunta: O que posso perguntar sobre Maués?\\nContexto local: FAQ de desenvolvimento: o escopo inclui temas sobre Maués."
    }
  ],
  "stream": false
}
~~~

Resposta simplificada do Ollama:

~~~json
{
  "model": "qwen3.5:2b",
  "message": {
    "role": "assistant",
    "content": "Posso ajudar com informações sobre Maués dentro dos temas previstos."
  },
  "done": true
}
~~~

### Exemplo: API simulada local

Requisição: GET http://127.0.0.1:8000/api/v1/temas

Resposta atual do mock:

~~~json
{
  "itens": [
    {"tema": "guarana", "status": "A PREENCHER", "fonte": null},
    {"tema": "festividades", "status": "A PREENCHER", "fonte": null},
    {"tema": "servicos_municipais", "status": "revisar fonte oficial", "fonte": null}
  ],
  "aviso": "Dados de demonstração. Não são informação municipal confirmada."
}
~~~

### Exemplo: consulta local e recuperação semântica

O endpoint de embeddings do Ollama recebe texto ou lista de textos e devolve vetores. Os números abaixo são um exemplo abreviado, não um vetor real completo:

~~~json
{"model":"nomic-embed-text-v2-moe","input":"Como posso saber sobre o guaraná de Maués?"}
~~~

~~~json
{"model":"nomic-embed-text-v2-moe","embeddings":[[0.12,-0.07,0.04]]}
~~~

O vetor está abreviado e os números são ilustrativos; não representam um vetor real completo nem devem ser usados em uma consulta.

Consulta interna planejada ao Chroma, sem endpoint HTTP próprio:

~~~json
{"pergunta":"Como posso saber sobre o guaraná de Maués?","quantidade":3}
~~~

~~~json
{
  "trechos": [
    {
      "texto": "A PREENCHER: não há conteúdo factual confirmado sobre este tema.",
      "titulo": "FAQ de desenvolvimento",
      "url": null,
      "data_da_fonte": null,
      "status": "pendente"
    }
  ]
}
~~~

Consulta direta planejada ao SQLite, sempre parametrizada e somente leitura. A integração é interna e não usa HTTP:

~~~sql
SELECT tema, resposta, fonte_url, data_da_fonte, status
FROM conteudos_teste
WHERE tema = ?
LIMIT 1;
~~~

Valor de exemplo: guarana. Enquanto status for pendente, a resposta será tratada como não confirmada.

Contrato interno ilustrativo do conector SQLite:

~~~json
{"tema":"guarana"}
~~~

~~~json
{
  "registro": {
    "tema": "guarana",
    "resposta": "A PREENCHER",
    "fonte_url": null,
    "data_da_fonte": null,
    "status": "pendente"
  }
}
~~~

Consulta direta ilustrativa à planilha CSV. O conector é leitura local, sem HTTP:

~~~json
{"tema":"guarana"}
~~~

~~~json
{
  "registro": {
    "tema": "guarana",
    "resposta": "A PREENCHER",
    "fonte_url": null,
    "data_da_fonte": null,
    "status": "pendente"
  }
}
~~~

Pedido interno de ingestão de PDF e FAQ, sem HTTP:

~~~json
[
  {"arquivo":"assistente/base_conhecimento/pdf/guia_de_uso_e_privacidade.pdf","tipo":"pdf"},
  {"arquivo":"assistente/base_conhecimento/faq/faq.md","tipo":"faq"}
]
~~~

Resposta interna de ingestão, não exibida como conteúdo factual:

~~~json
{
  "arquivo":"assistente/base_conhecimento/faq/faq.md",
  "status":"preparado_para_indexacao",
  "trechos_criados":null,
  "url_original":null,
  "data_de_importacao":null
}
~~~

O ingestor grava caminho e tipo da fonte, número do trecho, situação do conteúdo, situação de aprovação, URL, data da fonte e data de importação. Em 10/12/2026, o índice local foi recriado com Ollama: 11 arquivos lidos, 39 trechos indexados e oito fontes aprovadas com URL. O índice fica fora do Git e deve ser recriado após alterações nos arquivos locais; isso não atualiza automaticamente o conteúdo publicado pelas fontes.

O comando manual `python -m assistente.backend.coletar_fontes` busca somente URLs HTTPS de domínios institucionais permitidos no registro aprovado. Ele não envia perguntas, áudios, histórico ou outros dados do usuário. O coletor compara o SHA-256 recebido com `sha256_aprovado`; somente um conteúdo novo ou alterado gera cópia pendente. O texto extraído fica em `assistente/base_conhecimento/pendentes/`, pasta ignorada pelo Git e fora das pastas lidas pelo ingestor. Cada mudança exige revisão do autor; nenhuma fonte é aprovada ou indexada automaticamente. Depois da aprovação, o resumo deve ser parafraseado, manter URL e data da fonte, atualizar o hash aprovado, ser incluído nos arquivos ativos e só então reindexado.

## Plano B quando falhar

Como não existe atendente humano nem transferência automática, handoff significa mostrar os canais públicos de Maués definidos em 04_FLUXOS.MD.

| Falha | Tratamento | Fala do assistente |
|---|---|---|
| Ollama fora do ar | Verificar disponibilidade local uma vez. Não substituir por API de nuvem. Permitir nova tentativa; se continuar indisponível, oferecer canais públicos. | “Não consegui processar sua pergunta agora. Tente de novo daqui a pouco. Se precisar falar com um órgão municipal, posso mostrar os canais públicos. 😊” |
| Ollama lento ou timeout | Mostrar o indicador de espera. O cliente local encerra a chamada após 180 segundos; ao falhar, aplicar o fallback e oferecer nova tentativa e canais públicos. | “Ainda estou tentando preparar a resposta. Se demorar, tente novamente daqui a pouco. 😊” |
| Erro HTTP 4xx | Conferir endereço, formato, modelo e conteúdo obrigatório; não repetir sem corrigir a requisição. | “Não consegui enviar essa consulta no formato esperado. Revise a pergunta ou tente escrever de outro jeito. 😊” |
| Erro HTTP 5xx na integração de API | O conector de API tenta uma vez adicional após 500, 502, 503 ou 504. Se falhar novamente, informar indisponibilidade. O cliente Ollama não repete automaticamente. | “Tive um problema na fonte de dados e a nova tentativa não funcionou. Tente novamente mais tarde. 😊” |
| Erro HTTP 429 na integração de API | O conector da API espera o intervalo indicado, quando houver, e tenta uma vez adicional. O cliente Ollama não repete automaticamente. | “A fonte está recebendo muitas solicitações agora. Tente de novo daqui a pouco. 😊” |
| Erro HTTP 404 ou tema não encontrado | Conferir rota/tema; não converter ausência de registro em resposta. | “Não encontrei esse tema na base de demonstração. Quer perguntar sobre outro assunto de Maués? 😊” |
| Banco SQLite indisponível | Abortar consulta, registrar somente o tipo de erro e não gravar a pergunta. Conferir arquivo e permissões antes de tentar novamente. | “Não consegui consultar essa parte da base agora. Posso tentar outra fonte ou mostrar um canal público relacionado. 😊” |
| CSV indisponível ou inválido | Conferir caminho, cabeçalho e codificação; não usar conteúdo parcial como fato. | “A planilha de consulta não está disponível agora. Tente novamente mais tarde ou escolha outro tema. 😊” |
| PDF/FAQ ausente ou erro de leitura | Ignorar fonte com erro; se não restar contexto, recusar a resposta factual e oferecer canais públicos. | “Não consegui ler uma fonte necessária para confirmar isso. Não quero arriscar uma informação errada. Quer tentar outro tema? 😊” |
| Contexto recuperado insuficiente | Não chamar o LLM para completar lacunas. Dizer que não conseguiu confirmar e oferecer próximo passo/canal público. | “Não encontrei informação suficiente para confirmar isso. Posso mostrar os canais públicos de Maués para você consultar. 😊” |
| API externa indisponível | Nenhuma API externa está aprovada para receber perguntas. No teste, a rota mock é local; futura fonte externa deve falhar sem enviar dados do usuário. | “A fonte não está disponível agora. Não enviei sua pergunta para outro serviço. Tente novamente mais tarde. 😊” |
| Índice Chroma ausente ou incompatível | Não responder somente com o LLM. Informar que a base não está pronta e reconstruir o índice a partir de arquivos revisados. | “A base de consulta ainda não está pronta. Não consegui confirmar essa informação agora. 😊” |

O conector da API tenta uma vez adicional após HTTP 500, 502, 503, 504 ou 429. As chamadas da API usam timeout padrão de 5 segundos. O cliente Ollama faz uma chamada por solicitação e usa timeout padrão de 180 segundos. O chat limita a entrada a 2.000 caracteres. O endpoint de voz limita o arquivo a 15 MiB e o Whisper tem timeout padrão de 45 segundos; a interface encerra a gravação após 20 segundos. Esses valores foram verificados no código, mas ainda não foram medidos em computadores diferentes.

## Segurança e privacidade

- Mantenha API_EXTERNA_KEY e outras chaves somente em variáveis de ambiente. Não inclua chaves no código, em exemplos JSON ou no Git. O arquivo .env fica ignorado pelo .gitignore; use .env.example somente com nomes e valores ilustrativos.
- Abra o SQLite com permissão somente de leitura. Versione o seed SQL fictício e o script que recria o banco; o arquivo .db local é ignorado pelo Git.
- Use somente dados fictícios nos testes e exemplos. Confirme telefones e endereços municipais em fontes oficiais antes de exibi-los.
- Envie ao Ollama local somente a pergunta necessária, instruções e trechos necessários à resposta. Não encaminhe pergunta, áudio, histórico ou dados pessoais a serviços externos.
- Importe conteúdo público a partir de endereços aprovados e salve título, URL original e data de importação localmente. Não inclua perguntas ou histórico nessa importação.
- Faça a coleta de fontes somente por comando manual e apenas para URLs HTTPS cadastradas em domínios permitidos. Trate todo texto coletado como não confiável até a revisão e aprovação explícitas do autor.
- Não registre corpo das perguntas, conteúdo da conversa ou dados pessoais em logs. O contador temporário guarda somente a quantidade pelo período descrito em 02_REQUISITOS.MD.
- A administração local autentica com login e hash de senha no `.env`, sessão temporária `HttpOnly`/`SameSite=Strict`, bloqueio após tentativas inválidas e verificação de origem. Mantenha o servidor em `127.0.0.1`; rascunhos ficam pendentes até revisão e publicação explícita.
- O navegador mantém somente um identificador aleatório de sessão em `localStorage` para compartilhar o contador entre abas; o backend guarda em memória somente o contador e o estado mínimo da conversa. Uma reinicialização do backend apaga esses dados temporários e reinicia o limite antes de quatro horas; persistência após reinicialização exigiria nova decisão de privacidade.
- Limite a pergunta a 2.000 caracteres, a gravação feita pela interface a 20 segundos e o arquivo enviado ao endpoint a 15 MiB. O arquivo WAV é temporário e o processo local o remove ao terminar.
- Na demonstração, mantenha site, FastAPI, Ollama, banco, arquivos e índice no mesmo computador. Não exponha Ollama ou FastAPI à Internet.

## Status da implementação

| Integração | Status | Observação |
|---|---|---|
| Site → Assistente /chat | Testada | Interface responsiva e endpoint FastAPI conectados; contrato e fluxo de ajuda verificados com cliente ASGI e dados fictícios. O navegador e a conversa completa com modelo ainda precisam de teste manual. |
| Microfone local → Assistente /transcribe → Whisper.cpp | Testada | Whisper.cpp v1.9.6 e modelo multilíngue base instalados localmente. Endpoint testado com fala sintética; permissão de microfone e fala real em português ainda precisam de teste manual. |
| Resposta do assistente → voz pt-BR local do navegador | Implementada, validação manual pendente | Web Speech API seleciona somente voz marcada como local e pt-BR; animação acompanha fala. Se não houver voz compatível, mantém texto e informa indisponibilidade. O navegador isolado de teste não alcançou o servidor local, então a voz e a animação não foram verificadas visualmente. |
| Assistente → Ollama /api/chat | Testada localmente | `qwen3.5:2b` e `qwen3.5:0.8b` foram comparados localmente; perguntas e respostas não foram gravadas em arquivo. Os resultados medidos estão em `assistente/testes/medir_desempenho_local.py` e nesta documentação. |
| Ingestão → Ollama /api/embed | Testada antes da atualização da base | O modelo `nomic-embed-text-v2-moe` criou embeddings para 39 trechos de 11 arquivos. A planilha CNES com 67 registros foi acrescentada em 15/12/2026, mas ainda não foi indexada porque o serviço Ollama estava indisponível nesta execução. |
| RAG → Chroma | Índice pendente de atualização | A coleção local anterior foi refeita em 10/12/2026 e recuperou metadados de fonte em 20/20 respostas na bateria registrada. Ela ainda não inclui a nova planilha CNES; depois de iniciar o Ollama, execute `python -m assistente.backend.ingest_rag`. |
| Roteador → SQLite | Testada | Conector de somente leitura verificado com registro fictício. |
| Roteador → API mock | Testada | Rota local e conector verificados; testes cobrem sucesso, 404 e 5xx com respostas simuladas. |
| Roteador → CSV | Testada | Conector verificado com dados fictícios. |
| Administrador local → catálogo SQLite | Implementada; configuração/uso pendentes | O painel guarda novos registros como pendentes, exige uma fonte HTTPS e confirmação do administrador para publicar. A configuração do hash local e a validação prática ainda não foram feitas nesta revisão. |
| Ingestor → PDF | Testada | Extração de texto verificada no PDF de demonstração; teste de recuperação usa conteúdo fictício. |
| Ingestor → FAQ | Testada | Leitura e recuperação verificadas com FAQ fictícia. |
| Suíte automatizada | Testada antes das mudanças atuais de teclado e administração | A execução mais recente registrada em [09_TESTES.MD](09_TESTES.MD) teve 40 testes aprovados em 3,72 s. Ainda não foi repetida após as mudanças atuais. A regressão real dos 15 casos teve 9 aprovados e 6 falhas; ver [09_TESTES.MD](09_TESTES.MD). |
| Conteúdo de fontes públicas oficiais | Curado, aprovado e indexado | Oito recortes locais com URLs oficiais e data/ano de referência. A cópia não é busca em tempo real. Empresas e perfis sociais continuam sem diretório validado. |
| Regressão conversacional | Executada em 14/12/2026 | 15 casos reais no backend local: 9 passaram e 6 falharam. Detalhes e respostas em [09_TESTES.MD](09_TESTES.MD). |
| Coletor de atualizações públicas | Implementado; revisão manual | Executado em 10/12/2026. Seis fontes foram extraídas e os dados A–F foram aprovados, resumidos e incorporados à base; duas páginas do IBGE responderam HTTP 403. O índice foi reconstruído com 39 trechos. As cópias brutas permanecem em pasta local ignorada e nunca são lidas pelo RAG. |
| Desempenho RAG + LLM | Medido; meta não atingida | Com `qwen3.5:2b` e respostas diretas locais para três perguntas exatas, média 5,59 s, P90 10,62 s e 8/20 até 5 s; 20/20 respostas trouxeram metadados de fontes. O cronômetro termina na resposta do backend, sem medir o início do áudio. A revisão manual da última rodada marcou 10/10 respostas corretas. |
| Teste de usabilidade com participantes | Pendente | O roteiro anônimo está pronto; ainda é necessário aplicar com cinco pessoas reais e registrar resultados sem identificá-las. |
| API externa ou sistema municipal real | Planejada | Nenhum serviço real está conectado. Depende de autorização, acesso e nova revisão de privacidade. |

Estado atualizado em 14/12/2026. Nenhuma integração está em produção. A validação manual de microfone, voz de saída, animação e a meta de latência falada continuam pendentes; a regressão conversacional revelou seis falhas. O teste com participantes ainda não ocorreu.
