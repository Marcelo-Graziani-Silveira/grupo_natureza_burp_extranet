# Bot Extranet Segmentação Base - Descrição do Processo

## 3. DESCRIÇÃO DO PROCESSO

Este robô é responsável por extrair, transformar e carregar dados relacionados à segmentação de base por PDV da Extranet do Grupo Boticário. O processo segue o padrão ETL (Extract, Transform, Load) e é executado de forma automatizada, garantindo a atualização regular e confiável dos dados de segmentação da base de clientes por tier.

### Visão Geral

O bot `segmentacao_base` processa dados de segmentação da base de clientes por PDV, incluindo informações sobre:
- Distribuição de clientes por tier (Rubi, Prata, Ouro, Esmeralda, Diamante GB, Blue, Sem Classificação, Rose, Esmeralda GB, Platina, Revendedor, Diamante, Bronze, Gold)
- Dados agregados por ciclo de varejo
- Comparação com período anterior (mesmo ciclo do ano anterior)
- Dados de todos os PDVs (sem filtro específico)

### Etapas do Processo

#### 1. Extração (Extract)

Na etapa de extração, o robô:

- **Autenticação**: Realiza login na plataforma Extranet utilizando credenciais armazenadas em arquivo JSON (`login_extranet.json`)
- **Configuração de Ciclos**: Por padrão, extrai dados do ciclo correspondente à data de ontem
- **Modos de Operação**:
  - **Padrão**: Extrai dados do ciclo correspondente à data de ontem
  - **Data específica**: Extrai dados do ciclo correspondente à data informada (`--dia`)
  - **Ciclo específico**: Extrai dados diretamente para o ciclo informado (`--ciclo`)
- **Download de Relatórios**: Realiza download de relatórios em formato Excel através da API:
  - **Endpoint**: `https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status`
  - **Parâmetros principais**:
    - Agregação: "all"
    - Ciclo atual: Ciclo identificado (formato YYYYXX, ex: 202511)
    - Ciclo anterior: Mesmo ciclo do ano anterior (ex: 202411)
    - Datas do ciclo: Datas de início e fim do ciclo atual e anterior
    - Período anterior: Ano anterior varejo (retail-year)
    - Filtros: Todos os pilares, dias úteis
    - **Sem filtro de PDV**: Retorna dados de todos os PDVs (filtro de PDVs específicos foi removido)
  - **Formato do arquivo**: `vd_segmentacao_base_{ciclo}-{ano}.xlsx`
    - Exemplo: `vd_segmentacao_base_11-2025.xlsx`

**Características da Extração**:
- Trabalha com ciclos de varejo, não com datas específicas
- Identifica automaticamente os ciclos baseado na data informada ou usa o ciclo de ontem
- Compara com período anterior (mesmo ciclo do ano anterior)
- Gera um arquivo por ciclo identificado
- **Não filtra por PDVs específicos**: Retorna dados agregados de todos os PDVs

**Exemplo de uso**:
```bash
# Extrair dados do ciclo de ontem (padrão)
python -m bots.segmentacao_base.extract

# Extrair dados do ciclo correspondente a uma data específica
python -m bots.segmentacao_base.extract --dia 2025-08-25

# Extrair dados de um ciclo específico
python -m bots.segmentacao_base.extract --ciclo 202511
```

**Nota sobre Filtro de PDVs**:
- O código antigo que filtrava por PDVs específicos (20022 e 22628) foi comentado
- Atualmente, o bot retorna dados de todos os PDVs sem filtro
- O código antigo está preservado e comentado para possível reativação futura

#### 2. Transformação (Transform)

Na etapa de transformação, o robô:

- **Leitura dos Arquivos**: Lê os arquivos Excel baixados na etapa de extração
- **Processamento de Múltiplas Abas**: Processa a última aba do arquivo Excel (geralmente contém os dados de segmentação)
- **Seleção de Colunas**: Seleciona colunas alternadas (coluna 0 e colunas ímpares) para processar os dados de tier
- **Normalização de Dados**:
  - Renomeia e padroniza colunas conforme mapeamento definido
  - Normaliza caracteres especiais e acentuação usando `unidecode`
  - Converte espaços em underscores
  - Converte tipos de dados conforme necessário
