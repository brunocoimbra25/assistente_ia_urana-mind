# Melhorias pendentes

O comando GitHub CLI (`gh`) não está instalado neste ambiente; as melhorias ficam registradas aqui, em vez de Issues.

## 1. Repetir a regressão conversacional de 15 casos

**Descrição:** iniciar Ollama e backend, executar os casos na ordem e revisar as respostas classificadas como “Revisar”. A última regressão real foi anterior às correções do roteador e teve 9 aprovações e 6 falhas.
**Prioridade:** alta. **Impacto:** alto. **Esforço:** baixo a médio.
**Evidência:** a suíte automatizada atual passou em 40/40 testes, mas esses testes não substituem as conversas com o modelo local.

## 2. Revalidar desempenho de texto e voz

**Descrição:** medir os tempos com o Ollama e hardware do autor, além do início real da fala em pelo menos 20 respostas. Os valores publicados são da execução histórica e não foram repetidos após as mudanças.
**Prioridade:** alta. **Impacto:** alto. **Esforço:** médio.
**Evidência:** Ollama local não estava acessível durante esta revisão; meta de fala segue não medida.

## 3. Validar interface com pessoas e aparelhos reais

**Descrição:** aplicar roteiro com 3 a 5 colegas; conferir 360×640, zoom 200%, teclado, leitor de tela, microfone e estados de erro em aparelho real; atualizar capturas quando possível.
**Prioridade:** média. **Impacto:** alto. **Esforço:** médio.
**Evidência:** testes automatizados e medição dos pares principais de contraste passam, mas não substituem avaliações manuais e participantes.

## 4. Ampliar o catálogo e conectar ao RAG

**Descrição:** obter fontes confirmadas e coordenadas verificadas para turismo, alimentação e comércio; depois integrar os registros aprovados ao contexto RAG. Preservar registros pendentes ocultos.
**Prioridade:** média. **Impacto:** alto. **Esforço:** alto.
**Evidência:** o catálogo local somente leitura serve respostas e páginas para fatos/serviços confirmados; não há locais com coordenadas verificadas em todas as categorias, e o RAG ainda não lê o catálogo estruturado.

## 5. Revisar acessibilidade visual e segurança para publicação

**Descrição:** conferir contraste também nos estados de foco, hover e erro, realizar teste manual de acessibilidade, configurar HTTPS e revisar a privacidade antes de expor a aplicação publicamente.
**Prioridade:** média. **Impacto:** alto. **Esforço:** médio.
**Evidência:** `assistente/testes/verificar_contraste.py` mediu os pares principais; os testes de leitor de tela, acessibilidade manual e publicação HTTPS estão pendentes.
