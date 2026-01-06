# Bot MFE Portfolio - Descrição do Processo

## 1. Descrição geral

O bot `mfe_portfolio` automatiza o fluxo completo de ETL para os relatórios de portfólio gerados pelo módulo MFE da Extranet. Ele autentica via API, baixa arquivos CSV por unidade de negócio, concatena e normaliza os dados com `pandas` e carrega tudo em uma tabela consolidada no schema `rawdata`.

## 2. Descrição do processo

O pipeline segue o padrão ETL (Extract → Transform → Load):

- **Extract**: o robô autentica na Extranet usando `login_extranet.json`, chama o `MFEClient` para gerar os relatórios das unidades `BOT`, `QDB`, `GKD` e `OUI` e salva cada `csv` em `downloads/mfe_portfolio/rawdata`.
- **Transform**: o `transform.py` percorre os arquivos CSV baixados no mesmo dia, concatena em um único DataFrame, renomeia colunas, normaliza/convete tipos com `dicionario_dtype` e adiciona metadados (`arquivo_origem`, `dt_carga`) antes de gravar um CSV tratado em `downloads/mfe_portfolio/tratado`.
- **Load**: conecta ao PostgreSQL, remove os registros antigos de `rawdata.extranet_mfe_portfolio` com o mesmo `arquivo_origem` e utiliza o comando `COPY` para inserir o CSV consolidado de forma eficiente.

## 3. Componentes principais

### Extração
- `MFEClient` autentica com usuário/senha obtidos de `login_extranet.json`.
- Para cada unidade de negócio (`BOT`, `QDB`, `GKD`, `OUI`) gera um relatório com filtros mínimos (`limit=30`, ordenação `cycleCode ASC`) e baixa como CSV.
- Os arquivos são salvos em `downloads/mfe_portfolio/rawdata`.

### Transformação
- Lê todos os CSVs do mesmo dia em `downloads/mfe_portfolio/rawdata`.
- Normaliza nomes de colunas (remove acentos, minusculiza, substitui espaços por `_`).
- Converte tipos com `convert_dataframe_types` e define `dt_carga = datetime.now()`.
- Salva o consolidado com nome `mfe_portfolioYYYYMMDD.csv` em `downloads/mfe_portfolio/tratado`.

### Carga
- Remove registros antigos da tabela `rawdata.extranet_mfe_portfolio` com o mesmo `arquivo_origem`.
- Usa `COPY` para carregar o CSV tratado rapidamente.

## 4. Estrutura de diretórios

```
downloads/
└── mfe_portfolio/
    ├── rawdata/       # CSVs baixados por unidade de negócio (BOT.csv, QDB.csv, etc.)
    └── tratado/       # Arquivo consolidado (mfe_portfolioYYYYMMDD.csv)
```

## 5. Tabela `rawdata.extranet_mfe_portfolio`

- Armazena o portfólio consolidado de todas as unidades com campos como `ciclo`, `unidade_de_negocio`, `marca`, `codigo`, `descricao`, `preco_cose`, `estoque`, `arquivo_origem`, `dt_carga`, entre outros.
- O `dt_carga` reflete o momento em que o CSV consolidado foi gerado pelo `transform`.

## 6. Execução

```
python -m bots.mfe_portfolio.extract
python -m bots.mfe_portfolio.transform
python -m bots.mfe_portfolio.load
```

> Dica: certifique-se de que os diretórios retornados por `utils.path.setup_download_paths(subdirname='mfe_portfolio')` existem antes de executar.	

