# Bot Monitoramento Base - Descrição do Processo

## 3. DESCRIÇÃO DO PROCESSO

Este robô é responsável por extrair, transformar e carregar dados relacionados ao monitoramento de base de clientes por PDV (Ponto de Venda) da extranet do Grupo Boticário. O processo segue o padrão ETL (Extract, Transform, Load) e é executado de forma automatizada, garantindo a atualização regular e confiável dos dados de monitoramento de base.

### Visão Geral

O bot `monitoramento_base` processa dados de monitoramento de base de clientes por PDV, incluindo informações sobre:
- Base total e base ativa de clientes
- Clientes ativos na base total
- Base multimarca
- Valor por cliente ativo
- Inativos por intervalo (I1-I3, I4-I6)
- Percentuais de atividade e churn
- Inícios e reinícios de clientes
- Recuperação de clientes I6
- Perda de base

### Etapas do Processo

#### 1. Extração (Extract)

Na etapa de extração, o robô:

- **Determinação de Ciclos**: Identifica os ciclos a serem processados com base em três modos de operação:
  - **Modo Padrão** (sem argumentos): Extrai dados do ciclo correspondente à data de ontem
  - **Modo Data Específica** (`--dia`): Extrai dados do ciclo correspondente à data informada
  - **Modo Ciclo Específico** (`--ciclo`): Extrai dados diretamente para o ciclo informado
- **Configuração de Endpoints**: Para cada ciclo identificado, configura um endpoint com:
  - **Rota**: `base-monitoring-by-pdv`
  - **Formato**: Excel (.xlsx)
  - **Nome do arquivo**: `vd_monitoramento_pdv_{numero_ciclo}-{ano}.xlsx`
  - **Parâmetros da API**:
    - `orderBy`: "pdv"
    - `order`: "DESC"
    - `aggregation`: "pdv"
    - `numRows`: "7"
    - `numPage`: "1"
    - `years`: Ano do ciclo
    - `pillars`: "Todos"
    - `startCurrentCycle`: Ciclo atual
    - `endCurrentCycle`: Ciclo atual
    - `startPreviousCycle`: Ciclo anterior
    - `endPreviousCycle`: Ciclo anterior
    - `startCurrentDate`: Data inicial do ciclo atual
    - `endCurrentDate`: Data final do ciclo atual
    - `startPreviousDate`: Data inicial do ciclo anterior
    - `endPreviousDate`: Data final do ciclo anterior
    - `calendarType`: "cycle"
    - `previousPeriodCycleType`: "retail-year"
    - `previousPeriodCalendarType`: "retail-year"
    - `hour`: "00:00+-+23:00"
    - `separationType`: "businessDays"
    - `download`: "true"
- **Download de Arquivos**: Realiza download dos arquivos Excel através da API da extranet

**Características da Extração**:
- Utiliza sistema de ciclos de captação estendida
- Compara dados do ciclo atual com o ciclo anterior
- Suporta múltiplos ciclos em uma única execução
- Arquivos são salvos em formato Excel (.xlsx)

**Exemplos de uso**:
```bash
# Modo padrão (ciclo de ontem)
python -m bots.monitoramento_base.extract

# Modo com data específica
python -m bots.monitoramento_base.extract --dia 2025-08-25

# Modo com ciclo específico
python -m bots.monitoramento_base.extract --ciclo 202511
```

**Parâmetros da Requisição API (exemplo)**:
```
orderBy: pdv
order: DESC
aggregation: pdv
years: 2025
startCurrentCycle: 202511
endCurrentCycle: 202511
startPreviousCycle: 202411
endPreviousCycle: 202411
startCurrentDate: 2025-07-21
endCurrentDate: 2025-08-10
startPreviousDate: 2024-07-22
endPreviousDate: 2024-08-11
```

#### 2. Transformação (Transform)

Na etapa de transformação, o robô:

- **Leitura de Arquivos Excel**: Lê os arquivos Excel baixados na etapa de extração
- **Processamento da Aba**: Processa especificamente a aba "MONITORAMENTO POR PDV"
- **Renomeação de Colunas**: Renomeia as colunas para nomes padronizados:
  - `codigo_pdv`: Código do PDV
  - `base_total`: Base total de clientes
  - `base_ativa`: Base ativa de clientes
  - `ativos_base_total`: Clientes ativos na base total
  - `base_multimarca`: Base multimarca
  - `reais_por_ativo`: Valor em reais por cliente ativo
  - `inativos_i1_i3`: Inativos no intervalo I1 a I3
  - `inativos_i4_i6`: Inativos no intervalo I4 a I6
  - `percentual_atividade_total`: Percentual de atividade total
  - `percentual_churn`: Percentual de churn
  - `inicios`: Número de inícios
  - `reinicios`: Número de reinícios
  - `i6_recuperados`: Clientes I6 recuperados
  - `perda_base`: Perda de base
- **Remoção de Linhas**: Remove linhas onde `codigo_pdv == 'TOTAL'` (linha de totalização)
- **Conversão de Tipos**: Converte os tipos de dados apropriadamente:
  - `codigo_pdv`: int
  - `base_total`: int
  - `base_ativa`: int
  - `ativos_base_total`: int
  - `base_multimarca`: int
  - `reais_por_ativo`: float
  - `inativos_i1_i3`: int
  - `inativos_i4_i6`: int
  - `percentual_atividade_total`: float
  - `percentual_churn`: float
  - `inicios`: int
  - `reinicios`: int
  - `i6_recuperados`: int
  - `perda_base`: int
- **Adição de Metadados**: Adiciona colunas de controle:
  - `ciclo`: Extraído do nome do arquivo (formato: "MM/YYYY")
  - `arquivo_origem`: Nome do arquivo CSV gerado
- **Geração de CSV**: Salva os dados processados em arquivo CSV com separador `;` e encoding UTF-8

**Estrutura dos Dados Transformados**:

- `codigo_pdv`: Código do PDV (int)
- `base_total`: Base total de clientes (int)
- `base_ativa`: Base ativa de clientes (int)
- `ativos_base_total`: Clientes ativos na base total (int)
- `base_multimarca`: Base multimarca (int)
- `reais_por_ativo`: Valor em reais por cliente ativo (float)
- `inativos_i1_i3`: Inativos no intervalo I1 a I3 (int)
- `inativos_i4_i6`: Inativos no intervalo I4 a I6 (int)
- `percentual_atividade_total`: Percentual de atividade total (float)
- `percentual_churn`: Percentual de churn (float)
- `inicios`: Número de inícios (int)
- `reinicios`: Número de reinícios (int)
- `i6_recuperados`: Clientes I6 recuperados (int)
- `perda_base`: Perda de base (int)
- `ciclo`: Ciclo no formato "MM/YYYY" (str)
- `arquivo_origem`: Nome do arquivo CSV gerado (str)

**Exemplo de uso**:
```bash
python -m bots.monitoramento_base.transform
```

#### 3. Carregamento (Load)

Na etapa de carregamento, o robô:

- **Conexão com Banco de Dados**: Conecta ao banco de dados PostgreSQL usando credenciais de `connectioneverest.json`
- **Processamento por Arquivo**: Para cada arquivo CSV tratado:
  - **Identificação do Arquivo**: Obtém o nome do arquivo para uso como `arquivo_origem`
  - **Delete de Dados Existentes**: Remove registros existentes na tabela com o mesmo `arquivo_origem`
  - **Inserção de Novos Dados**: Insere os novos dados usando `COPY` do PostgreSQL
- **Tabela de Destino**: `vd_monitoramento_por_pdv`
- **Estratégia**: Delete e Insert baseado no `arquivo_origem` (permite reprocessamento)

**Estratégia de Carregamento**:

- **Delete e Insert**: Remove dados existentes com o mesmo `arquivo_origem` antes de inserir novos
- **Idempotência**: Permite reprocessamento completo substituindo dados anteriores
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes

**Exemplo de uso**:
```bash
python -m bots.monitoramento_base.load
```

### Fluxo Completo do Processo

```
┌─────────────────┐
│   EXTRACTION    │
│                 │
│ 1. Determina    │
│    Ciclos       │
│    (ontem/data/ │
│     ciclo)      │
│ 2. Configura    │
│    Endpoints    │
│    por Ciclo    │
│ 3. Download     │
│    Excel        │
│    (por ciclo)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  TRANSFORMATION │
│                 │
│ 1. Lê Excel     │
│    (aba MONI-   │
│    TORAMENTO    │
│    POR PDV)     │
│ 2. Renomeia     │
│    Colunas      │
│ 3. Remove       │
│    Linha TOTAL  │
│ 4. Converte     │
│    Tipos        │
│ 5. Adiciona     │
│    Ciclo e      │
│    Arquivo      │
│ 6. Salva CSV    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     LOAD        │
│                 │
│ 1. Conexão BD   │
│ 2. Para cada    │
│    arquivo:     │
│    - Delete     │
│      por        │
│      arquivo_   │
│      origem     │
│    - Insert     │
│      via COPY   │
└─────────────────┘
```

