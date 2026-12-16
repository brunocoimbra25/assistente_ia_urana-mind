# Interface e jornada

## Identidade do assistente

- **Nome exibido:** Urana Mind. **Nome do projeto:** assistente_ia_urana-mind.
- **Avatar:** manter o desenho atual com sol, rio e folhas; refinar proporções e acabamento visual sem trocar o personagem aprovado.
- **Cores da interface atualizada:** azul escuro `#0B3978`; azul principal `#1267C5`; azul claro `#42B6E8`; amarelo solar `#F5B51B`; fundo `#F3F7FC`; cartões brancos. A paleta azul foi aprovada para esta evolução. O avatar mantém sol, rio e folhas.
- **Fonte:** Manrope em títulos e DM Sans no corpo, com fallback sans-serif. Essas famílias já estão declaradas no CSS; a disponibilidade das fontes em cada aparelho precisa ser verificada.
- **Tom de voz:** acolhedor, curioso e paciente; casual, respeitoso, divertido e entusiasmado. Português do Brasil, palavras simples, frases curtas e emojis moderados, conforme `03_PERSONA.MD`.
- **Interação:** botões de resposta rápida e texto livre. Os botões ajudam em intents previsíveis; o campo livre atende perguntas abertas pelo fluxo híbrido de `06_TECNOLOGIA.MD`. A entrada por voz permanece disponível quando o navegador permite.
- **Texto e voz:** toda resposta fica visível por escrito. A pessoa pode ouvir uma resposta pelo botão “Ouvir resposta” ou ativar/desativar a leitura automática local; a voz não substitui o texto.
- **Teclado:** Enter envia a pergunta; Shift+Enter insere uma quebra de linha no campo multilinha.
- **Administração:** a aba não aparece antes da autenticação. A rota local `/#admin` mostra o login; após autenticar, aparecem formulário de rascunhos, lista de pendências, confirmação explícita antes de publicar e botão de saída.

## Mapa da jornada

As possíveis sensações abaixo são hipóteses de design, não resultados de pesquisa. Devem ser conferidas no teste de usabilidade.

| Etapa | O que o usuário faz | O que sente | Oportunidade |
|---|---|---|---|
| Descobre | Abre o site e vê a apresentação de Urana Mind, o avatar e exemplos de temas sobre Maués. | Pode sentir curiosidade ou dúvida sobre como começar, especialmente se tiver pouca familiaridade com tecnologia. | Apresentar a assistente como IA, explicar seu objetivo e mostrar 3 a 5 opções clicáveis junto do campo livre. |
| Pede ajuda | Escolhe um botão ou pergunta por texto/voz sobre Maués. | Pode ter receio de formular a pergunta ou de não ser entendido. | Aceitar texto e voz, exibir instruções simples e permitir reformular sem perder a conversa. |
| Resolve | Aguarda a consulta à base local, lê a resposta e abre as fontes quando quiser. | Pode sentir espera; precisa saber se a consulta está em andamento e de onde veio a informação. | Mostrar “Consultando as fontes locais…”, manter resposta em texto, citar a fonte e oferecer um próximo tema. |
| Transfere | Pede ajuda de uma pessoa ou chega à terceira falha consecutiva. | Pode esperar uma transferência que o sistema não oferece. | Explicar com clareza que não há transferência automática e mostrar formulário da Prefeitura, Ouvidoria e estrutura organizacional oficial. |

## Telas e link do protótipo

O protótipo funcional está em `assistente/frontend/`; não há link do Figma. A navegação inclui Início, Assistente IA, Conheça Maués, Alimentação, Comércio, Saúde, Serviços públicos, Mapa de Maués, Eventos, Lendas e narrativas e Sobre Maués. A área de lendas apresenta resumos atribuídos às fontes, separa versões e identifica títulos cujo enredo completo não foi localizado. Os diretórios consultam a API local e mostram fonte/data; registros pendentes não são exibidos. Alimentação e comércio ainda não têm listagens confirmadas. As capturas existentes em `docs/telas/` mostram o fluxo da assistente; as mensagens de conversa e handoff são simuladas, não respostas reais do Ollama nem novos dados municipais.

Na área Mapa de Maués há somente um link externo para a GreatSpaces. O link abre após clique, em outra aba, com `noopener`, `noreferrer` e sem referrer. O site não incorpora, consulta, copia nem salva dados da GreatSpaces; o acesso exige internet e pode pedir login. O serviço externo pode receber dados técnicos da visita ao ser aberto.

| Tela | Elementos previstos | Captura prevista |
|---|---|---|
| Boas-vindas | Cabeçalho com nome e avatar; apresentação da IA e seus limites; 4 respostas rápidas; campo de texto e botão de voz; menu fixo com “Início” e “Falar com uma pessoa”. | [docs/telas/01-boas-vindas.png](docs/telas/01-boas-vindas.png). |
| Fluxo principal | Balões identificados como “Urana Mind · IA” e “Você”; resposta simulada com referência ao escopo; botão “Não era isso?” e menu fixo. O indicador “Consultando as fontes locais…” aparece enquanto uma consulta real está em andamento. | [docs/telas/02-fluxo-principal.png](docs/telas/02-fluxo-principal.png). |
| Erro com handoff | Pedido explícito de atendimento; mensagem que explica que não há transferência automática; próximos passos com canais públicos e menu fixo. | [docs/telas/03-erro-handoff.png](docs/telas/03-erro-handoff.png). |
| Diretórios e mapa | Navegação para as áreas, busca e filtros; fichas somente com fonte validada; o mapa não mostra marcadores sem coordenadas confirmadas. | Capturas da interface atual pendentes. |
| Administração local | Rota de login não listada na navegação; após login, formulário de rascunho, lista de pendências, confirmação antes de publicar e saída. | Captura não criada. |
| Portal, busca e dados locais | Página inicial com atalhos; filtro de texto/categoria; cartões com fonte e data; páginas Eventos e Sobre Maués; estados vazios de catálogo sem fatos confirmados. | Capturas da interface atual pendentes. |

