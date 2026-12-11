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

Para respeitar a regra de que o texto do usuário não saia da máquina, as perguntas são respondidas somente com a cópia local da base. Um comando manual separado pode baixar fontes HTTPS de domínios institucionais previamente aprovados e gravar extrações em `assistente/base_conhecimento/pendentes/`. Essa coleta não envia perguntas, áudios ou histórico e não atualiza a base ativa nem o índice. O autor revisa cada item e aprova explicitamente as informações antes de paráfrases, citações e reindexação. Não há coleta automática em segundo plano nem busca ao vivo durante a conversa.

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
| Voz de saída | Web Speech API do navegador, selecionando apenas voz `pt-BR` com `localService` verdadeiro | A síntese ocorre no dispositivo e não envia o texto ao backend. A disponibilidade depende do navegador e das vozes instaladas; sem voz local pt-BR, o site mantém o texto e avisa. |
| Animação | CSS e JavaScript no navegador | Localmente, sincronizada com os estados ouvindo, preparando e falando; sem serviço externo. |

**Instalação inicial proposta:** instale o Ollama e execute `ollama pull qwen3.5:2b` e `ollama pull nomic-embed-text-v2-moe`. Crie um ambiente virtual Python e instale as dependências de `assistente/backend/requirements.txt`. Compile `whisper.cpp` conforme as instruções oficiais e baixe o modelo multilíngue `base`. Para áudio de resposta, instale uma voz brasileira no sistema/navegador; o site não baixa nem envia voz automaticamente. A API ficará disponível somente no computador, por exemplo em `http://127.0.0.1:8000`; o Ollama usa `http://localhost:11434`. [Documentação do FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/)

O limite de dez perguntas por quatro horas usa um identificador aleatório no `localStorage` para compartilhar o contador entre abas; o servidor mantém contador e estado mínimo somente na memória do processo, sem guardar o texto das perguntas. Se o backend reiniciar, esse limite temporário reinicia antes das quatro horas; persistir o prazo após reinicialização exigiria nova decisão de privacidade. O banco usado pelo assistente será aberto para leitura, e os dados de teste serão fictícios.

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

A escolha tem limites. O autor informou 16 GB de RAM e placa “GEFORCE RTX 305”, 6 GB. O nome foi mantido exatamente como informado, sem presumir que seja outro modelo. A lista oficial do Ollama informa tamanho dos arquivos, mas não garante memória de execução ou tempo de resposta para esse hardware. O `qwen3.5:2b` e contexto curto são uma hipótese inicial; a meta de cinco segundos só poderá ser comparada depois de medir o fluxo completo no equipamento. Se necessário, testar `qwen3.5:0.8b` e avaliar a qualidade antes da troca.

Em 10/12/2026 foi medida uma bateria local de 20 perguntas com RAG e `qwen3.5:2b`, após limitar a recuperação aos dois trechos mais relevantes e criar respostas diretas para três perguntas sobre fatos exatos: média de 5,59 segundos, P90 de 10,62 segundos e 8/20 respostas de texto em até cinco segundos. Todas as respostas incluíram metadados de fontes. O cronômetro termina quando o backend devolve o texto; não mede transcrição, interface nem início do áudio. Portanto, a meta de 90% de respostas faladas em até cinco segundos não foi atingida. Na revisão manual da segunda rodada de dez casos, as dez respostas corresponderam ao esperado.

Também foi instalado e comparado `qwen3.5:0.8b`: a bateria teve média de 8,70 segundos, P90 de 11,06 segundos e 0/20 em até cinco segundos. As respostas apresentaram mais desvios de escopo e lacunas; o modelo padrão permanece `qwen3.5:2b`. Os dois modelos são locais, mas o teste não demonstra que a GPU acelere todos os caminhos igualmente. A otimização ainda precisa ser trabalhada.

As fontes podem ser atualizadas sem transmitir perguntas: o responsável seleciona fontes públicas, importa seus conteúdos para o acervo local e registra URL e data. O primeiro lote contém oito recortes de páginas oficiais de IBGE, Prefeitura de Maués, SEMA/AM, Amazonastur e legislação estadual, com seus anos de referência identificados. A cópia não é uma busca ao vivo; quando a fonte não estiver atualizada ou não houver contexto suficiente, o assistente deve declarar a limitação em vez de inventar.

## Canais previstos

- **Canal principal:** site responsivo, com entrada por texto e voz e resposta em texto, áudio e animação.
- **Demonstração:** navegador, FastAPI, Ollama, Chroma, SQLite, arquivos e componentes de voz no mesmo computador.
- **Acesso pelo celular:** o layout é responsivo. Na demonstração, HTTP fica limitado a 127.0.0.1; para usar no celular pela rede ou publicar publicamente, configurar HTTPS e revisar a arquitetura antes de disponibilizar.
- **Publicação pública:** não faz parte da configuração local inicial. Publicar o site em servidor remoto alteraria o limite de privacidade e exigiria nova decisão de arquitetura, HTTPS e revisão de dados antes de habilitar.

## Riscos e como reduzir

| Risco | Como reduzir |
|---|---|
| Alucinação | Responder apenas com trechos recuperados pela consulta; registrar fonte, título, URL e data; não completar lacunas com conhecimento próprio do LLM. Se o contexto não bastar, dizer que não conseguiu confirmar e oferecer o handoff público definido em `04_FLUXOS.MD`. |
| Privacidade e LGPD | Não pedir CPF, senha, telefone ou outros dados sensíveis. Não armazenar histórico ou texto de pergunta. Enviar ao Ollama somente dados locais; usar apenas dados fictícios nos testes. Não encaminhar texto, áudio ou histórico a APIs externas. |
| Desempenho | Começar com `qwen3.5:2b`, contexto de 4.096 tokens e trechos curtos. Medir o tempo total, inclusive voz. Se exceder memória ou a meta, comparar `qwen3.5:0.8b`, transcrição `base` e processamento sequencial de embeddings e geração. |
| Base desatualizada | O autor do projeto será responsável por revisar fontes públicas e atualizar a cópia local antes de divulgar respostas sobre atualidades e eventos. A periodicidade permanece **A PREENCHER**; em toda resposta, mostrar a referência de data e ano recuperada e avisar quando ela não estiver disponível ou atualizada. |
| Dependência do Ollama | Verificar a disponibilidade do serviço antes da consulta. Se estiver fora do ar ou exceder o tempo de espera, informar que não conseguiu processar a resposta, permitir nova tentativa e oferecer os canais públicos de `04_FLUXOS.MD`; nunca trocar silenciosamente por LLM de nuvem. |
| Dependência de arquivo/conector | Se PDF, planilha, SQLite ou API simulada falhar, registrar a falha sem gravar pergunta ou dado pessoal, não inventar o conteúdo e oferecer nova tentativa ou handoff público. |
| Privacidade ao usar celular | Na demonstração, manter navegador e backend no mesmo computador. Não expor FastAPI ou Ollama à Internet; acesso por outro dispositivo na rede local só após revisão e autorização. |
| Atualização de fonte pública | Manter uma lista de fontes HTTPS permitidas e um hash da última cópia aprovada. Guardar mudanças em pasta ignorada até a revisão do autor; não enviar pergunta ou qualquer dado do usuário e não indexar automaticamente. |
