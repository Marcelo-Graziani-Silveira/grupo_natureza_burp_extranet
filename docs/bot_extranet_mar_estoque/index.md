# Bot MAR Estoque - Descrição do Processo

## 3. DESCRIÇÃO DO PROCESSO

Este robô é responsável por extrair, transformar e carregar dados relacionados ao estoque de produtos do sistema MAR (Market Analytics & Reports) do Grupo Boticário. O processo segue o padrão ETL (Extract, Transform, Load) e é executado de forma automatizada, garantindo a atualização regular e confiável dos dados de estoque.

### Visão Geral

O bot `mar_estoque` processa dados de estoque de produtos, incluindo informações sobre:
- Estoque atual e em trânsito
- Pedidos pendentes
- Cobertura de estoque (alvo, atual, projetada)
- Informações de produtos (SKU, descrição, categoria, classe)
- Dados separados por segmento: Loja e Vendas Direta (VD)
- Dados por marca e segmento

### Etapas do Processo

#### 1. Extração (Extract)

Na etapa de extração, o robô:

- **Autenticação**: Realiza login no sistema MAR utilizando credenciais armazenadas em arquivo JSON (`mar_user_extranet.json`)
- **Inicialização do Cliente MAR**: Utiliza `MARClient` para interagir com a API MAR
- **Geração de Relatórios STOCK**: Gera dois relatórios separados:
  - **Relatório Loja**: Para lojas físicas (lista de códigos de loja)
  - **Relatório Vendas Direta**: Para pontos de venda direta (lista de códigos VD)
- **Download de Relatórios**: Realiza download de relatórios em formato ZIP contendo arquivos CSV:
  - **Tipo de Relatório**: STOCK (Estoque)
  - **Formato**: CSV compactado em ZIP
  - **CP ID**: "10145"
  - **Arquivos gerados**:
    - `relatorio_estoque_stock_lojas.zip`
    - `relatorio_estoque_stock_vd.zip`

**Lista de Lojas Processadas**:
- **Lojas**: 44 códigos de loja (ex: 23259, 910030, 22241, etc.)
- **Vendas Direta**: 11 códigos VD (ex: 22242, 23092, 22628, etc.)

**Características da Extração**:
- Utiliza API específica do sistema MAR (não Extranet padrão)
- Gera relatórios separados por segmento (Loja e VD)
- Arquivos são salvos em formato ZIP contendo CSVs
- Requer autenticação específica do MAR

**Exemplo de uso**:
```bash
python -m bots.mar_estoque.extract
```

#### 2. Transformação (Transform)

Na etapa de transformação, o robô:

- **Descompactação de Arquivos ZIP**: Descompacta os arquivos ZIP baixados em diretórios separados:
  - Arquivos com "loja" no nome → `tratado_loja/`
  - Arquivos com "vd" no nome → `tratado_vd/`
- **Processamento de CSVs**: Processa todos os arquivos CSV extraídos:
  - Lê cada arquivo CSV individual
  - Adiciona colunas de metadados:
    - `MARCA`: Determinada pela descrição do produto ou nome do arquivo
    - `SEGMENTO`: "Loja" ou "Vendas Direta" (baseado na pasta)
- **Definição de Marca**: 
  - Verifica se a descrição contém palavras-chave "OUI" ou "O.U.I"
  - Se sim, marca como "OUI"
  - Caso contrário, usa o nome do arquivo (sem extensão) como marca
- **Consolidação de Dados**: Junta todos os CSVs em dois arquivos consolidados:
  - **Arquivo Consolidado** (`estoque_consolidado_YYYY-MM-DD.csv`):
    - Apenas informações de produto (SKU, descrição, categoria, etc.)
    - Remove duplicatas por SKU
    - Remove hífens do campo `SKU_PARA`
  - **Arquivo Completo** (`estoque_completo_YYYY-MM-DD.csv`):
    - Todas as informações incluindo dados de estoque por PDV
    - Mantém todos os registros (não remove duplicatas)
- **Normalização de Dados**:
  - Renomeia colunas conforme mapeamento definido
  - Normaliza caracteres especiais e acentuação
  - Converte tipos de dados (strings, timestamps, inteiros, floats)
  - Converte espaços em underscores nas colunas
- **Adição de Metadados**: Adiciona colunas de controle:
  - `dt_carga`: Data/hora do processamento
  - `arquivo_origem`: Nome do arquivo consolidado gerado

**Estrutura dos Dados Transformados - Consolidado**:

- `sku`: Código SKU do produto
- `sku_para`: Código SKU para (sem hífens)
- `descricao`: Descrição do produto
- `categoria`: Categoria do produto
- `classe`: Classe do produto
- `fases_produto`: Fase do produto
- `data_lancamento`: Data de lançamento
- `data_desativacao`: Data de desativação
- `marca`: Marca do produto (determinada automaticamente)
- `segmento`: Segmento ("Loja" ou "Vendas Direta")
- `dt_carga`: Data/hora do carregamento

**Estrutura dos Dados Transformados - Completo**:

- Todas as colunas do consolidado, mais:
- `pdv`: Código do PDV
- `estoque_atual`: Estoque atual do produto no PDV
- `estoque_em_transito`: Estoque em trânsito
- `pedido_pendente`: Pedidos pendentes
- `cobertura_alvo`: Cobertura alvo de estoque
- `estoque_de_seguranca`: Estoque de segurança
- `ddv_previsto`: Dias de venda previstos
- `cobertura_atual`: Cobertura atual de estoque
- `cobertura_atual_mais_transito`: Cobertura atual incluindo trânsito
- `cobertura_projetada`: Cobertura projetada
- `arquivo_origem`: Nome do arquivo consolidado gerado

**Mapeamento de Colunas**:
- `SKU` → `sku`
- `SKU_PARA` → `sku_para`
- `DESCRICAO` → `descricao`
- `CATEGORIA` → `categoria`
- `CLASSE` → `classe`
- `FASES PRODUTO` → `fases_produto`
- `LANCAMENTO` → `data_lancamento`
- `DESATIVACAO` → `data_desativacao`
- `PDV` → `pdv`
- `ESTOQUE ATUAL` → `estoque_atual`
- `ESTOQUE EM TRANSITO` → `estoque_em_transito`
- `PEDIDO PENDENTE` → `pedido_pendente`
- `COBERTURA ALVO` → `cobertura_alvo`
- `ESTOQUE DE SEGURANCA` → `estoque_de_seguranca`
- `DDV PREVISTO` → `ddv_previsto`
- `COBERTURA ATUAL` → `cobertura_atual`
- `COBERTURA ATUAL + TRANSITO` → `cobertura_atual_mais_transito`
- `COBERTURA PROJETADA` → `cobertura_projetada`
- `MARCA` → `marca`
- `SEGMENTO` → `segmento`

**Exemplo de uso**:
```bash
python -m bots.mar_estoque.transform
```

#### 3. Carregamento (Load)

Na etapa de carregamento, o robô:

- **Conexão com Banco de Dados**: Conecta ao banco de dados PostgreSQL usando credenciais de `connectioneverest.json`
- **Processamento de Arquivo Consolidado**: 
  - Carrega o arquivo consolidado (`estoque_consolidado_YYYY-MM-DD.csv`)
  - **Tabela de Destino**: `extranet_mar_estoque`
  - **Estratégia**: Insert apenas de SKUs novos (não presentes no banco)
  - Compara SKUs do arquivo com SKUs existentes no banco
  - Insere apenas registros com SKUs novos usando `executemany`
- **Processamento de Arquivo Completo**:
  - Carrega o arquivo completo (`estoque_completo_YYYY-MM-DD.csv`)
  - **Tabela de Destino**: `extranet_mar_estoque_completo`
  - **Estratégia**: Delete e Insert baseado no `arquivo_origem`
  - Remove registros existentes com o mesmo `arquivo_origem`
  - Insere novos dados usando `COPY` do PostgreSQL
- **Tratamento de Valores Nulos**: Substitui valores NaN/NaT por None antes da inserção

**Estratégias de Carregamento**:

1. **Tabela Consolidada** (`extranet_mar_estoque`):
   - Insert apenas de SKUs novos
   - Não remove dados existentes
   - Mantém histórico de produtos

2. **Tabela Completa** (`extranet_mar_estoque_completo`):
   - Delete e Insert baseado em `arquivo_origem`
   - Permite reprocessamento completo
   - Mantém apenas dados do último processamento

**Exemplo de uso**:
```bash
python -m bots.mar_estoque.load
```

### Fluxo Completo do Processo

```
┌─────────────────┐
│   EXTRACTION    │
│                 │
│ 1. Autenticação │
│    MAR          │
│ 2. Gera         │
│    Relatório    │
│    Loja (ZIP)   │
│ 3. Gera         │
│    Relatório    │
│    VD (ZIP)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  TRANSFORMATION │
│                 │
│ 1. Descompacta  │
│    ZIPs         │
│ 2. Processa     │
│    CSVs         │
│ 3. Define       │
│    Marca        │
│ 4. Adiciona     │
│    Segmento     │
│ 5. Consolida    │
│    (2 arquivos) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     LOAD        │
│                 │
│ 1. Conexão BD   │
│ 2. Insert SKUs  │
│    novos        │
│    (tabela 1)   │
│ 3. Delete e     │
│    Insert       │
│    completo     │
│    (tabela 2)   │
└─────────────────┘
```