**Verificação no navegador em 16/12/2026:** o site local abriu no Chrome; uma pergunta textual sobre a localização de Maués recebeu resposta com fonte. A leitura por voz foi acionada, mas o navegador informou que não havia voz local pt-BR; o texto continuou visível. As capturas disponíveis são as três listadas acima, não capturas novas de todas as áreas do portal.

## Mensagens principais

**Boas-vindas:**

> Oi! Eu sou o Urana Mind, uma IA para ajudar você a conhecer Maués. 😊
>
> Respondo com base nas fontes locais. Se não conseguir confirmar uma informação, aviso. Não dou orientações médicas, jurídicas ou financeiras. Você pode fazer até dez perguntas a cada quatro horas.
>
> Escolha um tema ou escreva sua pergunta. Também dá para perguntar por voz.

**Respostas rápidas:** “Guaraná de Maués”, “História da cidade”, “Cultura e lendas” e “Festividades”. São sugestões; o campo de texto continua disponível para outros temas.

| Em vez de… | Prefira… |
|---|---|
| “Não entendi.” | “Não consegui entender sua pergunta. Você pode dizer de outro jeito ou escrever aqui?” |
| “Não era isso.” | “Sem problema! Escolha o assunto certo ou escreva o que você queria saber. 😊” |
| “Entrada inválida.” | “Não recebi uma pergunta completa. Pode falar de novo ou digitar? 😊” |
| “Aguarde.” — consulta lenta | “A consulta local está demorando. Você pode aguardar ou tentar de novo em instantes. Sua pergunta não foi enviada à internet. 😊” |
| “Erro.” — serviço local fora do ar | “Tive um problema ao consultar a base local. Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊” |
| “Não posso ajudar.” — fora do escopo | “Posso ajudar com informações sobre Maués, mas esse assunto está fora do que consigo responder. Quer perguntar sobre a cidade? 😊” |
| “Transferindo para atendente.” — handoff | “Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria Municipal. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊” |

No handoff, mostrar links para o [formulário da Prefeitura](https://www.maues.am.gov.br/fale-conosco/), a [Ouvidoria Municipal](https://www.maues.am.gov.br/ouvidoria/) e a [estrutura organizacional](https://www.maues.am.gov.br/estrutura/), conforme `04_FLUXOS.MD`.

## Checklist de acessibilidade

Status após a implementação. Itens sem teste manual ou medição permanecem “a verificar”.

| Item | Status | Observação |
|---|---|---|
| Leitor de tela | a verificar | Há `aria-live` na conversa e rótulos em controles; falta testar anúncios, ordem e navegação com leitor de tela. |
| Teclado e foco visível | a verificar | O código prevê Enter para enviar e Shift+Enter para nova linha; a navegação completa e o foco visível em todos os estados não foram confirmados manualmente. |
| Tempo para ler e responder | atende | As mensagens permanecem na conversa; após 5 segundos aparece uma orientação para aguardar ou tentar de novo. O limite é informado na abertura e no contador. |
| Alternativas em texto para voz | atende | A resposta aparece em texto; a leitura por voz é complementar. A voz local depende do navegador. |
| Zoom em 200% e fonte maior | a verificar | Há regras responsivas, mas falta validar o layout ampliado sem perda de controles ou rolagem horizontal. |
| Contraste mínimo de 4,5:1 no texto comum | atende | Razões calculadas por `python assistente/testes/verificar_contraste.py`: texto escuro/fundo 11,63:1; branco/azul principal 5,57:1; texto do balão 10,13:1; links de fontes 8,19:1; texto auxiliar do banner 4,88:1; placeholder 5,10:1. O amarelo do título e os tons do banner foram ajustados para passar. |
| Não depender apenas da cor | atende | A interface identifica “Urana Mind · IA” e “Você” por texto e usa posição diferente nos balões. |
| Rótulos e alvos de toque | atende | Campo de pergunta e botões têm rótulos; controles de voz/envio, sugestões, correção, áudio e navegação têm alvos de pelo menos 44 px. |
| Movimento reduzido | atende | O CSS já respeita `prefers-reduced-motion`; falta validar visualmente a animação nesse modo. |
| Layout de celular | a verificar | Há capturas de conversa em tamanho de celular; falta validar aparelho real, viewport 360 × 640 px e zoom de 200%. |

## Melhorias previstas

1. **Prioridade alta:** validar a interface em 360 × 640 px e com zoom de 200%, conferindo que não há rolagem horizontal nem controles ocultos.
2. **Prioridade alta:** percorrer todas as funções com teclado e conferir foco visível, ordem de leitura e anúncios com leitor de tela.
3. **Prioridade média:** medir combinações adicionais em estados de foco, erro, hover e alto contraste; os pares comuns principais foram medidos pelo script de contraste.
4. **Prioridade média:** aplicar `docs/TESTE_USABILIDADE.MD` com 3 a 5 colegas, registrar as observações e corrigir os pontos em que travarem.
5. **Prioridade média:** atualizar as capturas de tela da interface com a paleta ajustada.
6. **Prioridade baixa:** confirmar em aparelhos reais se Manrope e DM Sans estão disponíveis; manter os fallbacks sans-serif onde não estiverem.
7. **Evolução funcional:** testar o painel privado de revisão de fontes e conectar o catálogo estruturado ao RAG após definir permissões de publicação.
