# Fluxos do assistente

## Intents principais

| Intent | Exemplos de frases | Entidades esperadas | Resposta resumida |
|---|---|---|---|
| `consultar_informacao_maues` | “Onde fica Maués?” · “Me conte uma lenda da cidade.” · “Quais são as festas de Maués?” | `tema`, `periodo`, `nome_mencionado` | Recupera fontes públicas aprovadas na base local, responde em linguagem simples e cita título, link e data disponível. |
| `pedir_fontes` | “Qual é a fonte?” · “De onde veio essa informação?” · “Pode mandar o link?” | `resposta_referida`, `tema` | Mostra as fontes usadas na resposta anterior. |
| `consultar_limite_perguntas` | “Quantas perguntas ainda posso fazer?” · “Quando posso perguntar de novo?” | Nenhuma; consulta o contador temporário do navegador. | Informa o limite e, se atingido, quando poderá perguntar novamente. |
| `corrigir_ou_trocar_pergunta` | “Na verdade, queria saber da história.” · “Mudei de ideia.” · “Perguntei errado: queria saber do guaraná.” | `nova_pergunta`, `novo_tema` | Confirma a mudança e segue com a nova pergunta. |
| `encerrar_conversa` | “Era só isso, obrigado.” · “Pode encerrar.” · “Até mais.” | Nenhuma | Encerra com uma despedida breve. |
| `fora_do_escopo` | “Qual remédio devo tomar?” · “Como faço para processar alguém?” · “Publique isso nas redes sociais.” | `assunto` | Explica o limite e oferece um tema permitido sobre Maués. |
| `falar_com_humano` | “Quero falar com uma pessoa.” · “Pode me encaminhar para alguém?” · “Preciso de ajuda com um serviço municipal.” | `tema`, `orgao`, `tipo_solicitacao`; não coletar dados pessoais | Explica que não há transferência automática e apresenta o canal público municipal adequado. |

Os temas de `consultar_informacao_maues` incluem localização, história, mitos, lendas, cultura, atualidades, economia, política, guaraná, festividades, empresas e perfis públicos sobre Maués. Cada pergunta enviada conta para o limite de dez perguntas por navegador a cada quatro horas.

## Fluxo principal

1. **Início e apresentação.** Na primeira mensagem, o assistente diz: “Olá! Eu sou o assistente_ia_urana-mind, uma IA para ajudar você a conhecer Maués. Pode perguntar por voz ou texto. 😊”
2. **Recebimento da pergunta.** Antes de aceitar uma nova pergunta, o site verifica a contagem temporária. **Decisão:** a pessoa já usou as dez perguntas permitidas neste período? Se sim: “Você chegou ao limite de perguntas deste navegador. Poderá perguntar de novo daqui a quatro horas. 😊” O fluxo termina até esse prazo. Se não, aceita a pergunta e a resposta aparece em texto. Quando houver uma voz pt-BR local compatível, também é falada e acompanhada pela animação. O contador guarda somente a contagem temporária, sem o conteúdo das perguntas, e expira após quatro horas.
3. **Verificação de escopo.** **Decisão:** a pergunta trata de Maués e está dentro do escopo? Se não: “Posso ajudar com informações sobre Maués, mas esse assunto está fora do que consigo responder. Quer perguntar sobre a história, a cultura ou as festas da cidade? 😊” Se sim, continua.
4. **Consulta à base local.** O assistente diz: “Vou conferir as fontes locais sobre essa informação. 🔎” **Decisão:** a base local contém evidência suficiente? Se não: “Não consegui entender ou confirmar sua pergunta. Você pode dizer de outro jeito ou escrever aqui?” Se sim, continua. A pergunta não é enviada à web nem a uma API externa.
5. **Resposta fundamentada.** O assistente responde com suas próprias palavras: “Sobre [tema]: [resposta].” O site mostra o título, o link e a data das fontes locais recuperadas. O assistente não copia trechos nem inventa fatos além do contexto.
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
| Base ou Ollama indisponível | Serviço local parado ou sem resposta | Informar a falha sem buscar em nuvem; oferecer nova tentativa. | “Tive um problema ao consultar a base local. Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊” |
| Informação não encontrada | A base local não contém evidência suficiente | Aplicar o fallback por níveis; nunca completar a resposta com conhecimento próprio. | “Não consegui entender ou confirmar sua pergunta. Você pode dizer de outro jeito ou escrever aqui?” |
| Fora do escopo | Pedido de aconselhamento médico, jurídico ou financeiro | Não responder ao pedido; explicar o limite e oferecer um tema permitido. | “Posso ajudar com informações sobre Maués, mas esse assunto está fora do que consigo responder. Quer perguntar sobre a cidade? 😊” |

