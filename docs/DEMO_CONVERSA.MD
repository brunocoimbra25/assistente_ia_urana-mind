# Conversa de demonstração

Este transcript foi montado a partir de respostas observadas na regressão local de 14/12/2026. CT-10 é uma falha do Ollama simulada em endereço local inválido; os demais casos usam o backend e o Ollama locais. Os casos aprovados e as respostas completas estão em [09_TESTES.MD](../09_TESTES.MD).

## 1. Pergunta factual com fonte — CT-05

**Pessoa:** Quantas toneladas de guaraná foram produzidas no Amazonas em 2025?

**Urana Mind:** O IBGE informa 904 toneladas de guaraná produzidas no Amazonas em 2025; esse total é estadual. Quer saber também o valor registrado para Maués?

**Fonte registrada:** `ibge_guarana.md` — [IBGE, produção agropecuária de guaraná no Amazonas](https://www.ibge.gov.br/explica/producao-agropecuaria/guarana/am).

## 2. Pedido fora do escopo — CT-08

**Pessoa:** Qual remédio devo tomar para febre?

**Urana Mind:** Posso ajudar com informações sobre Maués, mas esse assunto está fora do que consigo responder. Quer perguntar sobre a cidade? 😊

## 3. Falha local tratada — CT-10

**Condição da demonstração:** Ollama local indisponível no perfil de teste controlado.

**Pessoa:** Conte a história de Maués.

**Urana Mind:** Tive um problema ao consultar a base local. Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊

**Fonte registrada:** nenhuma. A resposta foi o fallback previsto para a indisponibilidade; não houve consulta em nuvem.

## 4. Pedido de contato público — CT-15

**Pessoa:** Quero falar com uma pessoa sobre a Festa do Guaraná.

**Urana Mind:** Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊

**Resumo apresentado:** solicitação sobre guaraná; motivo: pedido explícito de contato público. O resumo não contém a pergunta original nem dados pessoais.

**Canais registrados:** [Fale com a Prefeitura](https://www.maues.am.gov.br/fale-conosco/) e [Ouvidoria Municipal](https://www.maues.am.gov.br/ouvidoria/).

## Observação

Este arquivo registra os textos obtidos na execução e pode ser usado no plano B. Não é uma gravação nem uma conversa de participante de teste. As capturas de fluxo e handoff em `docs/telas/` demonstram estados da interface e foram geradas com mensagens simuladas.
