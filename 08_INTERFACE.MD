# Interface e jornada

## Identidade do assistente

- **Nome exibido:** Urana Mind. **Nome do projeto:** assistente_ia_urana-mind.
- **Avatar:** manter o desenho atual com sol, rio e folhas; refinar proporções e acabamento visual sem trocar o personagem aprovado.
- **Cores:** verde principal `#0D4E45`; verde escuro para texto `#18332E`; menta `#E9F3ED`; fundo `#F5F7F4`; água `#6BB9A0` e `#328B79`; sol `#F0B75C`; folhas `#477E5D`.
- **Fonte:** Manrope em títulos e DM Sans no corpo, com fallback sans-serif. Essas famílias já estão declaradas no CSS; a disponibilidade das fontes em cada aparelho precisa ser verificada.
- **Tom de voz:** acolhedor, curioso e paciente; casual, respeitoso, divertido e entusiasmado. Português do Brasil, palavras simples, frases curtas e emojis moderados, conforme `03_PERSONA.MD`.
- **Interação:** botões de resposta rápida e texto livre. Os botões ajudam em intents previsíveis; o campo livre atende perguntas abertas pelo fluxo híbrido de `06_TECNOLOGIA.MD`. A entrada por voz permanece disponível quando o navegador permite.

## Mapa da jornada

As possíveis sensações abaixo são hipóteses de design, não resultados de pesquisa. Devem ser conferidas no teste de usabilidade.

| Etapa | O que o usuário faz | O que sente | Oportunidade |
|---|---|---|---|
| Descobre | Abre o site e vê a apresentação de Urana Mind, o avatar e exemplos de temas sobre Maués. | Pode sentir curiosidade ou dúvida sobre como começar, especialmente se tiver pouca familiaridade com tecnologia. | Apresentar a assistente como IA, explicar seu objetivo e mostrar 3 a 5 opções clicáveis junto do campo livre. |
| Pede ajuda | Escolhe um botão ou pergunta por texto/voz sobre Maués. | Pode ter receio de formular a pergunta ou de não ser entendido. | Aceitar texto e voz, exibir instruções simples e permitir reformular sem perder a conversa. |
| Resolve | Aguarda a consulta à base local, lê a resposta e abre as fontes quando quiser. | Pode sentir espera; precisa saber se a consulta está em andamento e de onde veio a informação. | Mostrar “Consultando as fontes locais…”, manter resposta em texto, citar a fonte e oferecer um próximo tema. |
| Transfere | Pede ajuda de uma pessoa ou chega à terceira falha consecutiva. | Pode esperar uma transferência que o sistema não oferece. | Explicar com clareza que não há transferência automática e mostrar formulário da Prefeitura, Ouvidoria e estrutura organizacional oficial. |

## Telas e link do protótipo

O protótipo é o frontend funcional em `assistente/frontend/`. Não há link do Figma nesta etapa. As três capturas foram geradas com Chrome Headless em viewport de 520 × 1040 px. Nas telas de fluxo e handoff, as mensagens são simuladas para demonstrar a interface; não são respostas do Ollama nem dados novos sobre Maués.

| Tela | Elementos previstos | Captura prevista |
|---|---|---|
| Boas-vindas | Cabeçalho com nome e avatar; apresentação da IA e seus limites; 4 respostas rápidas; campo de texto e botão de voz; menu fixo com “Início” e “Falar com uma pessoa”. | [docs/telas/01-boas-vindas.png](docs/telas/01-boas-vindas.png). |
| Fluxo principal | Balões identificados como “Urana Mind · IA” e “Você”; resposta simulada com referência ao escopo; botão “Não era isso?” e menu fixo. O indicador “Consultando as fontes locais…” aparece enquanto uma consulta real está em andamento. | [docs/telas/02-fluxo-principal.png](docs/telas/02-fluxo-principal.png). |
| Erro com handoff | Pedido explícito de atendimento; mensagem que explica que não há transferência automática; próximos passos com canais públicos e menu fixo. | [docs/telas/03-erro-handoff.png](docs/telas/03-erro-handoff.png). |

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
| Teclado e foco visível | a verificar | Os controles são elementos nativos; falta percorrer todas as funções por teclado e confirmar foco visível em cada estado. |
| Tempo para ler e responder | atende | As mensagens permanecem na conversa; após 5 segundos aparece uma orientação para aguardar ou tentar de novo. O limite é informado na abertura e no contador. |
| Alternativas em texto para voz | atende | A resposta aparece em texto; a leitura por voz é complementar. A voz local depende do navegador. |
| Zoom em 200% e fonte maior | a verificar | Há regras responsivas, mas falta validar o layout ampliado sem perda de controles ou rolagem horizontal. |
| Contraste mínimo de 4,5:1 no texto comum | a verificar | Um script mediu 7 pares principais: 12,56:1 (texto principal), 5,69:1 (texto discreto), 8,01:1 (link), 9,20:1 (balão da assistente), 8,24:1 (balão do usuário), 5,05:1 (rótulo) e 5,40:1 (foco). Todos passaram; faltam estados e combinações menos comuns. |
| Não depender apenas da cor | atende | A interface identifica “Urana Mind · IA” e “Você” por texto e usa posição diferente nos balões. |
| Rótulos e alvos de toque | atende | Campo de pergunta e botões têm rótulos; controles de voz/envio, sugestões, correção, áudio e navegação têm alvos de pelo menos 44 px. |
| Movimento reduzido | atende | O CSS já respeita `prefers-reduced-motion`; falta validar visualmente a animação nesse modo. |
| Layout de celular | atende | Capturas geradas em 520 × 1040 px no breakpoint responsivo. Ainda falta validar aparelho real, viewport 360 × 640 px e zoom de 200%. |

## Melhorias previstas

1. **Prioridade alta:** manter o avatar aprovado e refinar o cabeçalho, a hierarquia visual e a leitura dos balões, sem alterar o tom da persona.
2. **Prioridade alta:** adicionar o menu fixo “Início” e “Falar com uma pessoa”, preservando a explicação de que a transferência é apenas para canais públicos.
3. **Prioridade alta:** adicionar “Não era isso?” após respostas e implementar as mensagens desta seção para falhas e handoff.
4. **Prioridade alta:** aumentar os alvos de toque, espaçamento e tamanho de texto para uso no celular e zoom.
5. **Prioridade alta:** medir contraste de todos os pares de cores e ajustar os que ficarem abaixo de 4,5:1.
6. **Prioridade média:** validar teclado, foco, leitor de tela, fonte ampliada e `aria-live` em navegador compatível.
7. **Prioridade média:** validar teclado, leitor de tela, zoom de 200% e outros tamanhos de celular; aplicar o roteiro de usabilidade com colegas.
