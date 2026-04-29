# Bot Extranet Fidelidade — Descrição do processo

Este robô extrai, transforma e carrega dados do **Programa de Fidelidade** na Extranet (Grupo Boticário). O desenho segue ETL; há **dois relatórios distintos**, selecionados por `--export` no extract/load/validador.

## Visão geral dos fluxos

| Aspecto | Cupom (resgate) | GI — distribuição penetração desafio |
|--------|-------------------|--------------------------------------|
| Flag `--export` | `cupom` (padrão) | `distrib_penetracao` |
| Relatório na API | `coupon-with-redemption` | `distribution-penetration-challenge-loyalty` |
| Arquivo baixado | `fidelidade_DD-MM-AAAA.xlsx` | `fidelidade_penetracao_DD-MM-AAAA.xlsx` |
| Rawdata | `rawdata/` | `rawdata_distrib_penetracao/` |
| Transform | `bots.extranet_fidelidade.transform` | `bots.extranet_fidelidade.transform_distrib_penetracao` |
| CSV tratados | `tratado_pdv/`, `tratado_consultor/` | `tratado_pdv_distrib_penetracao/`, `tratado_consultor_distrib_penetracao/` |
| Tabelas PostgreSQL | `rawdata.extranet_gi_boletos_fidelidade`, `..._consultor` | `rawdata.extranet_gi_fidelidade_distrib_penetracao_pdv`, `..._consultor` |

O download usa credenciais em `login_extranet.json`. Para o GI, o `extranet/downloader.py` grava em `rawdata_distrib_penetracao` quando o endpoint tem o label `extranet_fidelidade_penetração_desafio` (deve coincidir com o que o `extract` monta).

## Janela de datas e reprocessamento

Sem `--data-inicio` / `--data-fim`, extract/transform/load/validador usam por padrão o intervalo **[d-3, d-1]** (três dias), alinhado ao `run_context`.

Para uma data ou intervalo explícito:

```bash
python -m bots.extranet_fidelidade.extract --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD --export cupom
python -m bots.extranet_fidelidade.extract --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD --export distrib_penetracao
```

## Fluxo 1 — Cupom (boletos / resgate)

### Extração

- Autenticação na Extranet (`ExtranetClient`).
- Um arquivo Excel por dia no intervalo.
- Endpoint principal: `coupon-with-redemption` (parâmetros de período, pilares, dias úteis etc., conforme `extract`).
- Saída em **`rawdata/`**: `fidelidade_DD-MM-AAAA.xlsx`.

```bash
python -m bots.extranet_fidelidade.extract
python -m bots.extranet_fidelidade.extract --export cupom
```

### Transformação

- Lê os xlsx do cupom em `rawdata/`.
- Abas **PDV** e **CONSULTOR**, metadados na aba **FILTROS**.
- Gera CSVs em `tratado_pdv/` e `tratado_consultor/`.

```bash
python -m bots.extranet_fidelidade.transform
```

### Carregamento

- `DELETE` por `arquivo_origem` + `COPY` + alinhamento de `dt_carga`.

```bash
python -m bots.extranet_fidelidade.load
python -m bots.extranet_fidelidade.load --export cupom
```

### Validação

Compara planilha (aba PDV, mesma lógica do transform) com o banco: **quantidade de linhas** e **soma de `boletos_fidelidade`**.

```bash
python -m bots.extranet_fidelidade.validador
python -m bots.extranet_fidelidade.validador --export cupom
```

## Fluxo 2 — GI distribuição penetração desafio

### Extração

- Mesmo módulo `extract`, com `--export distrib_penetracao`.
- Nome de arquivo: `fidelidade_penetracao_DD-MM-AAAA.xlsx` (formato BR no nome; ver transform sobre coluna `data`).
- Download direcionado para **`rawdata_distrib_penetracao/`** (via `downloader` e label do endpoint).

```bash
python -m bots.extranet_fidelidade.extract --export distrib_penetracao
```

### Transformação

- Lê `rawdata_distrib_penetracao/fidelidade_penetracao_*.xlsx`.
- Processa abas **PDV** e **Consultor** (métricas de desafios concluídos, boletos fidelidade, % penetração).
- Grava CSVs em `tratado_pdv_distrib_penetracao/` e `tratado_consultor_distrib_penetracao/`.

```bash
python -m bots.extranet_fidelidade.transform_distrib_penetracao
```

### Carregamento

- Colunas fixas alinhadas ao CSV do transform (incl. `consultor` textual onde aplicável).

```bash
python -m bots.extranet_fidelidade.load --export distrib_penetracao
```

### Validação

Por arquivo, compara **PDV** e **Consultor** separadamente com as duas tabelas GI: linhas e soma de **`boletos_desafios_concluido`**.

```bash
python -m bots.extranet_fidelidade.validador --export distrib_penetracao
```

## Estrutura de diretórios (resumo)

Na pasta base de dados do robô (ex.: `.rpa_natureza_data` / `DATA_PATH`), costuma existir:

```
extranet_fidelidade/
├── rawdata/                              # cupom — xlsx
├── tratado_pdv/
├── tratado_consultor/
├── download/
├── tratado/
├── rawdata_distrib_penetracao/           # GI — xlsx
├── download_distrib_penetracao/
├── tratado_pdv_distrib_penetracao/       # GI — csv
└── tratado_consultor_distrib_penetracao/
```

(O `setup_download_paths` cria subpastas extras quando necessário.)

## Orquestração (Airflow)

A DAG `extranet_fidelidade_etl` pode rodar **dois ramos em paralelo** no mesmo agendamento:

1. **Cupom:** `extract --export cupom` → `transform` → `load --export cupom` → `validador` (padrão cupom).
2. **GI:** `extract --export distrib_penetracao` → `transform_distrib_penetracao` → `load --export distrib_penetracao` → `validador --export distrib_penetracao`.

Há também uma DAG legado só cupom (`extranet_fidelidade_etl.py` na raiz de `bots`, sem ramo GI), conforme o ambiente.

## Considerações técnicas

- **Credenciais:** Extranet (`login_extranet.json`); PostgreSQL (`connectioneverest.json`).
- **Idempotência:** Carga por lote com `DELETE` por `arquivo_origem` antes do `COPY`.
- **Rastreabilidade:** `arquivo_origem`, `dt_carga`, coluna `data` conforme regra de cada fluxo (GI: prioridade à data extraída do nome do arquivo quando aplicável).
- **Performance:** `COPY` no PostgreSQL para grandes volumes.

## Partes interessadas

- BI e áreas de negócio que consomem fidelidade e indicadores GI de penetração.
- Equipe de dados: operação, monitoramento e evolução dos pipelines.
