# Bot MAR Reposição — descrição do processo

## 1. Visão geral

O bot `mar_reposicao` executa o fluxo **Extract → Transform → Load** (e **Validador** nas DAGs do Airflow) para o relatório de reposição (**SEM**) do MAR (Extranet / Grupo Boticário). A extração é feita **via API HTTP** (`MARClient` / `MARReportManager`), não por RPA de interface.

## 2. Componentes principais

### Extração (`bots.mar_reposicao.extract`)

- **Credenciais**: `mar_user_extranet.json` (pasta de credenciais padrão do projeto).
- **Cliente**: `MARClient.authenticate()` e `generate_report` com `report_type="REPOSICAO"`, `cp_id="10145"`, `file_type="XLSX"`.
- **API**: BFF de pedidos — base configurada em `extranet.mar_reports` (ex.: exportação SEM). O payload inclui **`filterHistoricPeriod`** (período histórico solicitado ao MAR).
- **Período histórico**:
  - Padrão: **12 Meses** (equivalente ao comportamento anterior).
  - CLI: `--filter-historic-period "2 Meses"` (o texto deve ser aceito pela API; ajuste se o portal usar outra grafia).
- **PDVs**: lista única `store_codes` no `extract.py` (lojas e pontos de Vendas Direta).
- **Saída**: `relatorio_reposicao.xlsx` em **`rawdata`**.

### Transformação (`bots.mar_reposicao.transform`)

- Lê o XLSX (abas `EUDORA`, `QUEM_DISSE_BERENICE`, `BOTICARIO`), define coluna `marca` (EUD / QDB / BOT), concatena.
- Remove colunas cujo nome contém **Histórico**.
- Renomeia colunas para o padrão do banco (`mapeamento` + `normalize_dataframe` / `convert_dataframe_types`).
- Gera **`relatorio_reposicaoYYYYMMDD.csv`** em **`tratado`**, com `dt_carga` e `arquivo_origem` preenchidos.

### Carregamento (`bots.mar_reposicao.load`)

- **Tabela**: `rawdata.extranet_mar_reposicao`.
- **Estratégia**: `DELETE` onde `arquivo_origem` = nome do arquivo do dia; em seguida **`COPY`** do CSV (delimitador `;`).
- **Arquivo**: primeiro CSV do dia em `tratado` (`list_file_today`), alinhado ao `transform`.

### Validação (`bots.mar_reposicao.validador`)

- Compara CSV em **`tratado`** (prefixo `relatorio_reposicao`, mesmo critério **`list_file_today`**) com o banco.
- Conferências principais: contagem de linhas por `arquivo_origem` e data de **`dt_carga` (fuso America/Sao_Paulo)**; `sku` obrigatório; sem duplicidade **(pdv, sku)** no lote; sem datas corrompidas em `data_lancamento` / `data_desativacao` (ex.: `1970%`, `197001`).
- **Recomendação**: executar no **mesmo dia** da carga (logo após o load).

```bash
py -m bots.mar_reposicao.validador
py -m bots.mar_reposicao.validador 2026-03-10
```

## 3. Diretórios de dados

Os caminhos vêm de `utils.path.setup_download_paths('mar_reposicao')`, em geral:

| Pasta    | Uso |
|----------|-----|
| `rawdata` | XLSX baixado (`relatorio_reposicao.xlsx`) |
| `tratado` | CSV tratado (`relatorio_reposicaoYYYYMMDD.csv`) |

No Windows, a base costuma ser **`%LOCALAPPDATA%\.rpas_natureza_data\mar_reposicao\`** (ou o diretório definido pela variável de ambiente **`DATA_PATH`**).

## 4. Tabela `rawdata.extranet_mar_reposicao`

Colunas alinhadas ao modelo de carga:

`pdv`, `classe`, `sku`, `descricao`, `categoria`, `subcategoria`, `data_lancamento`, `data_desativacao`, `dias_sem_venda`, `projecao_proximo_ciclo`, `projecao_proximo_ciclo_mais_1`, `promocao_proximo_ciclo`, `promocao_proximo_ciclo_mais_1`, `estoque_atual`, `estoque_em_transito`, `pedido_pendente`, `sugestao_compra_semanal`, `compra_inteligente_proximo_ciclo`, `compra_inteligente_proximo_ciclo_mais_1`, `item_desativado`, `data_prevista_regularizacao`, `carteira_bloqueada`, `planograma`, `quantidade_por_caixa`, `preco_sell_in`, `quantidade`, `item_analisado`, `arquivo_origem`, `dt_carga`, `marca`.

- **`sku`**: `NOT NULL` no banco.
- **`dt_carga`**: preenchido no transform / momento da carga; com fuso no validador usa **America/Sao_Paulo**.

## 5. Orquestração (Airflow)

- **`extranet_mar_reposicao_etl`**: pipeline diário **Extract → Transform → Load → Validador** (agendamento conforme DAG).
- **`reprocessar_extranet_mar_reposicao`**: mesma sequência, disparo manual; parâmetro **`filter_historic_period`** para reprocessar com janela histórica diferente (ex.: `1 Mes`, `2 Meses`, …).

## 6. Execução manual

```bash
py -m bots.mar_reposicao.extract
py -m bots.mar_reposicao.extract --filter-historic-period "2 Meses"

py -m bots.mar_reposicao.transform
py -m bots.mar_reposicao.load
py -m bots.mar_reposicao.validador
```

> É necessário `PYTHONPATH` apontando para `src` (ou execução a partir do ambiente do projeto) e credenciais/configuração de banco (`connectioneverest.json`) para o load e o validador.
