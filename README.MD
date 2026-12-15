# assistente_ia_urana-mind

## Nome e objetivo

**Urana Mind** é o nome exibido do assistente cognitivo `assistente_ia_urana-mind`. Ele ajuda pessoas, principalmente entre 13 e 60 anos e incluindo quem tem dificuldade com tecnologia, a conhecer Maués por perguntas em texto ou voz, com respostas simples baseadas em fontes locais revisadas.

## Arquitetura

```text
Site responsivo
  → FastAPI e roteador híbrido local
    ├─ Intents previstas → SQLite de teste, API simulada ou CSV
    └─ Perguntas abertas → RAG local (FAQ, PDF e planilha em texto)
         → Chroma → Ollama (qwen3.5:2b) → resposta com fontes
  → Texto visível + voz pt-BR local quando disponível + animação
Entrada de voz → Whisper.cpp local → transcrição revisável
```

As perguntas, transcrições, base e índice permanecem no computador durante a demonstração local. O coletor busca cópias de fontes oficiais previamente aprovadas para uma pasta de revisão; só o autor decide se atualiza a base ativa. Nenhuma pergunta do usuário é enviada à web.

## Documentos do projeto

- [Problema e público-alvo](01_PROBLEMA.MD)
- [Requisitos](02_REQUISITOS.MD)
- [Persona](03_PERSONA.MD)
- [Fluxos de conversação](04_FLUXOS.MD) · [diagrama](docs/fluxo-assistente.png)
- [Pesquisa de LLMs locais](docs/PESQUISA_LLMS_LOCAIS.MD)
- [Tecnologia](06_TECNOLOGIA.MD)
- [Integrações](07_INTEGRACOES.MD)
- [Interface e jornada](08_INTERFACE.MD)
- [Testes e métricas](09_TESTES.MD)
- [Blueprint do projeto](BLUEPRINT.MD)
- [Roteiro de usabilidade](docs/TESTE_USABILIDADE.MD)
- [Roteiro da apresentação](docs/APRESENTACAO.MD)
- [Conversa de demonstração](docs/DEMO_CONVERSA.MD)
- [Melhorias pendentes](docs/MELHORIAS_PENDENTES.MD)
- [Instruções da IA](assistente/instrucoes.md)
- [Como rodar localmente](assistente/COMO_RODAR.md)
- Capturas: [boas-vindas](docs/telas/01-boas-vindas.png), [conversa](docs/telas/02-fluxo-principal.png), [handoff](docs/telas/03-erro-handoff.png)

## Como rodar

Siga [assistente/COMO_RODAR.md](assistente/COMO_RODAR.md) para instalar dependências, preparar Ollama e Whisper.cpp, gerar o índice local, iniciar o backend em `127.0.0.1` e abrir o site. O arquivo `.env.example` lista apenas configurações de exemplo; não use chaves reais nesta demonstração.

## Como testar

No PowerShell, na raiz do repositório, rode os testes automatizados:

```powershell
python -m unittest discover -s assistente\testes -p 'test*.py' -v
```

Os 26 testes automatizados passaram em 2,8 segundos na última execução. Para rodar os 15 casos de conversa, inicie o backend e o Ollama conforme [COMO_RODAR.md](assistente/COMO_RODAR.md) e siga a execução registrada em [09_TESTES.MD](09_TESTES.MD). A bateria mais recente teve 9 casos aprovados e 6 falhas; não está toda aprovada.

## Estrutura

```text
01_PROBLEMA.MD … 04_FLUXOS.MD, 06_TECNOLOGIA.MD … 09_TESTES.MD
BLUEPRINT.MD                         Resumo consolidado
assistente/backend/                  API, roteador, RAG e conectores
assistente/frontend/                 Site responsivo
assistente/base_conhecimento/        FAQ, fontes revisadas, PDF e CSV
assistente/dados/                    Gerador do banco de teste
assistente/testes/                   Testes automatizados e materiais
docs/                                Pesquisa, diagramas, capturas e roteiros
```

Bancos SQLite gerados, `.env`, índice vetorial, dependências e modelos locais são ignorados pelo Git.

## Status final da revisão

- **Pronto e testado:** backend e RAG locais; interface web; entrada por texto; transcrição local disponível; proteção de CPF antes do RAG/LLM; 26 testes automatizados passaram.
- **Parcial:** na regressão de 15 casos, 9 passaram e 6 falharam. A precisão do roteador foi 9/15; o handoff após três falhas ainda não funciona como previsto. A média textual foi 14,083 s, com 13/15 respostas em até cinco segundos; a meta de áudio em 20 perguntas não foi comprovada.
- **Pendente:** teste de usabilidade com participantes; validação manual de microfone, voz e animação; testes de acessibilidade em leitor de tela, teclado, zoom de 200% e viewport 360 × 640; confirmação de HTTPS antes de publicação pública.
- **Sem produção:** não há integração com sistema municipal real. Empresas e perfis sociais continuam sem diretório validado; o assistente deve recusar informação sem fonte adequada.
- **Dados pendentes:** marcadores `A PREENCHER` continuam visíveis na FAQ, planilha, seed SQL e exemplos de integrações. Eles indicam ausência de dado confirmado e não devem ser apresentados como fatos.
- **Fontes municipais:** a base contém nomes e e-mails de trabalho publicados na página de estrutura organizacional da Prefeitura, copiados com a data da consulta. São dados reais de contato público, incluídos conforme aprovação do autor; como não houve confirmação por um segundo canal, revise a atualidade antes de divulgação. Isso é uma exceção explícita ao uso exclusivo de dados fictícios.
- **Segurança:** a varredura do histórico não encontrou o e-mail pessoal do criador nem padrões conhecidos de token/chave. A lista de arquivos rastreados não contém `.env`, banco SQLite gerado ou índice vetorial. Os nomes e e-mails públicos municipais são dados reais intencionais da base, não credenciais.
- **GitHub:** Maik Elamide ([@maikelamide](https://github.com/maikelamide)) está listado como colaborador do repositório, conforme confirmação do autor.

Veja os requisitos e o status detalhado por item em [BLUEPRINT.MD](BLUEPRINT.MD) e as medições e pendências de integração em [07_INTEGRACOES.MD](07_INTEGRACOES.MD).

## Próximas etapas

1. Reduzir a latência e medir o início real do áudio.
2. Validar manualmente a experiência de voz e acessibilidade em dispositivos reais.
3. Aplicar o roteiro com 3 a 5 colegas e registrar resultados reais.
4. Ampliar a base somente com fontes revisadas e aprovadas pelo autor.
5. Verificar HTTPS, autorização e privacidade antes de qualquer integração ou publicação pública.