- **Extração de Metadados**: Extrai informações do nome do arquivo:
  - Remove prefixo `vd_segmentacao_base_` (20 caracteres)
  - Extrai o ciclo do nome do arquivo (formato: `{ciclo}-{ano}`)
- **Adição de Metadados**: Adiciona colunas de controle:
  - `tier`: Tier de segmentação (primeira coluna)
  - `base`: Valor padrão `0` (INTEGER) indicando que não há filtro por PDV específico
  - `ciclo`: Ciclo de varejo (formato: `{ciclo}-{ano}`, ex: `11-2025`)
  - `arquivo_origem`: Nome do arquivo Excel original
- **Geração de CSVs**: Gera arquivos CSV na pasta `tratado/`

**Estrutura dos Dados Transformados**:

- `tier`: Tier de segmentação (Rubi, Prata, Ouro, Esmeralda, Diamante GB, Blue, Sem Classificação, Rose, Esmeralda GB, Platina, Revendedor, Diamante, Bronze, Gold)
- `base`: Valor `0` (INTEGER) - indica que não há filtro por PDV específico (todos os PDVs)
- `ciclo`: Ciclo de varejo no formato `{ciclo}-{ano}` (ex: `11-2025`)
- Colunas dinâmicas: Quantidade de clientes por tier (nomes das colunas normalizados)
- `arquivo_origem`: Nome do arquivo Excel original

**Mapeamento de Colunas**:
- A primeira coluna sempre é o `tier`
- As demais colunas são os tiers de segmentação (normalizados e com espaços substituídos por underscores)

**Exemplo de uso**:
```bash
python -m bots.segmentacao_base.transform
```

**Nota sobre o Campo `base`**:
- Antes recebia o código do PDV específico (ex: 20022 ou 22628)
- Agora recebe o valor `0` (INTEGER) para indicar que não há filtro por PDV específico
- O código antigo está comentado no arquivo para referência futura

#### 3. Carregamento (Load)

Na etapa de carregamento, o robô:

- **Conexão com Banco de Dados**: Conecta ao banco de dados PostgreSQL usando credenciais de `connectioneverest.json`
- **Processamento de Arquivos**: Processa os arquivos CSV gerados na etapa de transformação
- **Estratégia de Carregamento**:
  - **Delete e Insert**: Remove registros existentes baseado no `arquivo_origem` antes de inserir novos dados
  - **Carregamento em Lote**: Utiliza `COPY` do PostgreSQL para inserção eficiente
- **Tabelas de Destino**:
  - `vd_segmentacao_base`: Tabela que armazena dados de segmentação por tier e ciclo

**Estrutura da Tabela**:
- `base`: INTEGER NOT NULL (valor `0` para indicar todos os PDVs)
- `ciclo`: bpchar(7) NOT NULL (formato: `{ciclo}-{ano}`)
- `tier`: varchar NOT NULL (tier de segmentação)
- Colunas dinâmicas por tier: rubi, prata, ouro, esmeralda, diamante_gb, blue, sem_classificacao, rose, esmeralda_gb, platina, revendedor, diamante, bronze, gold (todas INTEGER)
- `arquivo_origem`: text NOT NULL
- `dtcarga`: timestamp (data/hora do carregamento)
- **PRIMARY KEY**: `(base, ciclo, tier)`

**Exemplo de uso**:
```bash
python -m bots.segmentacao_base.load
```

### Fluxo Completo do Processo

```
┌─────────────────┐
│   EXTRACTION    │
│                 │
│ 1. Autenticação │
│ 2. Identifica   │
│    ciclo(s)     │
│ 3. Download     │
│    Excel files  │
│    (1 por ciclo)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  TRANSFORMATION │
│                 │
│ 1. Leitura      │
│    Excel        │
│ 2. Seleção      │
│    colunas      │
│ 3. Normalização │
│ 4. Extrai ciclo │
│ 5. Adiciona     │
│    base=0       │
│ 6. Geração CSV  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     LOAD        │
│                 │
│ 1. Conexão BD   │
│ 2. Delete       │
│    duplicatas   │
│ 3. Insert dados │
└─────────────────┘
```

