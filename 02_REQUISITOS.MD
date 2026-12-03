# 02 — Requisitos

Requisitos iniciais derivados da hipótese de problema descrita em [01_PROBLEMA.MD](01_PROBLEMA.MD). Eles precisam ser priorizados e validados antes de definir uma versão de entrega.

## Requisitos funcionais

- **RF-01 — Receber solicitações:** o sistema deve permitir que a pessoa envie uma pergunta ou instrução em linguagem natural.
- **RF-02 — Produzir respostas:** o sistema deve apresentar uma resposta relacionada à solicitação e indicar quando não tiver informação suficiente para responder.
- **RF-03 — Organizar conteúdo:** o sistema deve ajudar a resumir e estruturar informações fornecidas pela pessoa.
- **RF-04 — Preservar contexto:** durante uma interação, o sistema deve usar o contexto relevante que a pessoa forneceu para responder de forma coerente.
- **RF-05 — Informar limitações:** quando uma resposta depender de suposições, estiver incompleta ou não puder ser verificada, o sistema deve deixar isso claro.

> A conexão com serviços externos, memória entre sessões, pesquisa na web e execução de ações não está definida neste escopo inicial.

## Requisitos não funcionais

- **RNF-01 — Privacidade:** o sistema deve explicar quais dados são coletados e como são usados; o tratamento deve seguir as regras aplicáveis e as escolhas da pessoa.
- **RNF-02 — Segurança:** dados e credenciais devem ser protegidos contra acesso não autorizado.
- **RNF-03 — Usabilidade:** a interface deve ser compreensível para pessoas sem conhecimento técnico e oferecer orientação clara quando houver erro.
- **RNF-04 — Acessibilidade:** a experiência deve considerar navegação por teclado, legibilidade e tecnologias assistivas.
- **RNF-05 — Desempenho:** o tempo de resposta deve ser acompanhado e mantido dentro de uma meta a definir durante o desenho da solução.
- **RNF-06 — Confiabilidade:** falhas e indisponibilidade devem ser comunicadas sem apresentar conteúdo gerado como informação confirmada.

## Critérios iniciais de aceitação

- A pessoa consegue enviar uma solicitação e identificar a resposta correspondente.
- Quando faltar contexto, a resposta pede esclarecimento ou explicita a incerteza.
- Um resumo mantém os pontos principais do conteúdo fornecido sem acrescentar fatos sem suporte.
- A interface informa claramente quando ocorre uma falha.
- O uso e a retenção de dados estão documentados antes de disponibilizar o produto a usuários.

## Fora do escopo definido até agora

Ainda não foram definidos: plataforma, provedores de IA, integrações, autenticação, persistência de conversas, perfil de usuário, idiomas além do português, metas quantitativas de desempenho ou funcionalidades comerciais.
