# assistente_ia_urana-mind

## Nome e objetivo

O **assistente_ia_urana-mind** é um assistente cognitivo que ajuda pessoas de 13 a 60 anos a conhecer Maués com perguntas por voz ou texto, respostas simples fundamentadas em fontes locais e interface responsiva com animação.

## Arquitetura

```text
Site responsivo
  → FastAPI e roteador híbrido
    ├─ Intents previsíveis → consulta local a SQLite, API simulada ou CSV
    └─ Pergunta aberta → RAG local (FAQ, PDF, planilha e Chroma)
         → Ollama local (qwen3.5:2b)
  → Texto + voz pt-BR local do navegador (se instalada) + animação
Entrada por voz → Whisper.cpp local → texto revisado pelo usuário
```

As perguntas e gravações ficam no computador durante a demonstração. O modelo só deve responder fatos sobre Maués com apoio de fontes revisadas e aprovadas. A base textual e o índice local foram atualizados: oito fontes oficiais aprovadas, 11 arquivos e 39 trechos. Empresas e perfis sociais continuam sem diretório validado.

## Documentos do projeto

- [Problema e público-alvo](01_PROBLEMA.MD)
- [Requisitos](02_REQUISITOS.MD)
- [Persona do assistente](03_PERSONA.MD)
- [Fluxos de conversação](04_FLUXOS.MD) · [diagrama do fluxo](docs/fluxo-assistente.png)
- [Pesquisa sobre LLMs locais](docs/PESQUISA_LLMS_LOCAIS.MD)
- [Tecnologia](06_TECNOLOGIA.MD)
- [Integrações](07_INTEGRACOES.MD)
- [Instruções do assistente](assistente/instrucoes.md)
- [Como rodar localmente](assistente/COMO_RODAR.md)

## Como rodar

Siga o [guia de execução](assistente/COMO_RODAR.md) para preparar Python, Ollama e Whisper.cpp, gerar o índice local, iniciar o FastAPI em `127.0.0.1` e abrir o site.

Para executar os testes fictícios:

```powershell
python -m unittest discover -s assistente\testes -v
```

## Status atual

- Backend FastAPI, roteador, RAG, conectores fictícios e interface web implementados.
- Coletor local de fontes institucionais implementado: cria lotes em `base_conhecimento/pendentes/` para revisão; não altera os dados ativos nem o índice automaticamente.
- Última coleta: 6 das 8 fontes aprovadas foram extraídas; o autor aprovou e incorporou os itens A–F. As duas páginas do IBGE responderam HTTP 403 e não trouxeram atualização.
- Entrada por texto e transcrição local com Whisper.cpp implementadas.
- Voz de saída usa a voz pt-BR local disponível no navegador; a reprodução e sincronização visual ainda precisam de validação manual neste computador. Sem voz compatível, o texto continua disponível.
- 25 testes automatizados passaram; todos usam dados fictícios e não chamam serviços externos.
- Oito recortes oficiais foram aprovados para a base local. Respostas sobre empresas, perfis sociais e fatos sem fonte recuperada devem continuar recusadas.
- RAG indexado localmente: 11 arquivos, 39 trechos e 8 fontes aprovadas com URL.
- Benchmark atual com RAG + respostas diretas locais (`qwen3.5:2b`): média 5,59 s, P90 10,62 s e 8/20 respostas de texto até 5 s. A medição termina na resposta do backend e não inclui o início do áudio; a meta de 90% falados até 5 s não foi atingida.
- Revisão manual da segunda série de 10 respostas: 10/10 corretas após respostas estruturadas para produção, evento e narrativas. O comparativo `qwen3.5:0.8b` teve mais desvios e não substituiu o modelo padrão.
- Ainda faltam validação manual da voz/animação no navegador e teste de usabilidade com cinco participantes reais.
- Nenhuma integração está em produção.

## Próximas etapas

1. Melhorar recuperação do dado estadual de toneladas e voltar a avaliar precisão depois de cada mudança.
2. Reduzir a latência do fluxo RAG+LLM; a bateria atual excedeu o limite de 5 s.
3. Testar manualmente microfone, voz pt-BR local e animação em navegador compatível.
4. Revisar UI/UX em celular e desktop e confirmar HTTPS antes de qualquer publicação pública.
5. Fazer testes conversacionais com cinco participantes e medir as metas SMART de `02_REQUISITOS.MD`.
6. Revisar os lotes do coletor antes de aprovar e acrescentar qualquer atualização à base.
7. Ampliar e revisar a base local para empresas, perfis sociais e outros fatos ainda sem fonte validada.
