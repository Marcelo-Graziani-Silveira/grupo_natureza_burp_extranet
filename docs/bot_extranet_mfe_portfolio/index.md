# Bot MFE Portfolio — descrição do processo

## Visão geral

O bot `mfe_portfolio` cobre o ETL dos relatórios de portfólio do **MFE** na Extranet: autentica na API, baixa **um CSV por unidade** (`BOT`, `QDB`, `GKD`, `OUI`), **consolida e tipa** os dados com `pandas` e grava em **`rawdata.extranet_mfe_portfolio`**.

| Etapa | Módulo | Saída principal |
|--------|--------|------------------|
| Extract | `bots.mfe_portfolio.extract` | `downloads/mfe_portfolio/rawdata/*.csv` |
| Transform | `bots.mfe_portfolio.transform` | `downloads/mfe_portfolio/tratado/mfe_portfolioYYYYMMDD.csv` |
| Load | `bots.mfe_portfolio.load` | Linhas na tabela `rawdata.extranet_mfe_portfolio` |
| Validação (opcional / DAG de reprocesso) | `bots.mfe_portfolio.validador` | Conferência CSV × banco no mesmo dia de carga |

**Credenciais e paths**

- Extranet: `login_extranet.json`.
- PostgreSQL: `connectioneverest.json`.
- Pastas: `utils.path.setup_download_paths(subdirname='mfe_portfolio')` (`rawdata` / `tratado`).
- Execução local: `PYTHONPATH` deve incluir `src` (no servidor RPA a DAG já define isso).

---

## Extração

- Usa **`MFEClient`**: para cada unidade gera o relatório e salva `{BOT,QDB,GKD,OUI}.csv` em `rawdata`.
- Linha de comando: `python -m bots.mfe_portfolio.extract [--cycle CODIGO]`.
- **`--cycle`**: código do ciclo enviado à API (ex.: `202601`). **Omitir ou vazio** = ciclo vazio na API = comportamento padrão da **extração diária** (sem filtro de ciclo explícito).
- Parâmetros fixos na chamada: `limit=30`, `order=cycleCode`, `sort=ASC`, arquivo `csv`.

---

## Transformação

- Lê, com **`list_file_today`**, os CSV do dia em **`rawdata`**, concatena e gera um único arquivo.
- Normaliza cabeçalhos (minúsculas, espaços → `_`, sem acentos via `unidecode`), aplica **`normalize_dataframe`** e **`convert_dataframe_types`** com o **`dicionario_dtype`** do módulo.
- Define **`arquivo_origem`** com o nome do CSV consolidado e **`dt_carga`** (timestamp no momento do processamento).
- Grava **`mfe_portfolioYYYYMMDD.csv`** em **`tratado`**, separador **`;`**, encoding UTF-8.

---

## Carga (load)

O `load` usa o primeiro arquivo retornado por **`list_file_today`** em `tratado` (mesmo critério temporal dos outros passos). Se não houver arquivo, encerra sem inserir.

| Modo | Comando / uso | Antes do `COPY` |
|------|----------------|-----------------|
| **ETL diária** | `python -m bots.mfe_portfolio.load` (sem `--ciclo`) | `DELETE` onde **`arquivo_origem`** = nome do CSV que está sendo carregado |
| **Reprocessamento por ciclo** | `python -m bots.mfe_portfolio.load --ciclo N` (`N` inteiro, ex. `202601`) | `DELETE` de **todas** as linhas com **`ciclo = N`** |

Em ambos os casos segue **`COPY`** do CSV para **`rawdata.extranet_mfe_portfolio`**, colunas conforme o header do arquivo (`;`).

**Intuição:** no dia a dia você substitui só o lote daquele **`arquivo_origem`**. Para recarregar um ciclo que pode estar espalhado em várias cargas antigas, o modo **`--ciclo`** limpa pelo valor da coluna **`ciclo`** antes de inserir o arquivo atual.

---

## Validação pós-carga (`validador`)

Roda **depois** do load, **no mesmo dia** da carga (ou informando a data de referência), porque depende de **`list_file_today`** em `tratado`.

- Considera apenas arquivos `mfe_portfolio*.csv` modificados “hoje” no diretório tratado.
- Para cada arquivo: compara CSV × **`rawdata.extranet_mfe_portfolio`** usando **`arquivo_origem`** e a **data de `dt_carga` em `America/Sao_Paulo`**.
- Checagens principais: contagem de linhas (CSV filtrado por `arquivo_origem` × banco no mesmo `arquivo_origem` e data de `dt_carga` em `America/Sao_Paulo`); **`ciclo`** e **`codigo`** obrigatórios no CSV e no lote no banco. Não valida duplicidade de chaves de negócio.

Uso:

```text
python -m bots.mfe_portfolio.validador
python -m bots.mfe_portfolio.validador 2026-04-15
```

---

## Tabela `rawdata.extranet_mfe_portfolio`

Armazena o portfólio consolidado (ex.: **`ciclo`**, **`unidade_de_negocio`**, **`marca`**, **`codigo`**, **`descricao`**, preços, flags de sortimento/promoção, **`estoque`**, **`arquivo_origem`**, **`dt_carga`**, etc.). O **`dt_carga`** é o momento em que o consolidado foi gerado no **transform**.

---

## Airflow

- **`extranet_mfe_portfolio_etl`** — pipeline agendado (**`30 6 * * *`**, fuso da DAG): **Extract → Transform → Load**, sem parâmetro de ciclo e **sem** passo de validador no grafo atual.
- **`reprocessar_extranet_mar_portfolio`** — **manual** (`schedule=None`): **Extract → Transform → Load → Validador**, com parâmetro **`cycle`** (string). **Vazio**: extract sem filtro de ciclo na API e load **sem** `--ciclo` (delete só por **`arquivo_origem`**). **Preenchido** (ex.: `202601`): extract com `--cycle` e load com **`--ciclo`**, apagando todas as linhas daquele ciclo antes do `COPY`.

Comandos no servidor usam o interpretador da `.venv` e caminhos definidos na própria DAG (`PROJECT_PATH`, `PYTHONPATH=src`, etc.).

---

## Execução local (referência)

**Fluxo diário (equivalente ao agendado)**

```text
python -m bots.mfe_portfolio.extract
python -m bots.mfe_portfolio.transform
python -m bots.mfe_portfolio.load
```

**Recarregar um ciclo específico (extract + load alinhados)**

```text
python -m bots.mfe_portfolio.extract --cycle 202601
python -m bots.mfe_portfolio.transform
python -m bots.mfe_portfolio.load --ciclo 202601
python -m bots.mfe_portfolio.validador
```

## Estrutura de diretórios

```text
downloads/
└── mfe_portfolio/
    ├── rawdata/       # BOT.csv, QDB.csv, GKD.csv, OUI.csv (dia atual na listagem)
    └── tratado/       # mfe_portfolioYYYYMMDD.csv
```
