# Bot Extranet Fidelidade - Descrição do Processo

## 3. DESCRIÇÃO DO PROCESSO

Este robô é responsável por extrair, transformar e carregar dados relacionados ao Programa de Fidelidade da Extranet do Grupo Boticário. O processo segue o padrão ETL (Extract, Transform, Load) e é executado de forma automatizada, garantindo a atualização regular e confiável dos dados.

### Visão Geral

O bot `extranet_fidelidade` processa dados de boletos de fidelidade em duas dimensões:
- **PDV**: Dados agregados por ponto de venda
- **CONSULTOR**: Dados agregados por consultor

### Etapas do Processo

#### 1. Extração (Extract)

Na etapa de extração, o robô:

- **Autenticação**: Realiza login na plataforma Extranet utilizando credenciais armazenadas em arquivo JSON (`login_extranet.json`)
- **Configuração de Endpoints**: Configura requisições para os últimos 3 dias (d, d-1, d-2) a partir da data especificada
- **Download de Relatórios**: Realiza download de relatórios em formato Excel através da API:
  - **Endpoint**: `https://clube-fidelidade.prd.franqueado.grupoboticario.digital/coupon-with-redemption`
  - **Parâmetros principais**:
    - Agregação por CP (Código do PDV/Consultor)
    - Período atual: data específica (um dia por execução)
    - Período anterior: 364 dias antes (ano anterior varejo)
    - Filtros: Todos os pilares, dias úteis, sem transferências
  - **Formato do arquivo**: `fidelidade_DD-MM-YYYY.xlsx`

**Características da Extração**:
- Extrai apenas um dia por execução (start_date e end_date devem ser iguais)
- Por padrão, extrai dados de ontem (d-1) se nenhuma data for especificada
- Gera endpoints para os últimos 3 dias para garantir cobertura

**Exemplo de uso**:
```bash
# Extrair dados de ontem (padrão)
python -m bots.extranet_fidelidade.extract

# Extrair dados de uma data específica
python -m bots.extranet_fidelidade.extract 2025-11-03 2025-11-03
```

#### 2. Transformação (Transform)

Na etapa de transformação, o robô:

- **Leitura dos Arquivos**: Lê os arquivos Excel baixados na etapa de extração
- **Processamento de Abas**: Processa duas abas separadas do arquivo Excel:
  - **CONSULTOR**: Dados agregados por consultor
  - **PDV**: Dados agregados por ponto de venda
- **Extração de Metadados**: Extrai a data do relatório da aba "FILTROS"
- **Normalização de Dados**:
  - Renomeia e padroniza colunas (remove multiindex, normaliza nomes)
  - Normaliza valores (remove espaços, caracteres especiais)
  - Converte tipos de dados (datas, números inteiros, strings)
- **Adição de Metadados**: Adiciona colunas de controle:
  - `data`: Data do relatório (formato YYYY-MM-DD)
  - `arquivo_origem`: Nome do arquivo Excel original
  - `dt_carga`: Data/hora do processamento
- **Geração de CSVs**: Gera arquivos CSV separados:
  - `tratado_consultor/`: CSVs com dados de consultores
  - `tratado_pdv/`: CSVs com dados de PDVs

**Estrutura dos Dados Transformados**:

**PDV**:
- `data`: Data do relatório
- `pdv`: Código do PDV
- `boletos_fidelidade_resgate`: Quantidade de boletos de fidelidade com resgate no período atual
- `boletos_fidelidade`: Quantidade total de boletos de fidelidade no período atual
- `arquivo_origem`: Nome do arquivo Excel original
- `dt_carga`: Data/hora do carregamento

**CONSULTOR**:
- `data`: Data do relatório
- `consultor`: Código do consultor
- `boletos_fidelidade_resgate`: Quantidade de boletos de fidelidade com resgate no período atual
- `boletos_fidelidade`: Quantidade total de boletos de fidelidade no período atual
- `arquivo_origem`: Nome do arquivo Excel original
- `dt_carga`: Data/hora do carregamento

**Exemplo de uso**:
```bash
python -m bots.extranet_fidelidade.transform
```

#### 3. Carregamento (Load)

Na etapa de carregamento, o robô:

- **Conexão com Banco de Dados**: Conecta ao banco de dados PostgreSQL utilizando credenciais do arquivo `connectioneverest.json`
- **Processamento de Arquivos**: Processa os arquivos CSV gerados na etapa de transformação
- **Estratégia de Carregamento**:
  - **Delete e Insert**: Remove registros existentes baseado no `arquivo_origem` antes de inserir novos dados
  - **Carregamento em Lote**: Utiliza `COPY` do PostgreSQL para inserção eficiente
  - **Atualização de Metadados**: Atualiza `dt_carga` com a data/hora atual do carregamento
- **Tabelas de Destino**:
  - `extranet_gi_boletos_fidelidade`: Dados de PDV
  - `extranet_gi_boletos_fidelidade_consultor`: Dados de consultores

**Características do Carregamento**:
- Processa apenas arquivos do dia atual
- Remove duplicatas baseado no arquivo de origem antes de inserir
- Atualiza timestamp de carga para rastreabilidade
- Utiliza transações para garantir integridade dos dados

**Exemplo de uso**:
```bash
python -m bots.extranet_fidelidade.load
```

### Fluxo Completo do Processo

```
┌─────────────────┐
│   EXTRACTION    │
│                 │
│ 1. Autenticação │
│ 2. Configuração │
│    de endpoints │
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
│    Abas (PDV/   │
│    CONSULTOR)   │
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
└── extranet_fidelidade/
    ├── rawdata/              # Arquivos Excel baixados
    ├── tratado_consultor/    # CSVs processados - Consultores
    └── tratado_pdv/          # CSVs processados - PDVs
```

### Partes Interessadas

- **Equipe de Business Intelligence**: Utiliza os dados para análises e relatórios
- **Gestão de Fidelidade**: Monitora performance do programa de fidelidade
- **Equipe de Dados**: Mantém e monitora a execução do robô

### Dados Extraídos

O bot extrai informações sobre:
- Quantidade de boletos de fidelidade emitidos
- Quantidade de boletos de fidelidade com resgate
- Agregação por PDV (Ponto de Venda)
- Agregação por Consultor
- Comparação com período anterior (ano anterior varejo)

### Considerações Técnicas

- **Autenticação**: Utiliza sistema de autenticação da Extranet com chave de API
- **Tratamento de Erros**: Logs detalhados em cada etapa do processo
- **Idempotência**: Processo pode ser reexecutado sem duplicar dados (delete antes de insert)
- **Rastreabilidade**: Todos os registros contêm metadados de origem e carga
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes

### Execução Automatizada

O processo pode ser executado de forma automatizada através de:
- Agendadores de tarefas (cron, Task Scheduler)
- Pipelines de ETL
- Orquestradores de workflow

**Ordem recomendada de execução**:
1. `extract` - Baixar dados da Extranet
2. `transform` - Processar e normalizar dados
3. `load` - Carregar no banco de dados

