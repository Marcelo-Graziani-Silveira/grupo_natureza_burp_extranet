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

Sem `--data-inicio` / `--data-fim`, extract/transform/load/validador usam por padrão o intervalo **[d-3, d-1]** (três dias), definido em `run_context` com base no **calendário local** da máquina que executa o job:

- **d-3** = hoje − 3 dias (no nome do arquivo: `DD-MM-AAAA` correspondente a essa data).
- **d-2** e **d-1** = dias seguintes dentro da mesma janela.

Para uma data ou intervalo explícito:

```bash
python -m bots.extranet_fidelidade.extract --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD --export cupom
python -m bots.extranet_fidelidade.extract --data-inicio YYYY-MM-DD --data-fim YYYY-MM-DD --export distrib_penetracao
```

### Layout do Excel (cupom e GI)

Ambos os fluxos de transformação esperam **as mesmas abas**, com títulos equivalentes a:

- **FILTROS**, **CP**, **PDV** e **CONSULTOR** (nomes normalizados sem acento/case).

O tratamento usa dados principalmente de **PDV** e **CONSULTOR**; **CP** é exigida por consistência de layout com a planilha oficial.

**Regra operacional (apenas “faltam abas obrigatórias”):** se a data do arquivo no nome for **exatamente o dia calendário d-3** (mesma base do padrão [d-3, d-1]) e faltarem CP/PDV/CONSULTOR, o arquivo é **ignorado com aviso** — **não** conta como falha da tarefa de transform/validador para esse motivo. Para **d-2, d-1** e qualquer outro dia (ou reprocessamentos em que o arquivo não seja o d-3 “de hoje”), o layout completo é **obrigatório**.

Em qualquer dia, **outros erros** (leitura de aba, colunas, filtros etc.) continuam a falhar normalmente.

### Resiliência no transform

Por intervalo, o transform processa **arquivo a arquivo**: um dia inválido nos termos acima não impede o processamento dos demais dias. Se **houver falha em pelo menos um** arquivo obrigatório (ou erro de processamento), o processo encerra com **código de saída 1** (a DagRun no Airflow segue vermelha se alguma tarefa falhar).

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
- Valida abas **FILTROS**, **CP**, **PDV** e **CONSULTOR**; gera CSVs a partir de **PDV** e **CONSULTOR** (data também derivada de **FILTROS**).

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

Compara planilha (aba PDV, mesma lógica do transform) com o banco: **quantidade de linhas** e **soma de `boletos_fidelidade`**. Respeita a mesma política de **d-3** com abas incompletas (arquivo ignorado na validação quando aplicável).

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
- Mesma exigência de abas **FILTROS**, **CP**, **PDV** e **CONSULTOR**; processa **PDV** e **Consultor** (métricas de desafios concluídos, boletos fidelidade, % penetração).
- Grava CSVs em `tratado_pdv_distrib_penetracao/` e `tratado_consultor_distrib_penetracao/`.
- Mesma regra de **d-3** opcional para abas incompletas e falha agregada ao fim do intervalo.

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

Existem três DAGs agendadas (mesmo grafo, horários distintos): `extranet_fidelidade_etl_0400`, `_0810`, `_1305`. Definição em `src/bots/extranet_fidelidade/extranet_fidelidade_etl.py`.

Fluxo em alto nível:

1. **Extrações em paralelo:** tarefa **1** (`extract --export cupom`) e tarefa **5** (`extract --export distrib_penetracao`).
2. **`join_pos_extracao_cupom_e_gi`:** operador vazio que só **sincroniza** — só libera o que vem depois quando **as duas** extrações terminaram com sucesso. Não executa script nem junta dados; é apenas dependência no grafo.
3. **Dois ramos em paralelo** após o join:
   - **Cupom:** 2 `transform` → 3 `load cupom` → 4 `validador` (cupom).
   - **GI:** 6 `transform_distrib_penetracao` → 7 `load distrib_penetracao` → 8 `validador --export distrib_penetracao`.

Se o **transform/load/validador** de um ramo falhar, o **outro ramo** pode seguir até o fim (as falhas não se bloqueiam entre si após o join). A **DagRun** permanece **falha** se **qualquer** tarefa falhar (útil para alertas/GLPI).

Para rodar os dois transforms em sequência no mesmo processo (ex.: teste local), use `python -m bots.extranet_fidelidade.run_transforms_sequential`.

## Considerações técnicas

- **Credenciais:** Extranet (`login_extranet.json`); PostgreSQL (`connectioneverest.json`).
- **Idempotência:** Carga por lote com `DELETE` por `arquivo_origem` antes do `COPY`.
- **Rastreabilidade:** `arquivo_origem`, `dt_carga`, coluna `data` conforme regra de cada fluxo (GI: prioridade à data extraída do nome do arquivo quando aplicável).
- **Performance:** `COPY` no PostgreSQL para grandes volumes.
- **Data “hoje” / d-3:** usa o calendário da máquina onde o Python roda (servidor RPA); alinhar fuso com o agendamento se necessário.

## Partes interessadas

- BI e áreas de negócio que consomem fidelidade e indicadores GI de penetração.
- Equipe de dados: operação, monitoramento e evolução dos pipelines.
