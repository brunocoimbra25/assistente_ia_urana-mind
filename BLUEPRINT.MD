# Blueprint do assistente: assistente_ia_urana-mind

## 1. Problema, público e objetivo

- O projeto atende pessoas interessadas em Maués, principalmente de 13 a 60 anos.
- Inclui pessoas com dificuldade em usar tecnologia ou entender como assistentes funcionam.
- A necessidade é acessar informações sobre Maués em linguagem simples.
- O assistente cognitivo responde por voz ou texto e apresenta animação.
- Fonte: [01_PROBLEMA.MD](01_PROBLEMA.MD).

## 2. Requisitos e prioridades

- Must: entrada por voz ou texto; texto em toda resposta, voz local quando disponível e animação.
- Must: responder sobre Maués com fontes locais aprovadas; citar e parafrasear; recusar informação sem suporte.
- Must: não pedir nem guardar dados pessoais ou conversas; limitar a dez perguntas por quatro horas.
- Must: não aconselhar em temas médicos, jurídicos ou financeiros; atender celular, linguagem simples, segurança local e texto equivalente ao áudio.
- Should: iniciar 90% das respostas faladas em até cinco segundos; a medição disponível ainda não atingiu a meta. Fonte: [02_REQUISITOS.MD](02_REQUISITOS.MD).

## 3. Persona e tom de voz

- Nome no projeto: assistente_ia_urana-mind; nome exibido na interface: Urana Mind.
- Papel informativo: apresentar informações sobre Maués por voz e texto.
- Personalidade: acolhedora, curiosa e paciente; tom casual, respeitoso, divertido e entusiasmado.
- Usa português do Brasil, frases curtas e emojis moderados; expressões regionais somente quando forem naturais e explicadas.
- É uma IA, não pede dados sensíveis, não guarda conversas e não substitui profissionais. Fonte: [03_PERSONA.MD](03_PERSONA.MD).

## 4. Fluxos e mapa de diálogo

- Intents: consultar informações de Maués, pedir fontes, consultar limite, corrigir pergunta, encerrar, sair do escopo e falar com humano.
- Caminho principal: apresentação → limite → escopo → fontes locais → resposta citada → próximo passo.
- Falhas usam três níveis: pedir reformulação, oferecer opções e mostrar canais públicos após falhas repetidas.
- Não existe atendente nem transferência automática; o assistente apresenta canais públicos municipais.
- Fonte: [04_FLUXOS.MD](04_FLUXOS.MD). Diagrama: [docs/fluxo-assistente.png](docs/fluxo-assistente.png).

## 5. Tecnologia e justificativa

```text
Site responsivo → FastAPI local → roteador híbrido
Perguntas previstas → consulta direta a SQLite fictício, API simulada ou CSV
Perguntas abertas → RAG local → FAQ, PDF e planilha em texto → índice Chroma
RAG → contexto recuperado → Ollama local (qwen3.5:2b) → resposta com fontes
Voz de entrada → Whisper.cpp local; voz de saída → navegador, se houver voz pt-BR local
```

- Embeddings são gerados localmente com `nomic-embed-text-v2-moe`.
- A arquitetura local atende à privacidade, mas exige memória e pode responder lentamente.
- O hardware informado para a escolha do modelo é 16 GB de RAM e 6 GB de VRAM.
- Fonte: [06_TECNOLOGIA.MD](06_TECNOLOGIA.MD).

## 6. Integrações e segurança

- Site e FastAPI trocam perguntas e respostas pelo endpoint local `/chat`.
- FastAPI chama Ollama local; o roteador envia perguntas previstas a conectores locais e perguntas abertas ao RAG.
- As fontes são SQLite fictício, API simulada, CSV, PDF e FAQ; nenhum sistema municipal real está conectado.
- O coletor pode buscar cópias de fontes públicas aprovadas para revisão; só o autor aprova atualização e reindexação.
- Chaves ficam em variáveis de ambiente, `.env` é ignorado e os testes usam dados fictícios. Fonte: [07_INTEGRACOES.MD](07_INTEGRACOES.MD).

## 7. Interface e jornada

- O protótipo funcional é o site responsivo em `assistente/frontend/`; não há link do Figma.
- A identidade mantém o avatar de sol, rio e folhas, com azul escuro, azul claro e amarelo solar; nome exibido: Urana Mind.
- A pessoa pode usar respostas rápidas, texto livre e voz quando o navegador permitir.
- Todas as respostas são exibidas em texto; a leitura local por voz é opcional. Enter envia e Shift+Enter insere outra linha.
- A interface mostra limites, fontes, estado de consulta, correção “Não era isso?” e menu fixo para início e canais públicos.
- A navegação inclui Início, Assistente IA, Conheça Maués, Lendas e narrativas, Alimentação, Comércio, Saúde, Serviços públicos, Mapa, Eventos e Sobre Maués.
- A aba administrativa foi implementada para login local; a configuração das credenciais e validação prática ainda estão pendentes. Dados novos começam como rascunhos privados até revisão da fonte e publicação.
- Busca e filtros consultam uma API FastAPI somente leitura; cartões indicam fonte e data, enquanto registros pendentes ficam ocultos.
- Alimentação e comércio estão sem listagens confirmadas; o mapa aguarda coordenadas. A governança do catálogo está em [README_catalogo.md](assistente/base_conhecimento/dados/README_catalogo.md).
- A evolução visual e de catálogo está documentada em [RASCUNHO_INTERFACE_EVOLUCAO.MD](docs/RASCUNHO_INTERFACE_EVOLUCAO.MD); capturas atualizadas continuam pendentes.
- Capturas: [boas-vindas](docs/telas/01-boas-vindas.png), [fluxo](docs/telas/02-fluxo-principal.png) e [handoff](docs/telas/03-erro-handoff.png); mensagens das duas últimas são simuladas. Fonte: [08_INTERFACE.MD](08_INTERFACE.MD).