### Estrutura de Diretórios

```
downloads/
└── monitoramento_base/
    ├── rawdata/              # Arquivos Excel baixados
    │                         # vd_monitoramento_pdv_{ciclo}-{ano}.xlsx
    └── tratado/             # Arquivos CSV processados
                            # vd_monitoramento_pdv_{ciclo}-{ano}.csv
```

### Tabela de Destino

**vd_monitoramento_por_pdv**: Dados de monitoramento de base por PDV
- Campos principais: `codigo_pdv`, `base_total`, `base_ativa`, `ativos_base_total`, `base_multimarca`, `reais_por_ativo`, `inativos_i1_i3`, `inativos_i4_i6`, `percentual_atividade_total`, `percentual_churn`, `inicios`, `reinicios`, `i6_recuperados`, `perda_base`, `ciclo`, `arquivo_origem`
- Estratégia: Delete e Insert baseado em `arquivo_origem`
- Permite reprocessamento completo substituindo dados anteriores

### Considerações Técnicas

- **Sistema de Ciclos**: Utiliza sistema de ciclos de captação estendida para determinar períodos
- **Comparação Temporal**: Compara dados do ciclo atual com o ciclo anterior
- **Múltiplos Ciclos**: Suporta processamento de múltiplos ciclos em uma única execução
- **Formato Excel**: Arquivos são baixados em formato Excel e processados na aba específica
- **Remoção de Totais**: Remove linha de totalização antes do processamento
- **Conversão de Tipos**: Converte tipos de dados apropriadamente para garantir integridade
- **Extração de Ciclo**: Extrai informação do ciclo do nome do arquivo
- **Idempotência**: Processo pode ser reexecutado substituindo dados anteriores
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente

### Execução Automatizada

O processo pode ser executado de forma automatizada através de:
- Agendadores de tarefas (cron, Task Scheduler)
- Pipelines de ETL
- Orquestradores de workflow

**Ordem recomendada de execução**:
1. `extract` - Baixar relatórios de monitoramento de base (gera arquivos Excel por ciclo)
2. `transform` - Processar arquivos Excel e converter para CSV (gera arquivos CSV por ciclo)
3. `load` - Carregar no banco de dados (carrega em tabela com estratégia delete/insert)

### Validações e Regras de Negócio

- **Ciclos Válidos**: Verifica se há ciclos válidos antes de processar
- **Remoção de Totais**: Remove linha de totalização (`codigo_pdv == 'TOTAL'`)
- **Conversão de Tipos**: Garante tipos corretos para cada coluna
- **Extração de Ciclo**: Extrai ciclo do nome do arquivo no formato "MM/YYYY"
- **Arquivo de Origem**: Utiliza nome do arquivo CSV como `arquivo_origem`
- **Reprocessamento**: Permite reprocessamento completo substituindo dados anteriores

### Exemplo de Execução Completa

```bash
# 1. Extração (gera arquivos Excel por ciclo)
# Modo padrão (ciclo de ontem)
python -m bots.monitoramento_base.extract

# Ou com data específica
python -m bots.monitoramento_base.extract --dia 2025-08-25

# Ou com ciclo específico
python -m bots.monitoramento_base.extract --ciclo 202511

# 2. Transformação (processa Excel e gera CSV)
python -m bots.monitoramento_base.transform

# 3. Carregamento (carrega no banco)
python -m bots.monitoramento_base.load
```

### Observações Importantes

- O bot utiliza sistema de ciclos de captação estendida para determinar períodos
- Compara dados do ciclo atual com o ciclo anterior
- Suporta três modos de operação: padrão (ontem), data específica, ou ciclo específico
- Processa arquivos Excel na aba "MONITORAMENTO POR PDV"
- Remove linha de totalização antes do processamento
- Converte tipos de dados apropriadamente para garantir integridade
- Extrai informação do ciclo do nome do arquivo
- Permite reprocessamento completo substituindo dados anteriores
- Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes

