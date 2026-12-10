# Pesquisa de LLMs locais

**Data da pesquisa: 5 de dezembro de 2026**

## O que é rodar uma LLM localmente

Rodar uma LLM localmente significa baixar os arquivos do modelo e processar as perguntas no próprio computador. Isso pode reduzir o envio de conversas a serviços externos, mas exige memória, espaço e capacidade de processamento. O desempenho depende do tamanho, da quantização, do contexto e do hardware. Os requisitos publicados podem variar conforme o programa usado.

## Ferramentas para executar

| Ferramenta | O que faz | Sistemas operacionais | Instalação em uma linha |
|---|---|---|---|
| [Ollama](https://ollama.com/) | Baixa e executa modelos por linha de comando e oferece uma API local para aplicações. | Windows 10 ou mais recente, macOS e Linux. | Windows/PowerShell: `irm https://ollama.com/install.ps1 \| iex`; macOS/Linux: `curl -fsSL https://ollama.com/install.sh \| sh`. |
| [LM Studio](https://lmstudio.ai/) | Aplicativo gráfico para localizar, baixar, conversar com modelos e servir uma API local. | macOS com Apple Silicon, Windows x64/ARM e Linux x64/ARM64. | Baixe o instalador correspondente no [site oficial](https://lmstudio.ai/) e abra-o; no Linux, a distribuição é AppImage. |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Biblioteca e ferramentas de inferência local, com suporte a vários hardwares e modelos no formato GGUF. | Windows, macOS e Linux, entre outros. | Windows/PowerShell: `irm https://llama.app/install.ps1 \| iex`; macOS/Linux: `curl -LsSf https://llama.app/install.sh \| sh`. |

## Modelos disponíveis

Os tamanhos abaixo são parâmetros do modelo. Quando indicado, o tamanho do arquivo é o download quantizado listado pelo Ollama; ele **não** equivale à RAM/VRAM total necessária durante a execução.

| Modelo | Empresa | Tamanhos disponíveis | Licença | Suporte a português | Requisito aproximado de memória (RAM/VRAM) |
|---|---|---|---|---|---|
| Qwen3.5 | Alibaba, equipe Qwen | 0,8B, 2B, 4B, 9B, 27B, 35B-A3B e 122B-A10B; a família também inclui tamanhos maiores. | Apache 2.0 nos pesos oficiais Qwen3.5 consultados. Conferir a licença do arquivo escolhido. | A equipe declara suporte a 201 idiomas e dialetos; a página consultada não enumera português separadamente. | Não encontrado como requisito oficial para os tamanhos pequenos. Como referência de armazenamento, os downloads quantizados no Ollama ocupam cerca de 2,7–3,1 GB (2B) e 3,3–4,0 GB (4B); a memória de execução é maior e depende do contexto. |
| Gemma 4 | Google DeepMind | E2B, E4B, 12B, 26B-A4B e 31B. E2B/E4B indicam parâmetros efetivos; a quantidade total inclui embeddings. | Apache 2.0, conforme a ficha de modelo oficial. | A visão geral oficial declara suporte a mais de 140 idiomas, mas não enumera cada idioma. Não encontrei confirmação específica para português brasileiro. | Para inferência em Q4_0: E2B, aproximadamente 2,9 GB; E4B, 4,5 GB; 12B, 6,7 GB; 26B-A4B, 14,4 GB; 31B, 17,5 GB de memória GPU/TPU. A estimativa oficial inclui 20% para carregamento, mas não inclui o custo adicional do contexto nem do software. |
| gpt-oss | OpenAI | 20B e 120B (21B e 117B parâmetros totais, respectivamente). | Apache 2.0, sujeita à política de uso do gpt-oss. | Sim. A ficha técnica oficial inclui avaliação em português. | 20B: aproximadamente 16 GB de VRAM com MXFP4; 120B: pelo menos 60 GB de VRAM ou várias GPUs. Com BF16, o 20B pode precisar de cerca de 48 GB. |

## Recomendação para o meu projeto

O projeto precisa responder em português sobre Maués, citar fontes da web e depois apresentar o resultado por voz e animação. A LLM local pode redigir a resposta, mas a busca, a seleção e a citação das fontes precisam ser implementadas pela aplicação; instalar um modelo, sozinho, não atualiza informações da cidade.

1. **Qwen3.5 2B** — Melhor ponto inicial para testar em um computador modesto. A família declara cobertura multilíngue ampla, tem licença Apache 2.0 e o download quantizado de referência é menor que o modelo 4B. **Prós:** menor arquivo entre as opções recomendadas e fácil de experimentar com Ollama. **Contras:** memória total de execução não foi publicada na fonte consultada; a qualidade em português brasileiro e expressões de Maués precisa ser avaliada com perguntas reais.
2. **Gemma 4 E2B** — Alternativa compacta e projetada para execução em dispositivos menores; a Google publica uma estimativa de memória Q4_0 de 2,9 GB para a carga do modelo. **Prós:** memória-base documentada e licença Apache 2.0. **Contras:** não encontrei confirmação oficial específica de português; contexto e o restante do aplicativo aumentam a memória necessária.
3. **gpt-oss-20B** — Opção para comparação se houver GPU com aproximadamente 16 GB de VRAM. A ficha oficial mede o modelo em português. **Prós:** suporte avaliado em português, licença Apache 2.0 e requisitos publicados. **Contras:** não é a primeira escolha para hardware modesto; a estimativa de 16 GB é para VRAM com MXFP4 e não representa todo computador com 16 GB de RAM.

**Sugestão de validação:** comparar Qwen3.5 2B e Gemma 4 E2B com o mesmo conjunto de perguntas sobre história, cultura, eventos e contatos de Maués. Medir acerto factual, qualidade do português brasileiro, tempo de resposta e se a aplicação apresenta os links das fontes consultadas. Escolher o modelo só depois desse teste e de conferir o hardware disponível.

## Fontes

- [Ollama — download e instalação](https://ollama.com/download)
- [Ollama — biblioteca de modelos Qwen3.5 e tamanhos de download](https://ollama.com/library/qwen3.5)
- [Qwen — repositório oficial, modelos e cobertura de idiomas](https://github.com/QwenLM/Qwen3.5)
- [Qwen3.5 2B — ficha oficial e licença Apache 2.0](https://huggingface.co/Qwen/Qwen3.5-2B)
- [Google Gemma — visão geral, tamanhos e requisitos de memória](https://ai.google.dev/gemma/docs/core)
- [Google Gemma — suporte a idiomas](https://ai.google.dev/gemma/docs?hl=pt-BR)
- [Google Gemma 4 — ficha oficial do modelo e licença](https://gemma.ai/models/gemma-4/model-card/)
- [LM Studio — documentação e sistemas operacionais](https://lmstudio.ai/docs/app)
- [LM Studio — requisitos do sistema](https://lmstudio.ai/docs/app/system-requirements)
- [llama.cpp — instalação rápida e execução local](https://github.com/ggml-org/llama.cpp)
- [OpenAI — ficha oficial de gpt-oss e avaliação em português](https://openai.com/pt-BR/index/gpt-oss-model-card/)
- [OpenAI — execução de gpt-oss com Transformers e memória](https://developers.openai.com/cookbook/articles/gpt-oss/run-transformers)
