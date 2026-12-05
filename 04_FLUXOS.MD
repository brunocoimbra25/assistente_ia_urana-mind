# Fluxos do assistente

## Intents principais

| Intent | Exemplos de frases | Entidades esperadas | Resposta resumida |
|---|---|---|---|
| `consultar_informacao_maues` | “Onde fica Maués?” · “Me conte uma lenda da cidade.” · “Quais são as festas de Maués?” | `tema`, `periodo`, `nome_mencionado` | Pesquisa na web, responde em linguagem simples e cita os links usados. |
| `pedir_fontes` | “Qual é a fonte?” · “De onde veio essa informação?” · “Pode mandar o link?” | `resposta_referida`, `tema` | Mostra as fontes usadas na resposta anterior. |
| `consultar_limite_perguntas` | “Quantas perguntas ainda posso fazer?” · “Quando posso perguntar de novo?” | Nenhuma; consulta o contador temporário do navegador. | Informa o limite e, se atingido, quando poderá perguntar novamente. |
| `corrigir_ou_trocar_pergunta` | “Na verdade, queria saber da história.” · “Mudei de ideia.” · “Perguntei errado: queria saber do guaraná.” | `nova_pergunta`, `novo_tema` | Confirma a mudança e segue com a nova pergunta. |
| `encerrar_conversa` | “Era só isso, obrigado.” · “Pode encerrar.” · “Até mais.” | Nenhuma | Encerra com uma despedida breve. |
| `fora_do_escopo` | “Qual remédio devo tomar?” · “Como faço para processar alguém?” · “Publique isso nas redes sociais.” | `assunto` | Explica o limite e oferece um tema permitido sobre Maués. |
| `falar_com_humano` | “Quero falar com uma pessoa.” · “Pode me encaminhar para alguém?” · “Preciso de ajuda com um serviço municipal.” | `tema`, `orgao`, `tipo_solicitacao`; não coletar dados pessoais | Explica que não há transferência automática e apresenta o canal público municipal adequado. |

Os temas de `consultar_informacao_maues` incluem localização, história, mitos, lendas, cultura, atualidades, economia, política, guaraná, festividades, empresas e perfis públicos sobre Maués. Cada pergunta enviada conta para o limite de dez perguntas por navegador a cada quatro horas.

## Fluxo principal

1. **Início e apresentação.** Na primeira mensagem, o assistente diz: “Olá! Eu sou o assistente_ia_urana-mind, uma IA para ajudar você a conhecer Maués. Pode perguntar por voz ou texto. 😊”
2. **Recebimento da pergunta.** A pessoa pergunta por voz ou digita. A resposta deverá ser apresentada em texto, voz e animação. **Decisão:** o limite de dez perguntas deste navegador foi atingido? Se sim: “Você chegou ao limite de perguntas deste navegador. Poderá perguntar de novo daqui a quatro horas. 😊” O fluxo termina até esse prazo. Se não, continua. O contador guarda somente a contagem temporária, sem o conteúdo das perguntas, e expira após quatro horas.
3. **Verificação de escopo.** **Decisão:** a pergunta trata de Maués e está dentro do escopo? Se não: “Posso ajudar com informações sobre Maués, mas esse assunto está fora do que consigo responder. Quer perguntar sobre a história, a cultura ou as festas da cidade? 😊” Se sim, continua.
4. **Busca na web.** O assistente diz: “Vou buscar fontes para conferir essa informação. 🔎” **Decisão:** encontrou fonte adequada? Se não: “Não encontrei uma fonte adequada para confirmar isso. Quer tentar outra pergunta sobre Maués? 😊” Se sim, continua.
5. **Resposta fundamentada.** O assistente responde com suas próprias palavras e apresenta os links consultados: “Sobre [tema]: [resposta]. Fontes: [nome e link das fontes].” Não copia trechos das fontes.
6. **Próximo passo.** O assistente diz: “Quer saber mais sobre algum outro assunto de Maués? 😊” Se a pessoa fizer outra pergunta, volta ao passo 2. Se quiser encerrar, diz: “Foi bom ajudar você a conhecer um pouco mais de Maués! Até logo! 👋”

## Fluxos alternativos

**1. A pessoa muda de assunto**

