# Bot Extranet Omni Quality - Descrição do Processo

## 3. DESCRIÇÃO DO PROCESSO

Este robô é responsável por extrair, transformar e carregar dados relacionados à qualidade de pedidos Omnichannel (E-commerce) da Extranet do Grupo Boticário. O processo segue o padrão ETL (Extract, Transform, Load) e é executado de forma automatizada, garantindo a atualização regular e confiável dos dados de qualidade dos pedidos.

### Visão Geral

O bot `omni_quality` processa dados de qualidade de pedidos do e-commerce, incluindo informações sobre:
- Separação de pedidos no prazo
- Tempo médio de separação
- Quebra de estoque
- Pedidos expirados não retirados
- Datas de aprovação, promessa ao consumidor e pronto para retirada

### Etapas do Processo

#### 1. Extração (Extract)

Na etapa de extração, o robô:

- **Autenticação**: Realiza login na plataforma Extranet utilizando credenciais armazenadas em arquivo JSON (`login_extranet.json`)
- **Configuração de Datas**: Por padrão, extrai dados do primeiro dia do mês atual até ontem (d-1)
- **Download de Relatórios**: Realiza download de relatórios em formato Excel através da API:
  - **Endpoint**: `https://omnichannel.prd.franqueado.grupoboticario.digital/omni-order-detail`
  - **Parâmetros principais**:
    - Período atual: primeiro dia do mês até d-1 (ou datas especificadas)
    - Período anterior: 365 dias antes (ano anterior varejo)
    - Ordenação: Por data de aprovação (DESC)
    - Filtros: Todos os pilares, dias úteis, sem transferências
  - **Formato do arquivo**: `omni_qual_MM-YYYY.xlsx` (onde MM é o mês e YYYY é o ano)

**Características da Extração**:
- Por padrão, extrai dados do primeiro dia do mês atual até ontem
- Permite especificar datas customizadas via argumentos de linha de comando
- Compara com período anterior (365 dias antes) para análise comparativa

**Exemplo de uso**:
```bash
# Extrair dados do primeiro dia do mês até ontem (padrão)
python -m bots.omni_quality.extract

# Extrair dados de um período específico
python -m bots.omni_quality.extract 2025-08-01 2025-08-31
```

#### 2. Transformação (Transform)

Na etapa de transformação, o robô:

- **Leitura dos Arquivos**: Lê os arquivos Excel baixados na etapa de extração
- **Processamento de Abas**: Processa a aba "DETALHAMENTO DOS PEDIDOS" do arquivo Excel
- **Extração de Metadados**: Lê a aba "FILTROS" para informações adicionais
- **Normalização de Dados**:
  - Renomeia e padroniza colunas conforme mapeamento definido
  - Normaliza valores (remove espaços, caracteres especiais)
  - Converte tipos de dados (datas, strings)
- **Adição de Metadados**: Adiciona colunas de controle:
  - `arquivo_origem`: Nome do arquivo Excel original
  - `dt_carga`: Data/hora do processamento
- **Geração de CSVs**: Gera arquivos CSV processados na pasta `tratado/`

**Estrutura dos Dados Transformados**:

- `pdv`: Código do PDV
- `cod_pedido`: Código do pedido
- `separado_prazo`: Indica se o pedido foi separado no prazo (Sim/Não)
- `data_aprovacao`: Data de aprovação do pedido
- `data_prometida_consumidor`: Data prometida ao consumidor
- `data_pronto_retirada`: Data em que o pedido ficou pronto para retirada
- `tempo_medio_separacao`: Tempo médio de separação do pedido
- `quebra_estoque`: Indica se houve quebra de estoque (Sim/Não)
- `expirado_nao_retirado`: Indica se o pedido expirou sem retirada (Sim/Não)
- `arquivo_origem`: Nome do arquivo Excel original
- `dt_carga`: Data/hora do carregamento

**Exemplo de uso**:
```bash
python -m bots.omni_quality.transform
```

#### 3. Carregamento (Load)

