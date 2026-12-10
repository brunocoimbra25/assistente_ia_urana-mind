# Tecnologia do assistente

## Abordagem escolhida

Será usada uma abordagem híbrida: regras e consultas diretas cuidarão das perguntas previstas; o RAG recuperará trechos da base local para que o modelo escreva respostas somente com suporte nas fontes recuperadas. A aplicação não usará o conhecimento interno do modelo como fonte factual sobre Maués.

```text
Site responsivo
  → Assistente local (FastAPI e roteador de intents)
    ├─ Pergunta prevista → consulta direta e somente leitura
    │    ├─ SQLite fictício
    │    ├─ API simulada local
    │    └─ Planilha CSV/XLSX com campos exatos
    └─ Pergunta informativa → RAG local
         ├─ FAQ em Markdown
         ├─ PDF
         ├─ Planilha convertida em texto
         ├─ Embeddings locais pelo Ollama
         └─ Índice vetorial Chroma em assistente/indice/
              → trechos recuperados + prompt → LLM local pelo Ollama
  → resposta com texto, fontes, voz e animação
```

As perguntas previstas em `04_FLUXOS.MD` — como consultar limite, pedir fontes, corrigir pergunta, encerrar, sair do escopo ou pedir atendimento — passam por regras específicas. Consultas sobre campos bem definidos podem usar o Banco, a API simulada ou a planilha diretamente. Perguntas abertas sobre história, cultura, lendas e temas semelhantes usam RAG. Se os trechos recuperados não bastarem, o assistente informa que não conseguiu confirmar e oferece os canais públicos indicados no fluxo.

Para respeitar a regra de que o texto do usuário não saia da máquina, as fontes públicas serão selecionadas e importadas para uma cópia local da base. A atualização da cópia será feita a partir de endereços previamente definidos, sem encaminhar perguntas ou histórico a buscadores, APIs externas ou serviços de nuvem. A resposta exibirá os links e a data da fonte importada. Isso mantém as fontes rastreáveis, mas não garante busca em tempo real a cada pergunta; a frequência de atualização da base ainda precisa ser definida.

## Plataforma e modelo

