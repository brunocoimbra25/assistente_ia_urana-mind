# FAQ de desenvolvimento — assistente_ia_urana-mind

Este arquivo contém exemplos para montar e testar a estrutura do RAG. As respostas marcadas "A PREENCHER" não são fatos confirmados e não devem ser exibidas como respostas finais.

## 1. O que é o assistente_ia_urana-mind?

É um assistente de IA planejado para apresentar informações sobre Maués por texto e voz, em linguagem simples, com fontes e uma apresentação animada. Fonte: "01_PROBLEMA.MD" e "02_REQUISITOS.MD".

## 2. Posso fazer perguntas falando ou digitando?

Sim. O projeto prevê entrada por voz e por texto. Fonte: "02_REQUISITOS.MD".

## 3. Sobre quais temas posso perguntar?

O escopo inclui localização, história, mitos, lendas, cultura, atualidades, economia, política, guaraná, festividades, empresas e perfis públicos relacionados a Maués. Fonte: "02_REQUISITOS.MD".

## 4. Onde fica Maués?

A PREENCHER: incluir resposta conferida em fonte adequada, com título, URL e data de consulta.

## 5. Qual é a história de Maués?

A PREENCHER: incluir resumo parafraseado e fonte histórica adequada, com título, URL e data de consulta.

## 6. Quais mitos e lendas são associados a Maués?

As fontes consultadas registram versões do mito Sateré-Mawé sobre a origem do guaraná, a lenda local de Cereçaporanga e a lenda maueense de Anselmo, associado à Cobra Grande. Também há títulos de outras narrativas Sateré-Mawé, mas as páginas consultadas não trazem todos os enredos. A assistente deve atribuir cada versão à fonte, reconhecer que há variações e não inventar as histórias que só aparecem pelo título. Consulte os resumos aprovados em `faq/fontes/sema_mitos_cultura.md`, `lendas_uea_maues.md`, `lendas_plano_cultura_maues.md` e `lenda_anselmo_estudo_maues.md`.

## 7. Quais são as festas e eventos da cidade?

A PREENCHER: incluir nome, período ou data somente após conferência em fonte atualizada. Registrar a data da fonte.

## 8. O que posso saber sobre o guaraná de Maués?

A PREENCHER: incluir informação sustentada por fonte adequada, sem atribuir origem, propriedade ou dado econômico sem confirmação.

## 9. Que informações atuais sobre Maués o assistente pode apresentar?

Somente informações confirmadas por uma fonte adequada, identificada por nome, endereço e data. A frequência de atualização da base ainda está A PREENCHER.

## 10. O assistente pode recomendar empresas ou divulgar perfis sociais?

O projeto prevê informações sobre empresas e perfis públicos que falem de Maués. A lista e os critérios de inclusão estão A PREENCHER; não recomendar nem divulgar perfis sem fonte identificada.

## 11. O assistente guarda minhas perguntas?

Não. O requisito do projeto é não guardar dados pessoais nem histórico de conversas. O contador temporário registra somente a quantidade de perguntas no navegador e expira após quatro horas. Fonte: "02_REQUISITOS.MD".

## 12. Quantas perguntas posso fazer?

Até dez perguntas por navegador em cada período de quatro horas. Ao atingir o limite, será necessário esperar quatro horas para perguntar novamente. Fonte: "02_REQUISITOS.MD".

## 13. O assistente dá conselho médico, jurídico ou financeiro?

Não. Esses assuntos estão fora do escopo. O assistente pode oferecer informações sobre Maués dentro dos limites definidos no projeto. Fonte: "02_REQUISITOS.MD".

## 14. O que acontece quando não há fonte suficiente?

O assistente deve dizer que não conseguiu confirmar a informação, não completar a resposta com suposições e oferecer um próximo passo ou canal público previsto no fluxo. Fonte: "04_FLUXOS.MD".

## 15. Como entro em contato com um órgão municipal?

Consulte os canais institucionais listados em "04_FLUXOS.MD". Confirme telefones e endereços diretamente na fonte oficial antes de apresentá-los ao público.
