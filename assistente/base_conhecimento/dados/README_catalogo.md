# Catálogo local de Maués

## Uso e fonte dos registros

O catálogo separa estabelecimentos, pontos turísticos, serviços públicos, eventos, fatos municipais, categorias, fontes e histórico de alterações. O banco `assistente/dados/catalogo.db` é criado localmente a partir de `catalogo_schema.sql` e `catalogo_seed.json`; o arquivo SQLite gerado é ignorado pelo Git.

Cada item público precisa ter `status="confirmado"`, uma fonte associada com `status="validada"` e os campos necessários publicados pela fonte. A API de leitura só retorna registros que satisfaçam essas condições. Itens `pendente` são registros de trabalho recebidos no briefing do autor, não fatos verificados; não aparecem no catálogo público nem devem alimentar a IA.

Campos sem confirmação permanecem vazios. Coordenadas não são estimadas. A tela do mapa permanece sem marcadores enquanto não houver latitude e longitude confirmadas. Edições de eventos são históricas até que a fonte confirme outra edição. Horários, telefones e endereços devem ser conferidos na origem antes de cada divulgação.

## Fontes

`sources` mantém título, URL, tipo, data de consulta, observações e estado de validação. A tela mostra a fonte e a data junto com o registro. A busca do catálogo é feita apenas no banco local; ela não consulta a Internet.

## Atualização e governança

O projeto ainda não possui painel administrativo. Para atualizar os dados, o autor revisa a fonte pública, altera o arquivo de seed e a data, aprova a mudança e recria a base. `update_history` registra a carga inicial de registros. Edições posteriores devem registrar entidade, identificador, ação, data, fonte e motivo. Não há edição pública dos dados.

```powershell
python -m assistente.dados.criar_catalogo
```

## Situação do conteúdo

- Confirmados: fatos municipais selecionados em fonte oficial; sede e estrutura municipal; nomes de unidades de saúde listadas no CNES; registro histórico da Praia da Ponta da Maresia e de eventos de 2025.
- Parcialmente confirmados: alguns registros de saúde têm apenas o nome confirmado; os dados cadastrais não garantem serviço disponível ou funcionamento no momento da consulta.
- Pendentes e ocultos: locais, empresas e serviços listados apenas pelo autor, até que uma fonte pública independente confirme cada informação.
- Sem dados confirmados: diretório de alimentação e comércio, coordenadas de mapa, programação futura de eventos, perfis sociais e situação atual de atrações sazonais.