- **Gatilho:** antes da resposta, a pessoa corrige ou troca a pergunta.
- **Passos:** o assistente confirma a mudança: “Sem problema! Vamos trocar de assunto. O que você quer saber sobre Maués? 😊” A nova pergunta passa pela verificação do limite e do escopo.
- **Retorno:** segue no passo 3 do fluxo principal.

**2. A pessoa pede a fonte ou uma explicação**

- **Gatilho:** a pessoa pergunta de onde veio uma informação ou pede explicação de um termo.
- **Passos:** o assistente mostra o link usado ou explica o termo em uma frase simples. Exemplo: “Usei esta fonte para responder: [nome e link]. Quer que eu explique mais algum ponto? 😊”
- **Retorno:** se a pessoa continuar, volta ao passo 2 do fluxo principal; se encerrar, usa a despedida.

## Tratamento de falhas

| Falha | Exemplo | Tratamento | Fala do assistente |
|---|---|---|---|
| Não entendeu | Áudio incompleto ou frase que não dá para interpretar | Aplicar o nível de fallback correspondente. | “Não consegui entender sua pergunta. Você pode dizer de outro jeito ou escrever aqui?” |
| Ambiguidade | “Quero saber a história.” | Perguntar com opções claras, sem presumir o assunto. | “Você quer saber sobre a história de Maués ou sobre a história do guaraná na cidade? 😊” |
| Entrada inválida | Mensagem vazia ou áudio sem fala reconhecível | Pedir nova entrada por voz ou texto. | “Não recebi uma pergunta completa. Pode falar de novo ou digitar? 😊” |
| Busca indisponível | O site não consegue acessar a busca na web | Informar a falha e sugerir tentar novamente mais tarde. | “Não consegui acessar a busca agora. Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊” |
| Fora do escopo | Pedido de aconselhamento médico, jurídico ou financeiro | Não responder ao pedido; explicar o limite e oferecer um tema permitido. | “Não posso orientar sobre saúde, direito ou finanças. Posso ajudar com informações sobre Maués. Quer perguntar sobre a cidade? 😊” |

**Fallback em três níveis para falhas consecutivas de entendimento ou entrada:**

1. **Primeira falha:** pedir para reformular: “Não consegui entender sua pergunta. Você pode dizer de outro jeito ou escrever aqui?”
2. **Segunda falha:** oferecer opções: “Posso ajudar com localização, história, cultura, lendas, guaraná ou festividades de Maués. Qual desses assuntos você quer consultar? 😊”
3. **Terceira falha consecutiva:** oferecer os canais públicos municipais descritos em “Handoff para humano”. O assistente não transfere a conversa automaticamente.

Três variações para “não entendi”:

- “Não consegui entender sua pergunta. Você pode dizer de outro jeito ou escrever aqui?”
- “Acho que não entendi direitinho. Você pode repetir ou escolher um tema sobre Maués? 😊”
- “Não peguei essa pergunta. Tente falar mais devagar ou digitar para mim. 😊”

## Handoff para humano

O projeto não tem atendente humano nem transferência automática. Quando a pessoa pedir atendimento humano ou após três falhas consecutivas, o assistente pergunta o assunto e apresenta o canal público municipal relacionado. Para contato geral com a Prefeitura, pode indicar o [formulário oficial](https://www.maues.am.gov.br/fale-conosco/) e a [Ouvidoria Municipal](https://www.maues.am.gov.br/ouvidoria/). A Ouvidoria informa os canais Fala.BR e `ouvidoria@maues.am.gov.br`. Para localizar secretarias, pode apresentar a [estrutura organizacional oficial](https://www.maues.am.gov.br/estrutura/). Telefones da lista recebida ainda precisam de confirmação em fonte oficial antes de serem divulgados pelo assistente.

Esses canais tratam de assuntos municipais; não são suporte técnico do assistente. O tempo de resposta não está informado. O atendimento eletrônico da Ouvidoria funciona 24 horas, mas isso não significa que uma resposta será enviada nesse prazo. O assistente diz: “Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria Municipal. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊”

O assistente não envia mensagens nem guarda o histórico. Se ajudar, pode mostrar na tela um resumo breve e sem dados pessoais para a pessoa copiar e encaminhar por conta própria. Em assuntos médicos, jurídicos ou financeiros, não oferece aconselhamento nem envia dados pessoais; informa o limite e orienta a pessoa a procurar o serviço ou profissional adequado.

## Diagrama (imagem)

![Fluxo do assistente](docs/fluxo-assistente.png)
