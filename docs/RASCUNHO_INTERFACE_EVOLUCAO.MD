# Evolução da interface e do catálogo local

## Objetivo

Evoluir a conversa atual para um portal responsivo sobre Maués. A imagem enviada orienta a composição visual; as informações ilustradas nela não são tratadas como dados verificados.

## Estrutura visual proposta

### Computador

- Barra lateral fixa à esquerda com a marca Urana Mind, avatar de sol, rio e folhas, e acesso às áreas do portal.
- Área principal com título da seção atual, busca simples e conteúdo em cartões.
- Na página inicial, cartão de boas-vindas e conversa com a IA; sugestões de assuntos ficam abaixo da mensagem inicial.
- Rodapé discreto com “Maués – Amazonas” e aviso de que as informações são apresentadas com fontes verificadas.

### Celular

- Cabeçalho compacto com marca, avatar e botão de menu.
- O menu abre uma lista vertical com as sete áreas; não comprime sete itens numa barra inferior.
- Campo de pergunta acessível na área Assistente IA, sem cobrir as mensagens quando o teclado do celular aparece.
- Cartões e resultados ocupam uma coluna, com botões grandes e textos legíveis.

## Navegação proposta

1. **Início** — atalhos para as áreas e para a conversa.
2. **Assistente IA** — conversa sobre Maués; campo de texto e voz, fontes citadas e aviso de IA.
3. **Conheça Maués** — busca em pontos turísticos, praias, comunidades, atrações e passeios verificados.
4. **Alimentação** e **Comércio** — busca e filtros; sem listagens até haver itens confirmados.
5. **Saúde** e **Serviços públicos** — registros de fontes oficiais com campos confirmados.
6. **Mapa de Maués** — sem marcadores até confirmar coordenadas.
7. **Eventos** e **Sobre Maués** — edições históricas e fatos com fonte e ano de referência.

## Identidade visual proposta

A imagem sugere uma paleta azul e amarela, diferente dos verdes aprovados para a interface atual em `08_INTERFACE.MD`. Para esta revisão, proponho:

- Azul escuro: `#0B3978` para navegação e rodapé.
- Azul principal: `#1267C5` para ações e seleção.
- Azul claro: `#42B6E8` para elementos de água e destaque secundário.
- Amarelo solar: `#F5B51B` para o sol e pequenos destaques.
- Fundo: `#F3F7FC`; cartões: `#FFFFFF`.
- Avatar: manter sol, rio e folhas; refinar contorno, proporção e acabamento sem trocar o conceito aprovado.

Os códigos foram aprovados para esta evolução e aplicados no frontend. A verificação por script identificou textos auxiliares abaixo do limite; o contraste do banner e do placeholder foi ajustado. Os pares principais passam a razão de 4,5:1; detalhes em estados de foco e erro ainda precisam de inspeção manual.

## Conteúdo e estados sem dados

- Não copiar para a base os nomes de lugares, atrações, serviços ou estabelecimentos que aparecem apenas no mockup.
- As páginas de catálogo consultam uma API FastAPI local e exibem cartões somente para itens confirmados, com fonte e data de consulta.
- Alimentação e comércio mostram estado sem resultados enquanto os registros recebidos no briefing não tiverem confirmação independente.
- Cada item futuro deve guardar fonte, data de verificação e os campos confirmados. Campos sem confirmação ficam ausentes, sem completar por suposição.
- O mapa começa sem marcadores até que as coordenadas sejam verificadas.

## Estrutura de dados e governança

O esquema local mantém categorias, fontes, estabelecimentos, locais turísticos, serviços públicos, eventos, fatos e histórico de atualização. A API é somente leitura e não expõe itens pendentes. Não há painel administrativo, dados são atualizados pelo autor após conferência da fonte. O mapa continua sem camada geográfica porque não há coordenadas verificadas.

## Estado

A disposição geral, a paleta azul e o avatar foram aprovados. As páginas, busca, filtros e integração com o catálogo local foram implementados. A quantidade de conteúdo varia por área e há diretórios vazios enquanto faltarem fontes verificadas. Mapa com marcadores, painel administrativo e conexão do catálogo ao RAG permanecem pendentes.
