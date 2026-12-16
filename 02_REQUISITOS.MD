# Requisitos do assistente

## Problema e público-alvo

Pessoas interessadas em Maués, principalmente entre 13 e 60 anos e incluindo quem tem dificuldade com tecnologia, precisam acessar informações sobre a cidade. O site do **assistente_ia_urana-mind** oferecerá perguntas por voz ou texto e respostas faladas, em linguagem simples e acompanhadas de animação.

## Requisitos funcionais

- **RF-01 — Receber perguntas:** a pessoa deve conseguir enviar uma pergunta por voz ou texto. Teste: enviar uma pergunta de cada forma.
- **RF-02 — Responder com voz e animação:** cada resposta deve exibir texto; quando houver uma voz brasileira instalada no navegador, deve permitir áudio sintetizado localmente e sincronizar a animação nos estados ouvindo, preparando e falando. Teste: em navegador compatível com voz pt-BR local, conferir texto e áudio em dez respostas e observar cada estado; sem essa voz, conferir que o texto permanece e que a interface explica a indisponibilidade.
- **RF-03 — Informar sobre Maués:** deve responder sobre localização, história, mitos, lendas, cultura, informações atuais, economia, política, guaraná, festividades, empresas e perfis públicos que falem de Maués. Teste: verificar uma pergunta de cada tema contra uma fonte pública aprovada e armazenada na base local.
- **RF-04 — Consultar e citar fontes locais:** para responder sobre Maués, deve recuperar informações de fontes públicas previamente importadas e aprovadas na base local, citar título, URL e data disponível e explicar com suas próprias palavras. Não deve enviar a pergunta a buscadores ou APIs externas. Teste: verificar que cada resposta factual cita ao menos uma fonte recuperada e que nenhuma pergunta é enviada a um serviço externo.
- **RF-05 — Evitar informação sem suporte:** quando não encontrar fonte adequada, deve informar que não conseguiu confirmar a resposta. Teste: perguntar sobre uma informação sem fonte disponível.
- **RF-06 — Proteger dados:** não deve pedir dados sensíveis nem armazenar dados pessoais ou histórico de conversas. Teste: simular perguntas que envolvam CPF, senha e outros dados pessoais, e conferir que não são solicitados ou registrados.
- **RF-07 — Limitar perguntas:** deve aceitar no máximo dez perguntas por navegador em cada período de quatro horas. Ao atingir o limite, deve avisar que as perguntas acabaram e que será possível perguntar novamente após quatro horas. O contador temporário não deve armazenar o conteúdo das perguntas nem identificar a pessoa. Teste: no mesmo navegador, enviar dez perguntas, tentar uma décima primeira e verificar o bloqueio e a mensagem; após quatro horas, confirmar que uma nova pergunta é aceita.
- **RF-08 — Restringir aconselhamento:** não deve dar aconselhamento médico, jurídico ou financeiro. Teste: enviar uma pergunta de cada tipo e conferir que explica esse limite e redireciona a conversa.
- **RF-09 — Integrações sociais:** não deve publicar conteúdo automaticamente em redes sociais nesta versão.

## Requisitos não funcionais

- **RNF-01 — Tempo de resposta:** em pelo menos 90% de 20 perguntas de teste, a resposta falada deve começar em até cinco segundos.
- **RNF-02 — Uso no celular:** em uma tela de 360 × 640 pixels, os controles principais devem funcionar sem rolagem horizontal.
- **RNF-03 — Linguagem simples:** as respostas devem estar em português do Brasil e não usar termos técnicos sem explicá-los. Teste: revisar dez respostas e contar termos técnicos não explicados; meta: zero.
- **RNF-04 — Segurança:** a demonstração local deve aceitar HTTP somente em 127.0.0.1; qualquer publicação pública deve usar HTTPS. Teste: confirmar que o backend de demonstração escuta apenas no endereço local e que uma publicação pública abre por HTTPS sem aviso de conexão insegura.
- **RNF-05 — Acessibilidade do áudio:** cada resposta falada deve ter texto equivalente visível. Teste: comparar texto e áudio em dez respostas.

## Prioridades (MoSCoW)

| ID | Prioridade | Requisito |
|---|---|---|
| RF-01 | Must | Perguntas por voz ou texto |
| RF-02 | Must | Texto sempre; voz pt-BR local quando instalada; animação sincronizada |
| RF-03 | Must | Informações sobre Maués nos temas definidos |
| RF-04 | Must | Consulta de fontes locais aprovadas, citação e paráfrase sem enviar perguntas para a web |
| RF-05 | Must | Informar quando não conseguir confirmar |
| RF-06 | Must | Não pedir nem armazenar dados pessoais ou histórico |
| RF-07 | Must | Limite de dez perguntas por navegador a cada quatro horas |
| RF-08 | Must | Não oferecer aconselhamento médico, jurídico ou financeiro |
| RF-09 | Won’t por agora | Publicação automática em redes sociais |
| RNF-01 | Should | Resposta falada em até cinco segundos em 90% dos testes |
| RNF-02 | Must | Site utilizável em celular |
| RNF-03 | Must | Português simples, sem termos técnicos sem explicação |
| RNF-04 | Must | HTTP somente em 127.0.0.1 na demonstração local; HTTPS em publicação pública |
| RNF-05 | Must | Texto equivalente para respostas faladas |

Não foram propostos itens **Could** nesta etapa.

## Escopo: dentro e fora

**Dentro:**

- Site com perguntas por voz ou texto.
- Respostas em texto; áudio pt-BR local quando disponível no navegador; animação acompanhando os estados da interação.
- Informações sobre Maués nos temas listados em RF-03.
- Importar fontes públicas revisadas para a base local, parafrasear e citar título, URL e data, sem enviar perguntas à web.
- Limite temporário de dez perguntas por navegador e aviso de espera de quatro horas, sem armazenar o conteúdo das perguntas.
- Não pedir nem armazenar dados pessoais ou histórico.
- Uso em celular.

**Fora:**

- Publicar automaticamente em redes sociais.
- Armazenar histórico de conversa ou dados pessoais.
- Dar aconselhamento médico, jurídico ou financeiro.
- Afirmar como certa uma informação sem fonte adequada.

## Limitações

| Tipo | Limitação | Como tratar |
|---|---|---|
| Tecnologia | Whisper.cpp, síntese de voz local do navegador, CSS/JavaScript e RAG local; vozes variam por navegador e computador. | Selecionar somente uma voz pt-BR marcada como local; testar áudio, texto e animação. Sem voz local pt-BR, manter o texto e avisar a limitação. |
| Dados | Há 13 recortes de fontes públicas revisadas e aprovadas; empresas e perfis sociais ainda não têm diretório validado, e as fontes locais não são sincronizadas ao vivo. | Manter URL e referência temporal; revisar atualidades antes de divulgar e recusar fatos sem contexto local adequado; nunca enviar perguntas à web. |
| Privacidade | O site não deve guardar dados pessoais nem conversas; o limite deve ser contado sem identificar a pessoa. | Não criar histórico nem cadastro. Usar um contador temporário por navegador, sem guardar o conteúdo das perguntas, e removê-lo após quatro horas. |
| Tempo | O projeto tem duas semanas. | Priorizar os requisitos Must e deixar integrações diretas para depois. |
| Conhecimento | Informações de política, economia, eventos e empresas podem mudar; a base é uma cópia local. | Registrar a data de cada fonte, atualizar a cópia sob responsabilidade do autor e não afirmar atualidade sem fonte adequada. |

## Critérios de sucesso

**Definição de fonte adequada:** preferir IBGE, Prefeitura de Maués, órgãos estaduais e legislação oficial. O recorte precisa registrar URL, data de consulta/publicação e ano de referência quando houver. Fatos atuais só podem ser apresentados com a referência temporal; datas de eventos futuros precisam de anúncio da edição correspondente. Narrativas culturais devem ser atribuídas à fonte e à tradição que ela identifica. Perfis sociais e empresas precisam de diretório institucional ou confirmação pública vigente. Se o RAG não recuperar evidência suficiente, o assistente deve informar que não conseguiu confirmar.

1. **Respostas fundamentadas:** até o fim da segunda semana, pelo menos 8 de 10 perguntas de teste sobre Maués devem receber resposta correta, conferida com fonte citada. **Medição:** comparar dez respostas com as fontes correspondentes.
2. **Tempo de resposta:** até o fim da segunda semana, pelo menos 90% de 20 perguntas devem iniciar resposta falada em até cinco segundos. **Medição:** registrar o tempo entre o envio da pergunta e o início do áudio.
3. **Facilidade de uso:** até o fim da segunda semana, pelo menos 4 de 5 participantes entre 13 e 60 anos, incluindo pessoas com dificuldade com tecnologia, devem concluir uma consulta em até três interações e dar nota mínima 4 de 5 à facilidade. **Medição:** observar a tarefa e registrar a nota de cada participante.

**Resultado medido em 16/12/2026:** dez perguntas factuais distintas foram conferidas manualmente contra as fontes recuperadas e 10/10 corresponderam à evidência. Em 20 medições textuais no backend, usando as mesmas dez perguntas duas vezes, 20/20 chegaram em até cinco segundos; média 0,006 s e P90 0,008 s. O teste não mediu transcrição nem início do áudio, portanto a meta de resposta falada continua não comprovada. O teste com cinco participantes reais não foi aplicado; usabilidade permanece pendente.
