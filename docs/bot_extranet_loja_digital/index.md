# Bot Extranet Loja Digital - Descrição do Processo

## 3. DESCRIÇÃO DO PROCESSO

Este robô é responsável por extrair, transformar e carregar dados relacionados à performance da Loja Digital da Extranet do Grupo Boticário. O processo segue o padrão ETL (Extract, Transform, Load) e é executado de forma automatizada, garantindo a atualização regular e confiável dos dados de performance da loja digital.

### Visão Geral

O bot `loja_digital` processa dados de performance da loja digital, incluindo informações sobre:
- Clientes encaminhados e atendidos
- Tempo médio de espera ajustado (TME)
- Clientes convertidos e percentual de conversão
- Receita e boleto médio
- Dados separados por origem: ACTIVE (ativo) e RECEPTIVE (receptivo)

### Etapas do Processo

#### 1. Extração (Extract)

Na etapa de extração, o robô:

- **Autenticação**: Realiza login na plataforma Extranet utilizando credenciais armazenadas em arquivo JSON (`login_extranet.json`)
- **Configuração de Datas**: Por padrão, extrai dados de 3 dias atrás (d-3) até ontem (d-1)
- **Download por Dia e Origem**: Para cada dia do período, realiza download de dados para ambas as origens:
  - **ACTIVE**: Leads ativos (prospecção ativa)
  - **RECEPTIVE**: Leads receptivos (atendimento receptivo)
- **Download de Relatórios**: Realiza download de relatórios em formato Excel através da API:
  - **Endpoint**: `https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators`
  - **Parâmetros principais**:
    - Agregação: Por PDV
    - Ordenação: Por clientes encaminhados (DESC)
    - Período atual: Mesmo dia para início e fim (dados diários)
    - Período anterior: Mesmo dia do ano anterior (365 dias antes)
    - Origem do lead: ACTIVE ou RECEPTIVE (uma requisição por origem)
    - Filtros: Todos os pilares, dias úteis
  - **Formato do arquivo**: `lj_digital_{origem}_{DD-MM-YYYY}.xlsx`
    - Exemplo: `lj_digital_active_15-12-2025.xlsx`
    - Exemplo: `lj_digital_receptive_15-12-2025.xlsx`

**Características da Extração**:
- Por padrão, extrai dados de 3 dias (d-3 até d-1)
- Permite especificar datas customizadas via argumentos de linha de comando
- Gera um arquivo por dia e por origem (ACTIVE e RECEPTIVE)
- Compara com período anterior (mesmo dia do ano anterior) para análise comparativa
- Para um período de 3 dias, gera 6 arquivos (3 dias × 2 origens)

**Exemplo de uso**:
```bash
# Extrair dados de d-3 até d-1 (padrão)
python -m bots.loja_digital.extract

# Extrair dados de um período específico
python -m bots.loja_digital.extract 2025-08-01 2025-08-31
```

#### 2. Transformação (Transform)

Na etapa de transformação, o robô:

- **Leitura dos Arquivos**: Lê os arquivos Excel baixados na etapa de extração
- **Processamento por Origem**: Processa separadamente arquivos ACTIVE e RECEPTIVE
- **Leitura de Abas**: 
  - **Aba "PDV"**: Dados principais de performance por PDV
  - **Aba "FILTROS"**: Metadados incluindo a data de referência
- **Extração de Data**: Extrai a data dos filtros usando expressão regular
- **Normalização de Dados**:
  - Renomeia e padroniza colunas conforme mapeamento definido
  - Normaliza caracteres especiais e acentuação
  - Converte tipos de dados (timestamps, strings, inteiros, floats)
- **Adição de Metadados**: Adiciona colunas de controle:
  - `data`: Data extraída dos filtros (formato YYYY-MM-DD)
  - `origem`: 'ativo' para ACTIVE ou 'receptivo' para RECEPTIVE
  - `arquivo_origem`: Nome do arquivo Excel original
  - `dt_carga`: Data/hora do processamento
- **Geração de CSVs**: Gera arquivos CSV na pasta `tratado/`

**Estrutura dos Dados Transformados**:

- `data`: Data de referência (YYYY-MM-DD)
- `origem`: Origem do lead ('ativo' ou 'receptivo')
- `cod_pdv`: Código do PDV
- `clientes_encaminhados`: Quantidade de clientes encaminhados
- `clientes_atendidos`: Quantidade de clientes atendidos
- `tme_ajustado`: Tempo médio de espera ajustado
- `clientes_convertidos`: Quantidade de clientes convertidos
- `percentual_conversao`: Percentual de conversão
- `receita_reais`: Receita em reais
- `boleto_medio_reais`: Boleto médio em reais
- `arquivo_origem`: Nome do arquivo Excel original
- `dt_carga`: Data/hora do carregamento

**Mapeamento de Colunas**:
- `PDV` → `cod_pdv`
- `CLIENTES ENCAMINHADOS` → `clientes_encaminhados`
- `CLIENTES ATENDIDOS` → `clientes_atendidos`
- `TME AJUSTADO` → `tme_ajustado`
- `CLIENTES CONVERTIDOS` → `clientes_convertidos`
- `% CONVERSÃO` → `percentual_conversao`
- `RECEITA (R$)` → `receita_reais`
- `BOLETO MEDIO (R$)` → `boleto_medio_reais`

