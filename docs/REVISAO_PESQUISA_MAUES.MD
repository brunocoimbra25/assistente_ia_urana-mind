# Revisão da pesquisa sobre Maués

Documento-fonte revisado: `Urana_Mind_Pesquisa_Maues_AM.docx` (pesquisa indicada como realizada em 15/12/2026). Esta revisão separa fatos confirmados em fontes institucionais, informações parciais e dados que não devem ser publicados ainda. Após aprovação do autor, os registros CNES e demais fatos institucionais aprovados foram incorporados ao catálogo.

## Resultado por seção do documento

| Seção | Resultado da verificação | Tratamento no projeto |
|---|---|---|
| Identificação e estatísticas | Código IBGE 1302900, gentílico maueense, área 39.973,673 km² (2025), população censitária 61.204 (2022), densidade 1,53 hab./km² (2022), estimativa 67.021 (2026), IDHM 0,588 (2010) e PIB per capita de R$ 11.370,28 (2023) constam no IBGE. Cada indicador precisa manter seu ano. | Os cinco indicadores adicionais foram aprovados e confirmados no seed; todos mantêm seu ano de referência. Valores existentes continuam identificados pelo ano. Não incluí CEP geral nem coordenadas da sede sem fonte institucional adequada. |
| História, identidade e cultura | A Câmara registra a criação de Luséa por decreto provincial em 25/06/1833. A Lei 15.216, de 22/09/2025, reconhece Maués como Capital Nacional do Guaraná. Vínculos Sateré-Mawé e manifestações culturais aparecem em fontes de contexto, mas frases generalizantes sobre toda a população/cultura precisam de revisão cuidadosa e fonte específica. | Mantidos os dois fatos documentais já cadastrados. Afirmações culturais mais amplas ficam fora do catálogo até confirmação de fonte primária ou institucional apropriada. |
| Turismo e atrativos | Amazonastur e documentos oficiais mais antigos citam Ponta da Maresia, Antártica e Ilha de Vera Cruz; isso confirma nomes em registros históricos, não acesso, segurança, estrutura, coordenadas ou condições atuais. A lista de museus, praça, obelisco, igreja, letreiro, Casa Faraco, Liceu, Amaná e Salto não foi confirmada integralmente em fonte atual que comprove visitação. | Os candidatos existentes continuam pendentes; o registro já confirmado da Ponta da Maresia só afirma que o nome foi citado, sem prometer visitação. Não foram importadas coordenadas nem fotos. |
| Imagens | Os endereços de imagens do DOCX não estabelecem por si só autoria, licença, permanência ou autorização. | Nenhuma imagem foi copiada para o site. Usar apenas imagem própria ou com licença/autorização documentada. |
| Alimentação | Praça de Alimentação, Pizzaria do Rei e Sabor do Campo aparecem em diretórios, mas não foi possível confirmar com fonte própria atual os endereços, telefones, horários ou funcionamento. | Permanecem como cadastros pendentes; não exibir na assistente. Telefones e horários do documento foram descartados como não verificados. |
| Comércio | O documento fornece categorias, sem estabelecimentos confirmados. | Nenhum estabelecimento criado. As categorias vazias não significam que não existam comércios em Maués. |
| Saúde | A lista municipal do CNES apresenta 67 nomes e códigos. Para o Hospital de Maués Dona Mundiquinha (CNES 2018144), a ficha consultada informa endereço, telefone e registro de atendimento contínuo; cadastro não confirma disponibilidade em tempo real. | Os 67 nomes e códigos foram incluídos no catálogo e em CSV para o RAG. A lista municipal confirma apenas a presença cadastral; não foram inferidos funcionamento, endereço, telefone, horário ou disponibilidade. Nenhuma orientação clínica foi importada. |
| Serviços públicos | A Prefeitura publica a sede na Rua Quintino Bocaiúva, 283, Centro, CEP 69.190-045. A página da Associação Amazonense de Municípios diverge no número (248), então prevalece a página atual da Prefeitura para a sede; telefone de diretório não foi confirmado. A Ouvidoria publica e-mail institucional e horários próprios. O SAAE e a Câmara publicam canais institucionais. Um PDF oficial da SEMED publica e-mail institucional e endereço. | Ouvidoria, SAAE, Câmara e SEMED foram aprovados e incluídos com contatos institucionais; não foram adicionados nomes ou e-mails pessoais de servidores. Prefeitura e secretarias já cadastradas permanecem conforme as fontes oficiais consultadas. |
| Eventos | Fontes oficiais registram Festa do Guaraná e Festival de Verão em 2025; Amazonastur registra a Ponta da Maresia para uma edição do Festival de Verão. Isso é histórico e não confirma a próxima data. | Eventos permanecem identificados como registros históricos de 2025, sem data futura. Datas de edições passadas não foram reaproveitadas como agenda atual. |
| Mapa e coordenadas | As coordenadas do documento não foram confirmadas em cadastro geográfico oficial consultado. Coordenadas de praia/estabelecimento também não foram validadas. | Nenhum marcador novo foi criado. O mapa não deve sugerir localização precisa até validação. |
| Modelo de dados e lacunas | O esquema sugerido no DOCX é compatível com o catálogo local já criado. A própria pesquisa registra falta de confirmação de contatos, horários, estabelecimentos e informações de comunidades. | Mantido o esquema atual; campos desconhecidos ficam vazios. Não foram criados dados fictícios. |