Na etapa de carregamento, o robô:

- **Conexão com Banco de Dados**: Conecta ao banco de dados PostgreSQL utilizando credenciais do arquivo `connectioneverest.json`
- **Processamento de Arquivos**: Processa os arquivos CSV gerados na etapa de transformação
- **Estratégia de Carregamento**:
  - **Delete e Insert**: Remove registros existentes baseado no `arquivo_origem` antes de inserir novos dados
  - **Carregamento em Lote**: Utiliza `COPY` do PostgreSQL para inserção eficiente
  - **Atualização de Metadados**: Atualiza `dt_carga` com a data/hora atual do carregamento
- **Tabela de Destino**:
  - `extranet_gi_detalhe_pedidos_omni`: Dados detalhados de pedidos Omnichannel

**Características do Carregamento**:
- Processa apenas arquivos do dia atual
- Remove duplicatas baseado no arquivo de origem antes de inserir
- Atualiza timestamp de carga para rastreabilidade
- Utiliza transações para garantir integridade dos dados

**Exemplo de uso**:
```bash
python -m bots.omni_quality.load
```

### Fluxo Completo do Processo

```
┌─────────────────┐
│   EXTRACTION    │
│                 │
│ 1. Autenticação │
│ 2. Configuração │
│    de datas     │
│    (1º mês até  │
│    d-1)         │
│ 3. Download     │
│    Excel files  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  TRANSFORMATION │
│                 │
│ 1. Leitura      │
│    Excel        │
│ 2. Processamento│
│    Aba          │
│    DETALHAMENTO │
│ 3. Normalização │
│ 4. Geração CSV  │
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
│ 4. Atualização  │
│    metadados    │
└─────────────────┘
```

### Estrutura de Diretórios

```
downloads/
└── omni_quality/
    ├── rawdata/          # Arquivos Excel baixados
    └── tratado/          # CSVs processados
```

### Partes Interessadas

- **Equipe de E-commerce**: Monitora qualidade dos pedidos e performance operacional
- **Equipe de Business Intelligence**: Utiliza os dados para análises e relatórios
- **Gestão de Operações**: Acompanha métricas de separação, quebra de estoque e expiração
- **Equipe de Dados**: Mantém e monitora a execução do robô

### Dados Extraídos

O bot extrai informações sobre:
- Detalhamento de pedidos do e-commerce
- Separação de pedidos no prazo
- Tempo médio de separação
- Quebra de estoque por pedido
- Pedidos expirados não retirados
- Datas importantes do ciclo do pedido (aprovação, promessa, pronto para retirada)
- Comparação com período anterior (ano anterior varejo)

### Considerações Técnicas

- **Autenticação**: Utiliza sistema de autenticação da Extranet com chave de API
- **Tratamento de Erros**: Logs detalhados em cada etapa do processo
- **Idempotência**: Processo pode ser reexecutado sem duplicar dados (delete antes de insert)
- **Rastreabilidade**: Todos os registros contêm metadados de origem e carga
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes
- **Datas Padrão**: Por padrão, extrai do primeiro dia do mês até ontem, facilitando execuções mensais

### Execução Automatizada

O processo pode ser executado de forma automatizada através de:
- Agendadores de tarefas (cron, Task Scheduler)
- Pipelines de ETL
- Orquestradores de workflow

**Ordem recomendada de execução**:
1. `extract` - Baixar dados da Extranet
2. `transform` - Processar e normalizar dados
3. `load` - Carregar no banco de dados

### Scripts de Execução

Existem scripts auxiliares para facilitar a execução:

**PowerShell** (`run_omni_quality.ps1`):
```powershell
.\run_omni_quality.ps1 extract
.\run_omni_quality.ps1 transform
.\run_omni_quality.ps1 load

# Com datas customizadas
.\run_omni_quality.ps1 extract -StartDate "2025-08-01" -EndDate "2025-08-31"
```

**Batch** (`run_omni_extract.bat`):
```batch
run_omni_extract.bat
```