**Exemplo de uso**:
```bash
python -m bots.loja_digital.transform
```

#### 3. Carregamento (Load)

Na etapa de carregamento, o robô:

- **Conexão com Banco de Dados**: Conecta ao banco de dados PostgreSQL
- **Processamento de Arquivos**: Processa os arquivos CSV gerados na etapa de transformação
- **Estratégia de Carregamento**:
  - **Delete e Insert**: Remove registros existentes baseado no `arquivo_origem` antes de inserir novos dados
  - **Carregamento em Lote**: Utiliza `COPY` do PostgreSQL para inserção eficiente
  - **Atualização de dt_carga**: Atualiza o campo `dt_carga` com a data/hora atual do carregamento
- **Tabelas de Destino**:
  - `extranet_gi_loja_digital`: Tabela única que armazena dados de ambas as origens (ACTIVE e RECEPTIVE)

**Características do Carregamento**:
- Logs detalhados de cada etapa (arquivos encontrados, linhas deletadas, linhas inseridas)
- Tratamento de erros com mensagens descritivas
- Validação de tipos de dados antes da inserção
- Atualização automática do campo `dt_carga` após inserção

**Exemplo de uso**:
```bash
python -m bots.loja_digital.load
```

### Fluxo Completo do Processo

```
┌─────────────────┐
│   EXTRACTION    │
│                 │
│ 1. Autenticação │
│ 2. Para cada dia│
│    do período:  │
│    - ACTIVE     │
│    - RECEPTIVE  │
│ 3. Download     │
│    Excel files  │
│    (N dias × 2)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  TRANSFORMATION │
│                 │
│ 1. Separa por   │
│    origem       │
│ 2. Leitura      │
│    Aba PDV      │
│ 3. Leitura      │
│    Aba FILTROS  │
│ 4. Extrai data  │
│ 5. Normalização │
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
│ 4. Atualiza     │
│    dt_carga     │
└─────────────────┘
```

### Estrutura de Diretórios

```
downloads/
└── extranet_loja_digital/
    ├── rawdata/              # Arquivos Excel baixados
    │                         # Formato: lj_digital_{origem}_{DD-MM-YYYY}.xlsx
    └── tratado/             # CSVs processados
```

### Tabelas de Destino

**extranet_gi_loja_digital**: Dados de performance da loja digital
- Campos principais: `data`, `origem`, `cod_pdv`, `clientes_encaminhados`, `clientes_atendidos`, `tme_ajustado`, `clientes_convertidos`, `percentual_conversao`, `receita_reais`, `boleto_medio_reais`
- Armazena dados de ambas as origens (ACTIVE e RECEPTIVE) na mesma tabela
- Identificação por `origem`: 'ativo' ou 'receptivo'

### Considerações Técnicas

- **Autenticação**: Utiliza sistema de autenticação da Extranet com chave de API
- **Dados Diários**: Cada requisição extrai dados de um único dia
- **Múltiplas Origens**: Processa duas origens diferentes (ACTIVE e RECEPTIVE) para cada dia
- **Extração de Data**: Extrai a data dos filtros do Excel usando expressão regular
- **Tratamento de Erros**: Logs detalhados em cada etapa do processo
- **Idempotência**: Processo pode ser reexecutado sem duplicar dados (delete antes de insert)
- **Rastreabilidade**: Todos os registros contêm metadados de origem e carga
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes
- **Validação de Tipos**: Conversão e validação de tipos de dados antes da inserção

### Execução Automatizada

O processo pode ser executado de forma automatizada através de:
- Agendadores de tarefas (cron, Task Scheduler)
- Pipelines de ETL
- Orquestradores de workflow

**Ordem recomendada de execução**:
1. `extract` - Baixar dados da Extranet (gera múltiplos arquivos: um por dia e origem)
2. `transform` - Processar e normalizar dados (processa ACTIVE e RECEPTIVE separadamente)
3. `load` - Carregar no banco de dados (carrega tudo na mesma tabela)

### Validações e Regras de Negócio

- **Validação de Datas**: Verifica se a data de início é anterior ou igual à data de fim
- **Formato de Datas**: Aceita apenas datas no formato YYYY-MM-DD
- **Período Padrão**: Se não especificado, usa d-3 até d-1 (3 dias de dados)
- **Período Anterior**: Sempre calcula período anterior como mesmo dia do ano anterior (365 dias antes)
- **Origem dos Dados**: Separação clara entre leads ativos (ACTIVE) e receptivos (RECEPTIVE)
- **Extração de Data**: Se a data não for encontrada nos filtros, o arquivo é ignorado com aviso

### Exemplo de Execução Completa

```bash
# 1. Extração (gera 6 arquivos para 3 dias: 3 × 2 origens)
python -m bots.loja_digital.extract

# 2. Transformação (processa os 6 arquivos e gera 6 CSVs)
python -m bots.loja_digital.transform

# 3. Carregamento (carrega os 6 CSVs na tabela)
python -m bots.loja_digital.load
```

### Observações Importantes

- O bot processa dados diários, não mensais
- Cada dia requer duas requisições (uma para ACTIVE e outra para RECEPTIVE)
- Os dados são consolidados em uma única tabela, diferenciados pelo campo `origem`
- A data é extraída da aba FILTROS do Excel, não do nome do arquivo
- O campo `origem` no banco de dados usa valores 'ativo' e 'receptivo' (minúsculas)

