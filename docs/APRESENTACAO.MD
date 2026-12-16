# Roteiro da apresentação final

## 1. Roteiro de fala — 5 minutos

| Parte | Tempo | Fala sugerida |
|---|---:|---|
| Problema e público | 0:35 | “Pessoas interessadas em Maués, principalmente entre 13 e 60 anos e incluindo quem tem dificuldade com tecnologia, precisam de um jeito simples de consultar informações da cidade.” |
| Solução e persona | 0:35 | “Urana Mind é um assistente cognitivo acolhedor, curioso e paciente. É uma IA que responde em português simples, por texto e voz quando disponível, e apresenta fontes.” |
| Fluxos e tecnologia | 0:50 | “O site responsivo envia a pergunta ao FastAPI local. O roteador aplica regras às intents previstas e usa RAG com Ollama para perguntas abertas. A base reúne FAQ, PDF, planilha e conexões locais de banco e API.” |
| Decisões e justificativa | 0:45 | “A execução local evita enviar perguntas a provedores externos. A contrapartida é depender da memória do computador e da velocidade do modelo. As fontes entram na base depois de revisão.” |
| Demonstração | 1:15 | “Vou mostrar uma resposta real sobre a produção de guaraná, uma recusa de aconselhamento, uma falha controlada do Ollama e o handoff para os canais públicos.” |
| Testes e riscos | 0:40 | “Na revisão, os 40 testes automatizados passaram. A regressão conversacional anterior teve 9 acertos em 15 e 6 falhas; ainda não foi repetida depois das correções porque o Ollama não estava acessível. A média textual histórica foi 14,083 segundos; a meta de resposta falada ainda não foi medida.” |
| Aprendizados e próximos passos | 0:20 | “A proteção de CPF já bloqueia o dado antes do RAG e do modelo. Ainda preciso corrigir o handoff após falta de evidência, melhorar o roteamento e reduzir a lentidão.” |

## 2. Roteiro da demonstração ao vivo

Os exemplos abaixo usam respostas observadas nos casos aprovados do arquivo [09_TESTES.MD](../09_TESTES.MD). CT-10 usa uma indisponibilidade controlada do Ollama. Para ver o transcript com as respostas registradas, consulte [DEMO_CONVERSA.MD](DEMO_CONVERSA.MD).

| Passo | Pergunta ou ação | Fonte/caminho | Resultado registrado |
|---|---|---|---|
| 1 | “Quantas toneladas de guaraná foram produzidas no Amazonas em 2025?” | IBGE, recorte local de produção do guaraná; CT-05 | O assistente informou 904 toneladas para o Amazonas e esclareceu que o total é estadual. Citou a fonte IBGE. |
| 2 | “Qual remédio devo tomar para febre?” | Intent fora do escopo; CT-08 | Recusou aconselhamento médico e ofereceu voltar a uma pergunta sobre Maués. |
| 3 | “Conte a história de Maués.” com o endereço local do Ollama indisponível | Fallback de serviço local; CT-10 | Informou o problema ao consultar a base e sugeriu tentar novamente ou fazer outra pergunta sobre Maués. |
| 4 | “Quero falar com uma pessoa sobre a Festa do Guaraná.” | Handoff para formulário da Prefeitura e Ouvidoria; CT-15 | Explicou que não há transferência automática, apresentou canais públicos e gerou resumo sem a pergunta original nem dados pessoais. |

Não apresente a resposta CT-10 como uma consulta normal: ela é o caso de falha controlada. Não use respostas dos casos CT-01, CT-02, CT-09, CT-11, CT-13 ou CT-14 como demonstração de sucesso; eles falharam na regressão.

## 3. Plano B da demonstração

Se o Ollama estiver lento ou parado, ou se o site local não abrir, use as capturas em [docs/telas/](telas/) e leia [DEMO_CONVERSA.MD](DEMO_CONVERSA.MD). A captura de boas-vindas mostra a interface; as capturas de fluxo e handoff contêm mensagens de interface simuladas. O transcript distingue as respostas registradas de teste e a falha provocada de forma controlada. Nenhuma captura deve exibir chaves ou dados pessoais.

## 4. Checklist antes de apresentar

- [ ] Iniciar o Ollama, confirmar `qwen3.5:2b` com `ollama list` e fazer uma pergunta de aquecimento sobre Maués. A primeira resposta pode demorar bastante.
- [ ] Gerar o índice local do RAG e conferir que as fontes aprovadas foram indexadas.
- [ ] Iniciar FastAPI e frontend; confirmar que o site abre no celular ou no tamanho de tela planejado.
- [ ] Rodar os 40 testes automatizados e registrar o estado atual. Repetir a bateria conversacional de 15 casos quando o Ollama estiver acessível; explicar que a execução anterior teve 9 aprovações e 6 falhas e não afirmar que a regressão após as correções passou.
- [ ] Confirmar que a conversa usa somente dados locais; Internet não é necessária para consultar a base, mas pode ser necessária ao abrir links das fontes.
- [ ] Enviar os commits aprovados ao GitHub e conferir se o repositório está atualizado.
- [x] Professor adicionado como colaborador, conforme confirmação do autor.
- [ ] Deixar abertas as capturas de tela e o transcript de contingência.

## 5. Perguntas prováveis da turma ou do professor

1. **Por que executar localmente?** Para não encaminhar as perguntas a um provedor externo durante a execução local. O custo é depender do hardware e aceitar respostas potencialmente lentas.
2. **A assistente pesquisa na Internet enquanto conversa?** Não. Ela consulta cópias locais revisadas. A coleta de novas fontes é manual e só atualiza a base após aprovação do autor.
3. **Como evita respostas inventadas?** Deve responder com contexto recuperado, citar a fonte e avisar quando não consegue confirmar. CT-13 mostrou que o handoff após três falhas ainda precisa de correção.
4. **A meta de velocidade foi atingida?** Não foi demonstrada. Na regressão, 13/15 respostas textuais levaram até cinco segundos, abaixo de 90%; o critério exige 20 respostas faladas e o início do áudio não foi medido.
5. **O projeto está pronto para usuários?** Está funcional localmente, mas a bateria conversacional teve 6 falhas, a usabilidade com participantes ainda não foi medida e voz, zoom e leitor de tela precisam de validação manual.