## Registros incorporados após aprovação

Os itens abaixo foram aprovados pelo autor e promovidos no `catalogo_seed.json` para `status: confirmado`. A SEMED foi mesclada à ficha existente para evitar duplicação.

| Grupo | Conteúdo incluído | Fonte | Observação |
|---|---|---|---|
| Dados municipais | Gentílico, área territorial, estimativa populacional, IDHM e PIB per capita, sempre com ano de referência. | [IBGE — Maués](https://www.ibge.gov.br/cidades-e-estados/am/maues.html); [IBGE — estimativas populacionais](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao.html) | Aprovados e publicados no catálogo; indicadores têm anos distintos. |
| Hospital | Correção da nota da fonte CNES para a atualização exibida em 27/09/2026. | [CNES — Hospital de Maués, CNES 2018144](https://cnes2.datasus.gov.br/Mod_Conjunto.asp?VCo_Unidade=1302902018144) | Telefone/endereço do DOCX divergem. Usar o registro CNES e confirmar antes de deslocamento. |
| Ouvidoria | E-mail institucional, endereço e horários publicados. | [Prefeitura — Ouvidoria](https://www.maues.am.gov.br/ouvidoria/) | Aprovado e publicado; horário eletrônico e presencial são diferentes. |
| SAAE | Endereço e telefones institucionais publicados. | [SAAE — atendimento via WhatsApp](https://saaemaues.am.gov.br/atendimento-via-whatsapp/) | Aprovado e publicado; horários/e-mail não foram incluídos. |
| Câmara | Endereço, e-mail institucional e expediente publicados. | [Câmara Municipal de Maués](https://maues.camaramunicipal.org/) | Aprovado e publicado; e-mail geral da instituição. |
| SEMED | E-mail institucional e endereço publicados em documento oficial de 2026. | [Prefeitura — resultado oficial do PSS SEMED 2026](https://www.maues.am.gov.br/wp-content/uploads/2026/03/RESULTADO-FINAL-DO-PSS-No-01.2026-%E2%80%93-SEMED-RETIFICADO.pdf) | Aprovado e mesclado à ficha existente; dados pessoais do documento não foram copiados. |
| Estabelecimentos de saúde | 67 nomes e identificadores cadastrados no CNES municipal; 59 registros novos e 8 fichas existentes enriquecidas com os códigos. | [CNES — estabelecimentos de saúde de Maués](https://cnes2.datasus.gov.br/Lista_Es_Municipio.asp?NomeEstado=AMAZONAS&VCodMunicipio=130290&VEstado=13) | O cadastro confirma a listagem, não o funcionamento atual, endereço, telefone, horário ou disponibilidade. Dados também estão em `assistente/base_conhecimento/planilha/estabelecimentos_saude_cnes.csv` para ingestão no RAG. |

## Fontes usadas para checagem

- [IBGE — Cidades e Estados: Maués](https://www.ibge.gov.br/cidades-e-estados/am/maues.html)
- [IBGE — Estimativas da população](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao.html)
- [Prefeitura de Maués — sede e atendimento](https://www.maues.am.gov.br/prefeitura/)
- [Prefeitura de Maués — Ouvidoria](https://www.maues.am.gov.br/ouvidoria/)
- [CNES — Hospital de Maués Dona Mundiquinha](https://cnes2.datasus.gov.br/Mod_Conjunto.asp?VCo_Unidade=1302902018144)
- [CNES — estabelecimentos de saúde de Maués](https://cnes2.datasus.gov.br/Lista_Es_Municipio.asp?NomeEstado=AMAZONAS&VCodMunicipio=130290&VEstado=13)
- [Planalto — Lei nº 15.216/2025](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2025/lei/l15216.htm)
- [Câmara Municipal — história e criação do município](https://maues.camaramunicipal.org/pagina/hist-ria-da-c-mara)
- [ICMBio — Plano de Manejo da Flona Amanã, componente socioeconômico](https://www.gov.br/icmbio/pt-br/assuntos/biodiversidade/unidade-de-conservacao/unidades-de-biomas/amazonia/lista-de-ucs/flona-do-amana/arquivos/pm_amana_vol3_anexo_socioeconomia.pdf)
- [Amazonastur — Festival de Verão em Maués, 2023](https://www.amazonastur.am.gov.br/governo-do-am-entrega-servico-de-informacoes-turisticas-em-maues/)
- [Amazonastur — calendário de eventos de 2025](https://www.amazonastur.am.gov.br/wp-content/uploads/2025/09/amazonastur-calendario-eventos-culturais-2025.pdf)
- [SAAE Maués — atendimento institucional](https://saaemaues.am.gov.br/atendimento-via-whatsapp/)
- [Câmara Municipal de Maués — página institucional](https://maues.camaramunicipal.org/)
- [Prefeitura — documento oficial da SEMED, 2026](https://www.maues.am.gov.br/wp-content/uploads/2026/03/RESULTADO-FINAL-DO-PSS-No-01.2026-%E2%80%93-SEMED-RETIFICADO.pdf)

Revisado em 15/12/2026. O autor aprovou os fatos municipais, contatos institucionais e inclusão dos 67 nomes e códigos CNES. Alimentação e comércio sem confirmação permanecem pendentes.
