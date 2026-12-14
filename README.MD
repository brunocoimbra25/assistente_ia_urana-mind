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
- [Blueprint do projeto](BLUEPRINT.MD)
- [Roteiro de usabilidade](docs/TESTE_USABILIDADE.MD)
- [Roteiro da apresentação](docs/APRESENTACAO.MD)
- [Instruções da IA](assistente/instrucoes.md)
- [Como rodar localmente](assistente/COMO_RODAR.md)
- Capturas: [boas-vindas](docs/telas/01-boas-vindas.png), [conversa](docs/telas/02-fluxo-principal.png), [handoff](docs/telas/03-erro-handoff.png)

## Como rodar

Siga [assistente/COMO_RODAR.md](assistente/COMO_RODAR.md) para instalar dependências, preparar Ollama e Whisper.cpp, gerar o índice local, iniciar o backend em `127.0.0.1` e abrir o site. O arquivo `.env.example` lista apenas configurações de exemplo; não use chaves reais nesta demonstração.

## Como testar

No PowerShell, na raiz do repositório:

```powershell
python -m unittest discover -s assistente\testes -v
```

Os casos usam dados fictícios, sem chamar serviços externos. Na revisão final de 14/12/2026, os 25 testes passaram em 8,0 segundos.

## Estrutura

```text
01_PROBLEMA.MD ... 08_INTERFACE.MD   Documentos das etapas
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

- **Pronto e testado:** backend local, interface web, entrada por texto, transcrição local disponível, roteador híbrido, RAG com fontes aprovadas e 25 testes automatizados.
- **Parcial:** oito recortes oficiais aprovados; a base ainda não cobre todos os temas, e o desempenho não alcançou a meta de tempo. No último benchmark executado com o Ollama, 8/20 respostas de texto terminaram em até cinco segundos (média 5,59 s; P90 10,62 s). A tentativa de repetir a medição em 14/12/2026 não pôde rodar: Ollama não estava acessível em `127.0.0.1:11434`.
- **Pendente:** teste de usabilidade com participantes; validação manual de microfone, voz e animação; testes de acessibilidade em leitor de tela, teclado, zoom de 200% e viewport 360 × 640; confirmação de HTTPS antes de publicação pública.
- **Sem produção:** não há integração com sistema municipal real. Empresas e perfis sociais continuam sem diretório validado; o assistente deve recusar informação sem fonte adequada.
- **Dados pendentes:** marcadores `A PREENCHER` continuam visíveis em alguns materiais de teste e exemplos de respostas simuladas. Eles indicam ausência de dado confirmado e não devem ser apresentados como fatos.
- **Fontes municipais:** a base contém nomes e e-mails de trabalho publicados na página de estrutura organizacional da Prefeitura, copiados com a data da consulta. São dados reais de contato público, incluídos conforme aprovação do autor; como não houve confirmação por um segundo canal, revise a atualidade antes de divulgação. Isso é uma exceção explícita ao uso exclusivo de dados fictícios.
- **Segurança:** a varredura do histórico não encontrou o e-mail pessoal do criador nem padrões conhecidos de token/chave. A lista de arquivos rastreados não contém `.env`, banco SQLite gerado ou índice vetorial. Os nomes e e-mails públicos municipais são dados reais intencionais da base, não credenciais.
- **GitHub:** repositório remoto configurado; o estado do professor como colaborador não foi confirmado. A página de permissões exigiu reautenticação por e-mail, que não foi acionada.

Veja os requisitos e o status detalhado por item em [BLUEPRINT.MD](BLUEPRINT.MD) e as medições e pendências de integração em [07_INTEGRACOES.MD](07_INTEGRACOES.MD).

## Próximas etapas

1. Reduzir a latência e medir o início real do áudio.
2. Validar manualmente a experiência de voz e acessibilidade em dispositivos reais.
3. Aplicar o roteiro com 3 a 5 colegas e registrar resultados reais.
4. Ampliar a base somente com fontes revisadas e aprovadas pelo autor.
5. Verificar HTTPS, autorização e privacidade antes de qualquer integração ou publicação pública.