**Fallback em três níveis para falhas consecutivas de entrada, entendimento, fonte insuficiente ou serviço local:**

1. **Primeira falha:** para entrada ou entendimento, pedir para reformular: “Não consegui entender sua pergunta. Você pode dizer de outro jeito ou escrever aqui?” Para serviço local indisponível: “Tive um problema ao consultar a base local. Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊”
2. **Segunda falha:** oferecer opções: “Posso ajudar com localização, história, cultura, lendas, guaraná ou festividades de Maués. Qual desses assuntos você quer consultar? 😊”
3. **Terceira falha consecutiva:** oferecer os canais públicos municipais descritos em “Handoff para humano”. O assistente não transfere a conversa automaticamente.

Três variações para “não entendi”:

- “Não consegui entender sua pergunta. Você pode dizer de outro jeito ou escrever aqui?”
- “Acho que não entendi direitinho. Você pode repetir ou escolher um tema sobre Maués? 😊”
- “Não peguei essa pergunta. Tente falar mais devagar ou digitar para mim. 😊”

## Handoff para humano

O projeto não tem atendente humano nem transferência automática. Quando a pessoa pedir atendimento humano ou após três falhas consecutivas, o assistente apresenta canais públicos de Maués. Para contato geral com a Prefeitura, indica o [formulário oficial](https://www.maues.am.gov.br/fale-conosco/) e a [Ouvidoria Municipal](https://www.maues.am.gov.br/ouvidoria/). Para localizar secretarias, indica a [estrutura organizacional oficial](https://www.maues.am.gov.br/estrutura/).

Contatos públicos informados para o projeto:

| Instituição ou setor | Contato público | Endereço ou referência |
|---|---|---|
| Prefeitura Municipal | (92) 3542-3311 | Rua Quintino Bocaiúva, 283, Centro; [portal oficial](https://www.maues.am.gov.br/) |
| SEMED | (92) 99238-6072; executiva: (92) 98540-5667 | Avenida Dr. Pereira Barreto, 233, Centro |
| SEMSA | (92) 99406-1040 | Avenida Dr. Pereira Barreto, 98, Centro |
| SECTUR | (92) 98436-4023 | Rua Boa Vista, s/n, Ramalho Júnior |
| SEJEL | (92) 98413-7498; executivo: (92) 98621-1111 | Maués-AM |
| SEGER | (92) 99509-9798; executivo: (92) 98160-9708 | Maués-AM |
| Câmara Municipal de Maués | (92) 3542-1605 | Rua Floriano Peixoto, Centro |
| CETAM – Unidade Maués | (92) 99115-8482 | Rua Ramalho Júnior, 276 |
| ASCOM – Assessoria de Comunicação | (92) 98174-3068 | Rua Quintino Bocaiúva, Centro |
| SISPREV Maués | (92) 99262-6311 | Rua Batista Michiles, 948, Centro |

Os telefones foram fornecidos pelo autor como contatos públicos. Antes de serem exibidos no site, o responsável pelo projeto deve confirmar cada número e endereço nos canais institucionais; se houver divergência, deve prevalecer a fonte oficial mais recente. O [Portal de Transparência Municipal](https://transparenciamunicipalaam.org.br/p/maues) publica contatos de secretarias como SEMED, SEMSA, SECTUR, SEJEL e SEGER. O [portal oficial do CETAM](https://www.cetam.am.gov.br/interior/) deve ser consultado para confirmar o contato da unidade de Maués. Não usar o e-mail do criador como canal de suporte.

Esses canais tratam de assuntos municipais; não são suporte técnico do assistente. O tempo de resposta não está informado. O assistente diz: “Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria Municipal. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊” Em seguida, mostra o link da estrutura organizacional e os contatos públicos relacionados ao assunto.

O assistente não envia mensagens nem guarda o histórico. Se ajudar, pode mostrar na tela um resumo breve e sem dados pessoais para a pessoa copiar e encaminhar por conta própria. Em assuntos médicos, jurídicos ou financeiros, não oferece aconselhamento nem envia dados pessoais; informa o limite e orienta a pessoa a procurar o serviço ou profissional adequado.

## Diagrama (imagem)

![Fluxo do assistente](docs/fluxo-assistente.png)
