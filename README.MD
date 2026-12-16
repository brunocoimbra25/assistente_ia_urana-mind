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
Catálogo local → FastAPI somente leitura → SQLite com fontes e histórico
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
- [Rascunho aprovado da evolução da interface](docs/RASCUNHO_INTERFACE_EVOLUCAO.MD)
- [Modelo e regras do catálogo local](assistente/base_conhecimento/dados/README_catalogo.md)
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

O catálogo é criado localmente na primeira consulta ou manualmente com `python -m assistente.dados.criar_catalogo`. A API de leitura oferece `/api/v1/catalogo?section=health`, `/api/v1/catalogo?section=public-services` e `/api/v1/fatos`. As buscas ocorrem no SQLite local e não consultam a web.

As respostas ficam sempre em texto; a pessoa pode também ativar a leitura local por voz ou ouvir uma resposta individual. No campo da pergunta, **Enter** envia e **Shift+Enter** cria outra linha. Para a área administrativa, configure as credenciais locais com `python -m assistente.dados.configurar_admin` e acesse `/#admin`. A senha fica somente como hash no `.env`, ignorado pelo Git. Novos registros aguardam conferência e publicação.

## Como testar

No PowerShell, na raiz do repositório, rode os testes automatizados:

```powershell
python -m unittest discover -s assistente\testes -p 'test*.py' -v
```

Na execução de 15/12/2026, após as mudanças de teclado e administração, os 40 testes automatizados passaram em 4,747 segundos. Para rodar os 15 casos de conversa, inicie o backend e o Ollama conforme [COMO_RODAR.md](assistente/COMO_RODAR.md) e siga [09_TESTES.MD](09_TESTES.MD). A regressão real mais recente continua sendo a de 15 casos: 9 passaram e 6 falharam; ainda não foi repetida após as correções.

## Estrutura

```text
01_PROBLEMA.MD … 04_FLUXOS.MD, 06_TECNOLOGIA.MD … 09_TESTES.MD
BLUEPRINT.MD                         Resumo consolidado
assistente/backend/                  API, roteador, RAG e conectores
assistente/frontend/                 Site responsivo
assistente/base_conhecimento/        FAQ, fontes revisadas, PDF e CSV
assistente/dados/                    Gerador do banco de teste
assistente/base_conhecimento/dados/  Esquema e seed revisado do catálogo local
assistente/testes/                   Testes automatizados e materiais
docs/                                Pesquisa, diagramas, capturas e roteiros
```

Bancos SQLite gerados, `.env`, índice vetorial, dependências e modelos locais são ignorados pelo Git.

## Status final da revisão

- **Pronto e testado:** backend e RAG locais; interface web; entrada por texto; transcrição local disponível; proteção de CPF antes do RAG/LLM; 40 testes automatizados passaram em 15/12/2026. O índice local contém 106 trechos em 12 arquivos, incluindo a planilha CNES. HTML, JavaScript e CSS enviam cabeçalhos para impedir cache persistente e HTML referencia ativos com versão.
- **Evolução do portal:** Início, Assistente IA, Conheça Maués, Alimentação, Comércio, Saúde, Serviços públicos, Mapa (link externo para GreatSpaces), Eventos e Sobre Maués; busca e filtro local em áreas de catálogo; API FastAPI somente leitura e base SQLite gerada localmente.
- **Dados disponíveis:** fontes associadas e data de consulta são exibidas; fatos municipais, estrutura da Prefeitura, 67 nomes e códigos listados no CNES e eventos históricos selecionados. Os registros CNES não confirmam funcionamento, endereço, telefone ou disponibilidade. Alimentação, comércio e dados ainda não verificados ficam ocultos.
- **Parcial nesta evolução:** interface de texto/voz, atalhos de teclado e painel administrativo local implementados. O login ainda precisa ser configurado pelo script local e a área precisa de validação prática; registros ficam pendentes até revisão/publicação. Mapa com marcadores (faltam coordenadas confirmadas) e sincronização automática do catálogo SQLite com o RAG seguem pendentes; a planilha CNES aprovada já está indexada.
- **Parcial:** na regressão real de 15 casos, 9 passaram e 6 falharam antes das correções recentes. A precisão do roteador foi 9/15; o handoff após três falhas ainda não funcionava nessa execução. Foram adicionados testes de regressão para os problemas identificados, mas os 15 casos com Ollama ainda precisam ser repetidos. A média textual histórica foi 14,083 s, com 13/15 respostas em até cinco segundos; a meta de áudio em 20 perguntas não foi comprovada.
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
3. Repetir os 15 casos de conversa com Ollama e registrar resultados reais; depois aplicar o roteiro com 3 a 5 colegas.
4. Ampliar a base somente com fontes revisadas e aprovadas pelo autor.
5. Verificar HTTPS, autorização e privacidade antes de qualquer integração ou publicação pública.
6. Confirmar independentemente os registros pendentes, inclusive estabelecimentos de alimentação e comércio, e preencher coordenadas verificadas antes de ativar o mapa.
7. Configurar e validar o painel administrativo local; depois integrar ao RAG apenas dados aprovados e fontes revisadas.
