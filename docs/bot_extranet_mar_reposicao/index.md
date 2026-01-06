# Bot MAR Reposição - Descrição do Processo

## 1. Descrição geral

O bot `mar_reposicao` automatiza o fluxo completo de ETL para o relatório de reposição disponível no sistema MAR do Grupo Boticário. Ele baixa um relatório consolidado em Excel, transforma as abas por marca e salva arquivos em formato padrão (CSV) antes de carregar tudo em sua tabela no schema `rawdata`.

## 2. Componentes principais

### Extração
- **Autenticação**: usa as credenciais definidas em `mar_user_extranet.json`.
- **Cliente MAR**: `MARClient` gera o relatório do tipo `REPOSICAO` com `cp_id="10145"`.
- **Códigos processados**: `store_codes` inclui todos os PDVs listados no código (lojas e pontos de Vendas Direta).
- **Arquivo gerado**: `relatorio_reposicao.xlsx`, salvo em `downloads/mar_reposicao/rawdata`.
- **Formato**: XLSX com abas separadas por marca (`EUDORA`, `QUEM_DISSE_BERENICE`, `BOTICARIO`).

### Transformação
- **Leitura**: cada aba é lida com `pandas.read_excel`, a coluna `marca` é preenchida com identificador (EUD, QDB, BOT) e os DataFrames são concatenados.
- **Limpeza**: colunas contendo “Histórico” são descartadas.
- **Mapeamento de colunas**: `PDV`, `SKU`, `Descrição`, `Categoria`, entre outros, são renomeados para o padrão da tabela de destino.
- **Tipos**: `dicionario_dtype` especifica coercões (`int64`, `float64`, `timestamp`, `str`).
- **Resultados**:
  - Nome do arquivo final: `relatorio_reposicaoYYYYMMDD.csv`.
  - Campos extras: `dt_carga` (data/hora atual), `arquivo_origem`.
  - Arquivo salvo em `downloads/mar_reposicao/tratado`.

### Carregamento
- **Tabela destino**: `rawdata.extranet_mar_reposicao`.
- **Estratégia**:
  1. Remove todos os registros com `arquivo_origem` igual ao arquivo sendo carregado.
  2. Usa `COPY` para inserir o arquivo CSV gerado por `transform`.

- **Path esperado**:
  - `downloads/mar_reposicao/rawdata` → arquivos baixados (.xlsx)
  - `downloads/mar_reposicao/tratado` → CSV consolidado pronto para carga

## 3. Estrutura de diretórios

```
downloads/
└── mar_reposicao/
    ├── rawdata/       # XLSX baixado (relatorio_reposicao.xlsx)
    └── tratado/       # CSV tratado (relatorio_reposicaoYYYYMMDD.csv)
```

## 4. Tabela `rawdata.extranet_mar_reposicao`

- Guarda o histórico completo do relatório de reposição por PDV e marca.
- Campos principais (após transformação): `pdv`, `classe`, `sku`, `descricao`, `categoria`, `subcategoria`, `dias_sem_venda`, `projecao_proximo_ciclo`, `estoque_atual`, `sugestao_compra_semanal`, `compra_inteligente_proximo_ciclo`, `item_desativado`, `carteira_bloqueada`, `planograma`, `quantidade_por_caixa`, `preco_sell_in`, `quantidade`, `item_analisado`, `marca`, `dt_carga`, `arquivo_origem`.
- O `dt_carga` reflete o momento do processamento do CSV (geralmente `datetime.now()` no transform).

## 5. Execução

### Extração
```
python -m bots.mar_reposicao.extract
```

### Transformação
```
python -m bots.mar_reposicao.transform
```

### Carregamento
```
python -m bots.mar_reposicao.load
```

> Dica: os scripts precisam de acesso ao diretório `downloads/mar_reposicao` criado via `utils.path.setup_download_paths`.

