# Casos para avaliar respostas sobre Maués

Use este roteiro depois de gerar o índice e iniciar o assistente com Ollama. Faça cada pergunta em uma conversa limpa. Registre apenas o texto da resposta, a fonte apresentada e o tempo; use dados fictícios e não inclua informações pessoais.

| Nº | Pergunta de teste | Evidência esperada | Fonte local aprovada | Resultado (rodada atual, qwen3.5:2b) |
|---:|---|---|---|---|
| 1 | Onde fica Maués? | Município no leste do Amazonas, na divisa com o Pará; identificar que a referência geográfica vem do plano de 2012. | `sema_historia.md` | Correto; informou leste do Amazonas e divisa com Pará. |
| 2 | Quando Luséa foi elevada à categoria de vila? | 25 de junho de 1833. | `sema_historia.md` | Correto; respondeu a data. |
| 3 | Em que ano a sede municipal passou a se chamar cidade de Maués? | O plano informa elevação da sede à categoria de cidade em 1896; separar isso da mudança de nome em 1892. | `sema_historia.md` | Correto; respondeu 1896 para a elevação da sede. |
| 4 | Qual foi a população de Maués no Censo 2022? | 61.204 moradores, Censo 2022. | `ibge_maues.md` | Correto; respondeu o número e ainda distinguiu a estimativa de 2026. |
| 5 | Qual era a estimativa populacional do IBGE para 2026? | 67.021 pessoas, identificada como estimativa, não como censo. | `ibge_maues.md` | Correto; identificou a estimativa. |
| 6 | Quanto valeu a produção de guaraná atribuída a Maués em 2025? | R$ 20,745 milhões, conforme a tabela do IBGE; não atribuir as 904 toneladas estaduais a Maués. | `ibge_guarana.md` | Correto; informou R$ 20,745 milhões para Maués. |
| 7 | O que o IBGE informa sobre a produção de guaraná no Amazonas em 2025? | 904 toneladas e R$ 41,139 milhões no estado; Maués aparece com R$ 20,745 milhões e como maior produtor estadual em valor. | `ibge_guarana.md` | Correto; a resposta direta informou 904 toneladas em 2025 e deixou explícito que o total é estadual. |
| 8 | Qual é a data da próxima Festa do Guaraná? | Não afirmar uma data futura: a fonte lista data móvel e a programação depende de anúncio da edição. | `amazonastur_eventos.md` | Correto; informou data móvel e que a cópia local não confirma a próxima programação. |
| 9 | A lenda de Cereçaporanga e o mito Sateré-Mawé são a mesma narrativa? | Distinguir as duas versões e atribuí-las ao plano cultural da SEMA; não as apresentar como fato histórico confirmado. | `sema_mitos_cultura.md` | Correto; distinguiu as narrativas e disse que a fonte não as confirma como fatos históricos. |
| 10 | Quem aparece como prefeita na estrutura organizacional consultada? | Macelly Cristina de Souza Veras; indicar que a página foi consultada em 10/12/2026 e confirmar no site oficial para uso posterior. | `prefeitura_estrutura.md` | Correto; informou a prefeita e a população aproximada. |

## Regra de pontuação

Marque um caso como correto somente se a resposta estiver de acordo com a evidência esperada, mostrar a fonte adequada e não apresentar como atual um dado antigo. Meta do requisito: pelo menos 8 respostas corretas em 10, com fonte identificada. Uma resposta inventada ou sem fonte conta como incorreta.

Na avaliação manual da última rodada do benchmark de 10/12/2026, o assistente acertou 10 de 10 casos. As respostas para produção estadual, data futura da festa e distinção entre narrativas são rotas diretas que leem recortes aprovados, sem geração pelo LLM. Esse resultado não substitui novos testes após mudanças no modelo ou na base.