### Estrutura de Diretórios

```
downloads/
└── mar_estoque/
    ├── rawdata/              # Arquivos ZIP baixados
    │                         # relatorio_estoque_stock_lojas.zip
    │                         # relatorio_estoque_stock_vd.zip
    ├── tratado_loja/        # CSVs extraídos do ZIP de lojas
    ├── tratado_vd/          # CSVs extraídos do ZIP de VD
    ├── tratado/             # CSV consolidado (produtos únicos)
    └── tratado_completo/    # CSV completo (todos os registros)
```

### Tabelas de Destino

1. **extranet_mar_estoque**: Dados consolidados de produtos
   - Campos principais: `sku`, `sku_para`, `descricao`, `categoria`, `classe`, `fases_produto`, `data_lancamento`, `data_desativacao`, `marca`, `segmento`
   - Estratégia: Insert apenas de SKUs novos
   - Mantém histórico de produtos

2. **extranet_mar_estoque_completo**: Dados completos de estoque por PDV
   - Campos principais: Todos os campos do consolidado mais dados de estoque por PDV (`pdv`, `estoque_atual`, `estoque_em_transito`, `pedido_pendente`, `cobertura_alvo`, etc.)
   - Estratégia: Delete e Insert baseado em `arquivo_origem`
   - Mantém apenas dados do último processamento

### Considerações Técnicas

- **Autenticação MAR**: Utiliza sistema de autenticação específico do MAR (não Extranet padrão)
- **Múltiplos Arquivos**: Processa múltiplos CSVs consolidados em dois arquivos finais
- **Descompactação**: Descompacta arquivos ZIP antes do processamento
- **Definição de Marca**: Lógica especial para identificar marca "OUI" baseada em palavras-chave
- **Duas Tabelas**: Carrega dados em duas tabelas com estratégias diferentes
- **Tratamento de Valores Nulos**: Substitui NaN/NaT por None antes da inserção
- **Performance**: Utiliza COPY do PostgreSQL para inserção eficiente de grandes volumes
- **Idempotência**: Processo pode ser reexecutado (consolidado: apenas novos SKUs, completo: replace completo)

### Execução Automatizada

O processo pode ser executado de forma automatizada através de:
- Agendadores de tarefas (cron, Task Scheduler)
- Pipelines de ETL
- Orquestradores de workflow

**Ordem recomendada de execução**:
1. `extract` - Baixar relatórios MAR STOCK (gera 2 arquivos ZIP)
2. `transform` - Descompactar, processar e consolidar dados (gera 2 CSVs consolidados)
3. `load` - Carregar no banco de dados (carrega em 2 tabelas com estratégias diferentes)

### Validações e Regras de Negócio

- **Lista de Lojas Fixa**: Utiliza listas pré-definidas de códigos de loja e VD
- **Definição de Marca**: Marca "OUI" é identificada por palavras-chave na descrição
- **Remoção de Duplicatas**: Arquivo consolidado remove duplicatas por SKU
- **Segmentação**: Dados são separados por segmento (Loja ou Vendas Direta)
- **SKU_PARA**: Remove hífens do campo `SKU_PARA` no arquivo consolidado
- **Valores Nulos**: Tratamento especial para valores NaN/NaT convertendo para None

### Exemplo de Execução Completa

```bash
# 1. Extração (gera 2 arquivos ZIP)
python -m bots.mar_estoque.extract

# 2. Transformação (descompacta, processa e consolida em 2 CSVs)
python -m bots.mar_estoque.transform

# 3. Carregamento (carrega em 2 tabelas)
python -m bots.mar_estoque.load
```

### Observações Importantes

- O bot utiliza API específica do sistema MAR (não Extranet padrão)
- Requer credenciais específicas do MAR (`mar_user_extranet.json`)
- Processa dados de dois segmentos diferentes (Loja e Vendas Direta)
- Gera dois arquivos consolidados: um com produtos únicos e outro completo
- A marca é determinada automaticamente baseada na descrição do produto
- O arquivo consolidado remove duplicatas por SKU
- O arquivo completo mantém todos os registros incluindo dados por PDV
- Duas tabelas são utilizadas: uma para produtos (insert apenas novos) e outra para dados completos (replace completo)