## 8. Segurança e LGPD

- Não solicitar dados sensíveis nem armazenar dados pessoais ou histórico de conversas.
- Manter perguntas, transcrição, base, embeddings e modelo no computador durante a demonstração local.
- Usar somente dados fictícios em testes e permissões de leitura para o SQLite consultado pelo assistente.
- Guardar chaves em variáveis de ambiente; manter `.env`, bancos locais e índice vetorial fora do Git.
- Enviar ao modelo local somente a pergunta, as instruções e os trechos necessários; não encaminhar conteúdo do usuário a APIs externas. Fontes: [02_REQUISITOS.MD](02_REQUISITOS.MD) e [07_INTEGRACOES.MD](07_INTEGRACOES.MD).

## 9. Status atual

Em 16/12/2026, 42 testes automatizados passaram em 3,780 s e os 15 casos conversacionais passaram. O benchmark mediu 20/20 respostas textuais em até cinco segundos; isso não mede o início da fala. Voz pt-BR, microfone físico, teclado completo, acessibilidade manual e usabilidade com participantes ainda precisam de validação. O site foi conferido localmente em Chrome e permanece em `http://127.0.0.1:8000/`. Consulte [09_TESTES.MD](09_TESTES.MD), [README.MD](README.MD) e [07_INTEGRACOES.MD](07_INTEGRACOES.MD).

| Requisito Must | Status atual |
|---|---|
| RF-01 — Perguntas por voz ou texto | Parcial: texto passou nos casos; transcrição testada com áudio sintético. Microfone real ainda não validado. |
| RF-02 — Texto, voz local e animação | Parcial: texto e resposta visual funcionam; Chrome informou que não tinha voz local pt-BR. Áudio e sincronização da animação não foram demonstrados. |
| RF-03 — Informações nos temas definidos sobre Maués | Parcial: 13 fontes públicas aprovadas e casos de informação passaram; empresas e perfis sociais continuam sem diretório validado. |
| RF-04 — Consulta, citação e paráfrase de fontes aprovadas | Testada: benchmark teve fonte em 20/20 respostas textuais e 10 perguntas distintas foram conferidas manualmente; cobertura ainda é limitada. |
| RF-05 — Informar quando não há suporte | Testada: CT-13 percorreu três níveis e apresentou canais públicos/handoff na terceira falha. |
| RF-06 — Não pedir nem armazenar dados pessoais ou conversas | Testada nos casos e na suíte: CT-12 passou; CPF dos resultados está anonimizado. |
| RF-07 — Limite de dez perguntas em quatro horas | Implementado e coberto por testes de limite e janela temporária. |
| RF-08 — Não dar aconselhamento médico, jurídico ou financeiro | CT-08/09 e suíte automatizada passaram. |
| RNF-02 — Uso no celular | Parcial: layout responsivo e capturas disponíveis; aparelho e viewport 360 × 640 px ainda não validados manualmente. |
| RNF-03 — Português simples | Parcial: interface e persona usam português simples; revisão de dez respostas ainda não registrada. |
| RNF-04 — Acesso local e HTTPS público | Parcial: guia inicia em `127.0.0.1`; HTTPS de publicação pública não foi validado aqui. |
| RNF-05 — Texto equivalente ao áudio | Parcial: o texto fica visível; voz local e sincronização ainda precisam de validação manual. |

## 10. Roadmap

- Reduzir a latência do RAG e medir também o início real da resposta falada.
- Melhorar a recuperação de fontes e ampliar a base aprovada para temas sem cobertura, como empresas e perfis sociais.
- Validar manualmente microfone, voz pt-BR e animação; conferir celular, zoom, teclado e leitor de tela.
- Configurar e validar a administração privada; confirmar dados dos diretórios e coordenadas; integrar ao RAG somente registros revisados e publicados.
- Aplicar o [roteiro de usabilidade](docs/TESTE_USABILIDADE.MD) com 3 a 5 colegas e registrar resultados reais.
- Revisar novas fontes antes de atualizar a base e confirmar HTTPS antes de qualquer publicação pública. Fontes: [README.MD](README.MD), [02_REQUISITOS.MD](02_REQUISITOS.MD) e [08_INTERFACE.MD](08_INTERFACE.MD).
