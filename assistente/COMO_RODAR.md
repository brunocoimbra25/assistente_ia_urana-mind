# Como rodar o assistente localmente

Use o Windows PowerShell na pasta raiz do repositório. Mantenha o Ollama, o Whisper.cpp, o backend, os arquivos e o índice no mesmo computador.

## 1. Prepare o ambiente Python

Confira o Python instalado e crie um ambiente virtual:

```powershell
python --version
python -m venv assistente\.venv
.\assistente\.venv\Scripts\python.exe -m pip install --upgrade pip
.\assistente\.venv\Scripts\python.exe -m pip install -r assistente\backend\requirements.txt
```

Crie o arquivo local de configuração sem sobrescrever um `.env` existente:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Mantenha os caminhos locais de `WHISPER_CLI_PATH` e `WHISPER_MODEL_PATH` conforme o exemplo. Não preencha nem use uma chave externa para esta demonstração.

## 2. Baixe os modelos do Ollama

Instale o Ollama pelo [site oficial](https://ollama.com/download) se ele ainda não estiver instalado. Abra um novo PowerShell e confira os modelos:

```powershell
ollama list
ollama pull qwen3.5:2b
ollama pull nomic-embed-text-v2-moe
ollama list
```

Se o serviço local não estiver disponível, inicie `ollama serve` em outro PowerShell e mantenha essa janela aberta. Não substitua o Ollama por uma API de nuvem.

## 3. Instale o Whisper.cpp e o modelo de voz

Baixe o pacote Windows x64 do release do Whisper.cpp usado neste projeto e o modelo multilíngue `base`. Guarde os arquivos em `assistente/local/whisper/`, que o Git ignora:

```powershell
$whisperDir = Join-Path $PWD 'assistente\local\whisper'
New-Item -ItemType Directory -Force -Path $whisperDir | Out-Null
$archive = Join-Path $whisperDir 'whisper-bin-x64.zip'
Invoke-WebRequest 'https://github.com/ggml-org/whisper.cpp/releases/download/b5907/whisper-bin-x64.zip' -OutFile $archive
Expand-Archive -LiteralPath $archive -DestinationPath $whisperDir -Force
$modelDir = Join-Path $whisperDir 'models'
New-Item -ItemType Directory -Force -Path $modelDir | Out-Null
$model = Join-Path $modelDir 'ggml-base.bin'
Invoke-WebRequest 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin' -OutFile $model
$expectedSha1 = '465707469ff3a37a2b9b8d8f89f2f99de7299dac'
$actualSha1 = (Get-FileHash -LiteralPath $model -Algorithm SHA1).Hash.ToLowerInvariant()
if ($actualSha1 -ne $expectedSha1) { throw 'O hash do modelo não confere; baixe-o novamente.' }
Remove-Item -LiteralPath $archive -Force
& (Join-Path $whisperDir 'Release\whisper-cli.exe') --version
```

O hash usado para conferir o modelo é o publicado no repositório do Whisper.cpp. [Consulte os modelos e hashes oficiais](https://github.com/ggml-org/whisper.cpp/blob/master/models/README.md). O arquivo de voz fica local e não deve ser enviado ao GitHub.

## 4. Reúna fontes para revisão

Quando quiser procurar atualizações nas fontes institucionais já aprovadas, execute:

```powershell
python -m assistente.backend.coletar_fontes
```

O coletor faz somente requisições HTTPS GET às fontes cadastradas em `fontes_aprovadas.json`, sem enviar perguntas, áudios ou histórico. Ele compara o hash recebido com a última versão aprovada e grava texto extraído para revisão apenas quando não há hash aprovado ou o conteúdo mudou. Os arquivos ficam em `assistente/base_conhecimento/pendentes/<lote>/`, pasta ignorada pelo Git e não lida pelo RAG. A coleta não aprova, não substitui arquivos ativos e não recria o índice. Abra `revisao.md` e os arquivos indicados, revise cada fonte e peça a aprovação do autor antes de resumir qualquer informação para a base ativa.

Depois que o autor aprovar as informações, atualize manualmente o resumo correspondente em `assistente/base_conhecimento/faq/fontes/`, registre a nova data e o novo `sha256_aprovado` em `fontes_aprovadas.json` e gere novamente o índice. Não copie uma fonte para a base ativa antes da aprovação explícita.

## 5. Gere o índice do RAG

Confirme que os dois modelos do Ollama estão acessíveis e gere o índice local:

```powershell
ollama list
.\assistente\.venv\Scripts\python.exe -m assistente.backend.ingest_rag
```

O script recria a coleção local do Chroma. Execute-o novamente depois de alterar fontes já aprovadas. O arquivo `assistente/base_conhecimento/fontes_aprovadas.json` contém oito recortes locais de fontes públicas revisadas, com URL e referência temporal. A coleta de atualizações é manual e exige revisão; o conteúdo nunca é aprovado ou indexado automaticamente.

Crie também o catálogo estruturado, usado pelas páginas de busca do portal:

```powershell
python -m assistente.dados.criar_catalogo
```

O arquivo SQLite gerado fica em `assistente/dados/catalogo.db` e é ignorado pelo Git. A API cria a base automaticamente na primeira consulta, se necessário.

## 6. Configure o administrador local (uma vez)

Na raiz do projeto, execute:

```powershell
python -m assistente.dados.configurar_admin
```

Informe o login (ou aceite o login padrão) e digite a senha duas vezes. O terminal não mostra a senha; o script guarda somente um hash com salt no `.env`, que é ignorado pelo Git. Reinicie o backend depois da configuração. O acesso é local, a sessão dura uma hora e a área administrativa só aparece depois do login.

Abra `http://127.0.0.1:8000/#admin` para entrar. Registros novos ficam privados e pendentes. Confira a fonte antes de publicar; dados pendentes não aparecem na API pública nem são consultados pela assistente. Não exponha o backend à rede local ou à Internet.

## 7. Inicie o backend e abra o site

Inicie o site pelo PowerShell, na raiz do repositório:

```powershell
.\assistente\INICIAR_SITE.ps1
```

Mantenha o PowerShell aberto e acesse [http://127.0.0.1:8000](http://127.0.0.1:8000) no navegador do mesmo computador. O script usa o ambiente virtual do projeto quando disponível e, caso contrário, verifica as dependências do Python do sistema. Permita o uso do microfone quando solicitado para gravar uma pergunta de até 20 segundos. Confira a transcrição antes de enviá-la. Para ouvir uma resposta, toque em **Ouvir resposta**; o navegador precisa ter uma voz pt-BR instalada e marcada como local. O texto continua disponível se não houver voz compatível.

Ao trocar de versão do projeto, encerre o servidor anterior com `Ctrl+C` e execute novamente `INICIAR_SITE.ps1`. A aplicação desativa o cache persistente do HTML, CSS e JavaScript, e o HTML usa identificadores de versão nos ativos. Se a aba já estava aberta durante a atualização, recarregue-a com `Ctrl+F5` uma vez.

## 8. Execute os testes fictícios

Abra outro PowerShell na raiz do repositório e rode:

```powershell
.\assistente\.venv\Scripts\python.exe -m unittest discover -s assistente\testes -v
```

Os testes usam registros e fontes fictícios. Eles não chamam APIs externas, não usam suas gravações e não dependem do Ollama para passar.

## Cuidados

- Não exponha as portas do FastAPI ou do Ollama à Internet.
- Não adicione `.env`, bancos reais, arquivos privados, executáveis ou modelos ao Git.
- A gravação é enviada somente ao backend local, transcrita com Whisper.cpp e removida do arquivo temporário ao final do processamento.
