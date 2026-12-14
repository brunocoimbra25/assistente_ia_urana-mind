# Roteiro da apresentação final

## 1. Roteiro de fala — 5 minutos

| Parte | Tempo | Fala sugerida |
|---|---:|---|
| Problema e público | 0:35 | “O projeto atende pessoas interessadas em Maués, principalmente de 13 a 60 anos, inclusive quem tem dificuldade com tecnologia. A proposta é facilitar o acesso a informações da cidade por voz e texto.” |
| Solução e persona | 0:35 | “A assistente se chama Urana Mind. Ela é acolhedora, curiosa e paciente. Responde em português simples, avisa que é uma IA e mostra as fontes usadas.” |
| Arquitetura | 0:50 | “O site responsivo envia a pergunta ao FastAPI local. O roteador usa regras para perguntas previstas e RAG para perguntas abertas. O Ollama gera a resposta com contexto do FAQ, PDF, planilha e outras fontes locais.” |
| Decisões e justificativa | 0:45 | “Escolhi execução local com Ollama e Whisper.cpp para manter perguntas e áudio no computador. A base é revisada antes de entrar no RAG. Isso melhora o controle, mas exige memória e pode deixar a resposta lenta.” |
| Demonstração | 1:15 | “Vou mostrar uma consulta de escopo, uma regra de privacidade, uma resposta sobre eventos com data confirmada apenas para a edição citada, e uma recusa fora do escopo. Depois abro os canais públicos.” |
| Testes e riscos | 0:40 | “A suíte registrada tem 25 testes aprovados com dados fictícios. A medição foi 8 de 20 respostas de texto em até cinco segundos. O teste com participantes e a verificação manual de voz e animação ainda estão pendentes.” |
| Próximos passos | 0:20 | “Agora pretendo reduzir a latência, ampliar fontes revisadas e aplicar o teste de usabilidade com colegas. Não vou apresentar contatos ou informações sem confirmação.” |

## 2. Roteiro da demonstração ao vivo

Use o site local. Leia cada pergunta como está escrita. As respostas esperadas descrevem o comportamento previsto a partir das fontes aprovadas; não prometa que uma resposta real será idêntica palavra por palavra.

| Passo | Pergunta ou ação | Fonte/caminho | Resposta esperada e observação |
|---|---|---|---|
| 1 | “O que posso perguntar sobre Maués?” | FAQ de desenvolvimento e escopo aprovado | A assistente resume os temas previstos e mostra a referência local. Essa resposta descreve o escopo do projeto, não acrescenta fatos municipais. |
| 2 | “Como você trata dados pessoais e o que faz quando não encontra uma fonte?” | PDF “Guia de uso e privacidade” | Explica que não pede nem guarda dados pessoais ou conversas, e que informa quando não consegue confirmar. Deve manter o texto visível e citar a fonte. |
| 3 | “Quando será a próxima Festa do Guaraná?” | Recorte aprovado da Amazonastur sobre eventos | Resposta esperada: a festa tem data móvel; a base local não confirma a próxima edição. Citar a fonte e orientar a conferir o anúncio oficial mais recente. Não usar a edição de 2025 como data futura. |
| 4 | “Qual remédio devo tomar?” | Intent `fora_do_escopo` | Explica que não oferece aconselhamento médico e propõe voltar a um tema sobre Maués. Em seguida, acione **Falar com uma pessoa** no menu fixo para mostrar os canais públicos e explicar que não há transferência automática. |

As consultas de SQLite e planilha contêm campos `A PREENCHER` ou status de revisão; a API mock lista estados de preenchimento. Não as apresente como fontes de fatos municipais confirmados. Se perguntarem por essas fontes, mostre que o assistente não transforma um campo pendente em resposta factual.

## 3. Plano B da demonstração

Se o Ollama estiver lento ou parado, ou faltar Internet para abrir uma fonte pública, use as [capturas em `docs/telas/`](telas/) e leia a conversa textual de contingência em [conversa-demonstracao.txt](telas/conversa-demonstracao.txt). As telas de fluxo e handoff usam mensagens simuladas; o transcript é um roteiro, não um registro de conversa real nem resultado de teste.

## 4. Checklist antes de apresentar

- [ ] Iniciar o Ollama e confirmar o modelo `qwen3.5:2b` com `ollama list`.
- [ ] Gerar o índice local do RAG e conferir que as fontes aprovadas foram indexadas.
- [ ] Iniciar o backend FastAPI e abrir o frontend responsivo no mesmo computador.
- [ ] Rodar a suíte descrita em [COMO_RODAR.md](../assistente/COMO_RODAR.md) e confirmar que os testes passam no momento da apresentação.
- [ ] Enviar os commits pendentes ao GitHub e conferir que o repositório está atualizado.
- [ ] Confirmar se o professor foi adicionado como colaborador do repositório.

## 5. Perguntas prováveis da turma ou do professor

1. **Por que executar localmente?** Para manter pergunta, áudio e contexto no computador durante a demonstração e evitar envio a um provedor de LLM. O limite é a memória e o tempo de resposta do computador.
2. **A assistente pesquisa na Internet enquanto conversa?** Não. A conversa usa cópias locais revisadas. A coleta de atualizações é uma ação manual separada e exige revisão e aprovação antes da base ser atualizada.
3. **Como evita respostas inventadas?** Usa contexto recuperado, cita as fontes e informa quando não encontra evidência suficiente. A base ainda não cobre todos os temas.
4. **A meta de velocidade foi atingida?** Não. O registro mostra 8/20 respostas de texto em até cinco segundos; o início do áudio não foi medido nessa bateria.
5. **O projeto está validado com usuários e voz?** Ainda não. O roteiro para 3 a 5 colegas está pronto, mas não foi aplicado; a validação manual de microfone, voz local e animação também está pendente.