### Estrutura de Diretórios

```
downloads/
└── segmentacao_base/
    ├── rawdata/              # Arquivos Excel baixados
    │                         # Formato: vd_segmentacao_base_{ciclo}-{ano}.xlsx
    └── tratado/             # CSVs processados
```

### Tabelas de Destino

**vd_segmentacao_base**: Dados de segmentação por tier e ciclo
- Campos principais: `base` (0 para todos os PDVs), `ciclo`, `tier`, colunas por tier de segmentação
- PRIMARY KEY: `(base, ciclo, tier)`
- Armazena dados agregados de todos os PDVs (sem filtro específico)

### Considerações Técnicas

- **Autenticação**: Utiliza sistema de autenticação da Extranet com chave de API
- **Ciclos de Varejo**: Trabalha com ciclos, não com datas específicas
- **Sem Filtro de PDV**: Retorna dados de todos os PDVs (código antigo comentado)
- **Campo `base`**: Recebe valor `0` (INTEGER) em vez de código de PDV específico
- **Tratamento de Erros**: Logs detalhados em cada etapa do processo
- **Idempotência**: Processo pode ser reexecutado sem duplicar dados (delete antes de insert)
- **Rastreabilidade**: Todos os registros contêm metadados de origem e carga
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes
- **Normalização**: Remove acentuação e caracteres especiais das colunas

### Execução Automatizada

O processo pode ser executado de forma automatizada através de:
- Agendadores de tarefas (cron, Task Scheduler)
- Pipelines de ETL
- Orquestradores de workflow

**Ordem recomendada de execução**:
1. `extract` - Baixar dados da Extranet (identifica ciclos automaticamente)
2. `transform` - Processar e normalizar dados (extrai ciclo e adiciona base=0)
3. `load` - Carregar no banco de dados

### Validações e Regras de Negócio

- **Validação de Ciclos**: Verifica se há ciclos válidos antes de prosseguir
- **Modos de Operação**: Suporta três modos (padrão, data específica, ciclo específico)
- **Período Anterior**: Sempre calcula período anterior como mesmo ciclo do ano anterior
- **Campo `base`**: Sempre recebe valor `0` (INTEGER) para indicar todos os PDVs
- **PRIMARY KEY**: Combinação `(base, ciclo, tier)` garante unicidade dos registros

### Exemplo de Execução Completa

```bash
# 1. Extração (identifica ciclo de ontem automaticamente)
python -m bots.segmentacao_base.extract

# 2. Transformação (processa arquivos Excel e gera CSVs)
python -m bots.segmentacao_base.transform

# 3. Carregamento (carrega CSVs no banco de dados)
python -m bots.segmentacao_base.load
```

### Observações Importantes

- O bot trabalha com **ciclos de varejo**, não com datas específicas
- O campo `base` na tabela é INTEGER e recebe valor `0` (não mais código de PDV)
- Dados são agregados de **todos os PDVs** (sem filtro específico)
- O código antigo que filtrava por PDVs específicos está comentado e pode ser reativado se necessário
- A PRIMARY KEY da tabela é `(base, ciclo, tier)`, garantindo unicidade
- O formato do ciclo é `{ciclo}-{ano}` (ex: `11-2025`)

### Histórico de Alterações

- **Remoção de Filtro de PDVs**: O filtro por PDVs específicos (20022 e 22628) foi removido
- **Campo `base`**: Alterado de código de PDV específico para valor `0` (INTEGER)
- **Formato de Arquivo**: Alterado de `vd_segmentacao_base_{pdv}_{ciclo}-{ano}.xlsx` para `vd_segmentacao_base_{ciclo}-{ano}.xlsx`
- **Código Antigo**: Preservado e comentado para possível reativação futura