| Camada | Tecnologia proposta | Onde roda e como será usada |
|---|---|---|
| Interface | Site responsivo em HTML, CSS e JavaScript, servido pelo FastAPI | No navegador da mesma máquina durante a demonstração. A interface se adapta a telas de celular. |
| Backend e roteador | Python com FastAPI | Localmente. Recebe a pergunta, identifica o caminho previsto, aplica limites e chama o conector direto ou o RAG. |
| LLM | Ollama com `qwen3.5:2b` | Localmente. A página oficial do Ollama lista o arquivo entre aproximadamente 2,7 e 3,1 GB e uma janela de contexto de até 256K; o tamanho do download não é o requisito total de memória em execução. Com 16 GB de RAM e 6 GB de VRAM informados, começar com contexto de 4.096 tokens é uma configuração conservadora a medir, sem garantia de velocidade antes do teste no computador. Se ficar lento ou exceder a memória, comparar com `qwen3.5:0.8b`. [Modelo e tamanhos no Ollama](https://ollama.com/library/qwen3.5) |
| Embeddings | Ollama com `nomic-embed-text-v2-moe` | Localmente. A biblioteca do Ollama o descreve como multilíngue, com cerca de 958 MB e limite de entrada de 512 tokens. O particionamento proposto é de até 400 tokens por trecho, com prefixos de consulta/documento recomendados pelo modelo. [Modelo no Ollama](https://ollama.com/library/nomic-embed-text-v2-moe) |
| Índice vetorial | Chroma com armazenamento persistente | Localmente, em `assistente/indice/`, pasta ignorada pelo Git. A documentação do Chroma oferece `PersistentClient` para gravar e recarregar a base no disco. [Guia do Chroma](https://docs.trychroma.com/docs/usage-guide) |
| Banco de dados | SQLite, consultado em modo somente leitura | Localmente em `assistente/dados/`. Usará somente dados fictícios. O arquivo `.db` gerado fica fora do Git; um script SQL fictício poderá recriá-lo. |
| PDF, planilha e FAQ | `pypdf`, módulo `csv`, `openpyxl` e arquivos Markdown | A leitura e a conversão dos arquivos acontecem localmente. PDFs e FAQ entram no RAG; campos exatos da planilha podem seguir para consulta direta. [pypdf](https://pypdf.readthedocs.io/), [openpyxl](https://openpyxl.readthedocs.io/) |
| API de dados | API simulada em rota local do FastAPI | Localmente, com JSON fictício. `API_EXTERNA_URL` e `API_EXTERNA_KEY` ficam vazios até existir uma integração externa aprovada. Nenhuma pergunta ou dado do usuário será enviado a uma API externa. |
| Voz de entrada | `whisper.cpp`, modelo multilíngue `base` | Localmente. A tabela do projeto informa cerca de 388 MB de memória para o modelo `base`; o tempo real de transcrição depende do computador. [Projeto e memória do whisper.cpp](https://github.com/ggml-org/whisper.cpp) |
| Voz de saída | Piper com uma voz `pt_BR` escolhida após teste | Localmente. O catálogo lista vozes brasileiras, mas cada voz tem sua própria licença. A interface também sempre mostrará o texto equivalente. [Vozes e licenças do Piper](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md) |
| Animação | CSS e JavaScript no navegador | Localmente, ligada ao estado da conversa (ouvindo, aguardando, respondendo e erro), sem serviço externo. |

**Instalação inicial proposta:** instale o Ollama e execute `ollama pull qwen3.5:2b` e `ollama pull nomic-embed-text-v2-moe`. Crie um ambiente virtual Python e instale `fastapi`, `uvicorn`, `ollama`, `chromadb`, `pypdf`, `openpyxl` e `piper-tts`. Compile `whisper.cpp` conforme as instruções oficiais e baixe o modelo multilíngue `base`. A API ficará disponível somente no computador, por exemplo em `http://127.0.0.1:8000`; o Ollama usa `http://localhost:11434`. [Documentação do FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/), [instalação do Piper](https://github.com/OHF-Voice/piper1-gpl)

O limite de dez perguntas por quatro horas guarda apenas o contador temporário no navegador, sem o texto das perguntas. O contexto necessário durante uma conversa fica somente na memória do processo e é descartado ao encerrar a sessão; não será gravado em banco ou log. O banco usado pelo assistente será aberto para leitura, e os dados de teste serão fictícios.

## Comparação das opções

| Critério | Opção A — local com Ollama (escolhida) | Opção B — LLM em nuvem via API |
|---|---|---|
| Utilidade | Combina com a arquitetura aprovada, permite RAG local e mantém o fluxo da conversa no computador. A qualidade e a velocidade do `qwen3.5:2b` para as perguntas do projeto ainda precisam ser medidas. | Permite chamar modelos hospedados sem instalar seus pesos localmente. Qual modelo teria melhor desempenho neste projeto: não encontrado. |
| Custo | Sem cobrança por token ou chamada ao Ollama local. Há custo de energia, armazenamento e tempo para preparar a base. | Cobrança por uso depende do fornecedor e do modelo; preço aplicável: não encontrado. |
| Riscos | Requer instalação e memória local; pode ficar lento, falhar se o Ollama parar ou responder sem suporte se o RAG não for limitado ao contexto. | Depende de Internet, disponibilidade, limites e política do fornecedor; enviar perguntas pode expor dados fora do computador. |
| Privacidade | Usuário, backend, modelo, embeddings e índice permanecem locais, desde que a interface seja aberta no computador anfitrião e nenhuma consulta externa receba o texto do usuário. | A pergunta enviada à API deixa o computador; não atende à regra de privacidade definida para este projeto. |

## Justificativa

A opção local vence em privacidade porque o público pode fazer perguntas sem enviar o texto da conversa a um provedor de LLM. Também atende ao requisito de não guardar histórico: o contador não guarda perguntas e o contexto de execução não é persistido. Não há cobrança por chamada de modelo, o que evita custo variável por conversa.

O site responsivo, as frases curtas, as respostas em áudio com texto equivalente e uma animação simples apoiam o público de 13 a 60 anos, incluindo pessoas com pouca familiaridade com tecnologia. As intents e consultas diretas reduzem passos nas perguntas previsíveis; o RAG busca evidência nos materiais locais para responder perguntas abertas.

A escolha tem limites. O computador informado tem 16 GB de RAM e 6 GB de VRAM, mas a placa de vídeo ainda não foi identificada pelo modelo completo. A lista oficial do Ollama informa o tamanho dos arquivos, não garante memória de execução ou tempo de resposta para este hardware. O `qwen3.5:2b` e contexto curto são uma hipótese inicial; a meta de cinco segundos só poderá ser comparada depois de medir respostas, busca, transcrição e áudio no equipamento. Se necessário, testar `qwen3.5:0.8b` e aceitar menor capacidade após avaliar as respostas.

As fontes podem ser atualizadas sem transmitir perguntas: o responsável seleciona fontes públicas, importa seus conteúdos para o acervo local e registra URL e data. Essa cópia não é uma busca ao vivo; quando a fonte não estiver atualizada ou não houver contexto suficiente, o assistente deve declarar a limitação em vez de inventar.

## Canais previstos

- **Canal principal:** site responsivo, com entrada por texto e voz e resposta em texto, áudio e animação.
- **Demonstração:** navegador, FastAPI, Ollama, Chroma, SQLite, arquivos e componentes de voz no mesmo computador.
- **Acesso pelo celular:** o layout será responsivo. Para preservar a regra estrita de não mover dados de usuário para outro dispositivo, o primeiro uso móvel será no navegador do próprio computador em largura de tela reduzida. Se futuramente a pessoa acessar pelo celular via Wi-Fi local, o conteúdo trafegará entre o telefone e o computador anfitrião dentro da rede local; essa configuração precisa ser validada antes de ser usada.
- **Publicação pública:** não faz parte da configuração local inicial. Publicar o site em servidor remoto alteraria o limite de privacidade e exigiria nova decisão de arquitetura, HTTPS e revisão de dados antes de habilitar.

## Riscos e como reduzir

| Risco | Como reduzir |
|---|---|
| Alucinação | Responder apenas com trechos recuperados pela consulta; registrar fonte, título, URL e data; não completar lacunas com conhecimento próprio do LLM. Se o contexto não bastar, dizer que não conseguiu confirmar e oferecer o handoff público definido em `04_FLUXOS.MD`. |
| Privacidade e LGPD | Não pedir CPF, senha, telefone ou outros dados sensíveis. Não armazenar histórico ou texto de pergunta. Enviar ao Ollama somente dados locais; usar apenas dados fictícios nos testes. Não encaminhar texto, áudio ou histórico a APIs externas. |
| Desempenho | Começar com `qwen3.5:2b`, contexto de 4.096 tokens e trechos curtos. Medir o tempo total, inclusive voz. Se exceder memória ou a meta, comparar `qwen3.5:0.8b`, transcrição `base` e processamento sequencial de embeddings e geração. |
| Base desatualizada | O autor do projeto será responsável por revisar fontes públicas e atualizar a cópia local antes de divulgar respostas sobre atualidades e eventos. A periodicidade permanece **A PREENCHER**; em toda resposta, mostrar a data da fonte recuperada e avisar quando ela não estiver disponível ou atualizada. |
| Dependência do Ollama | Verificar a disponibilidade do serviço antes da consulta. Se estiver fora do ar ou exceder o tempo de espera, informar que não conseguiu processar a resposta, permitir nova tentativa e oferecer os canais públicos de `04_FLUXOS.MD`; nunca trocar silenciosamente por LLM de nuvem. |
| Dependência de arquivo/conector | Se PDF, planilha, SQLite ou API simulada falhar, registrar a falha sem gravar pergunta ou dado pessoal, não inventar o conteúdo e oferecer nova tentativa ou handoff público. |
| Privacidade ao usar celular | Na demonstração, manter navegador e backend no mesmo computador. Não expor FastAPI ou Ollama à Internet; acesso por outro dispositivo na rede local só após revisão e autorização. |
| Atualização de fonte pública | Manter uma lista de fontes permitidas e registrar data de importação; downloads não devem incluir a pergunta ou qualquer dado do usuário. |
