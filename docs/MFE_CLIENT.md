# Cliente MFE - Relatórios de Portfolio

Este documento descreve como usar o cliente MFE para gerar e baixar relatórios de portfolio do sistema Extranet.

## Visão Geral

O cliente MFE permite:
- Gerar relatórios de portfolio por business unit
- Aguardar conclusão dos relatórios
- Baixar arquivos exportados
- Listar todos os arquivos exportados
- Verificar status de relatórios específicos

## Estrutura dos Arquivos

```
src/extranet/
├── mfe_user.py      # Classe para gerenciar usuários MFE
├── mfe_client.py    # Cliente principal MFE
└── mfe_reports.py   # Gerenciador de relatórios MFE
```

## Configuração Inicial

### 1. Criar usuário MFE

```python
from src.extranet.mfe_user import MFEUser

user = MFEUser(
    id="seu_user_id",
    name="seu_email@e-boticario.com.br",
    password="sua_senha",
    display_name="Seu Nome Completo",
    email="seu_email@e-boticario.com.br"
)
```

### 2. Inicializar cliente

```python
from src.extranet.mfe_client import MFEClient

client = MFEClient(user)
```

### 3. Autenticar

```python
client.authenticate()
```

## Uso Básico

### Gerar relatório completo

```python
from pathlib import Path

# Gerar relatório completo (criar, aguardar e baixar)
save_path = Path("downloads/portfolio_bot.csv")

file_path = client.generate_portfolio_report(
    business_unit="BOT",
    save_path=save_path,
    file_type="csv"
)
```

### Criar relatório e aguardar separadamente

```python
# 1. Criar relatório
request_id = client.create_portfolio_export_only(
    business_unit="BOT",
    file_type="csv"
)

# 2. Aguardar conclusão
report_data = client.wait_for_export_completion(request_id)

# 3. Baixar arquivo
download_path = Path("downloads/portfolio_bot.csv")
file_path = client.download_existing_report(request_id, download_path)
```

## Parâmetros Disponíveis

### Parâmetros obrigatórios:
- `business_unit`: Unidade de negócio (ex: "BOT")
- `save_path`: Caminho onde salvar o arquivo
- `file_type`: Tipo do arquivo ("csv" ou "xlsx")

### Parâmetros opcionais:
- `channel`: Canal (string vazia por padrão)
- `cycle`: Ciclo (string vazia por padrão)
- `page`: Página (1 por padrão)
- `limit`: Limite de registros (30 por padrão)
- `order`: Campo para ordenação ("cycleCode" por padrão)
- `sort`: Direção da ordenação ("ASC" por padrão)
- `search`: Termo de busca (string vazia por padrão)
- `hidden_columns`: Colunas ocultas (string vazia por padrão)

## Métodos Disponíveis

### MFEClient

- `authenticate()`: Realiza autenticação no sistema
- `generate_portfolio_report()`: Fluxo completo de geração e download
- `create_portfolio_export_only()`: Apenas cria o relatório
- `check_export_status()`: Verifica status de um relatório
- `get_all_exported_files()`: Lista todos os arquivos exportados
- `wait_for_export_completion()`: Aguarda conclusão de um relatório
- `download_existing_report()`: Baixa relatório existente

### MFEReportManager

- `create_portfolio_export()`: Cria novo relatório
- `get_exported_files()`: Obtém lista de arquivos exportados
- `find_file_by_id()`: Encontra arquivo por ID
- `wait_for_export_completion()`: Aguarda conclusão
- `download_report()`: Faz download do arquivo
- `generate_portfolio_report()`: Fluxo completo
- `download_existing_report()`: Baixa relatório existente

## Exemplos de Uso

### Exemplo 1: Relatório básico

```python
from pathlib import Path
from src.extranet.mfe_client import MFEClient
from src.extranet.mfe_user import MFEUser

# Configurar usuário
user = MFEUser(
    id="seu_id",
    name="seu_email@e-boticario.com.br",
    password="sua_senha",
    display_name="Seu Nome",
    email="seu_email@e-boticario.com.br"
)

# Inicializar e autenticar
client = MFEClient(user)
client.authenticate()

# Gerar relatório
save_path = Path("downloads/portfolio.csv")
file_path = client.generate_portfolio_report(
    business_unit="BOT",
    save_path=save_path,
    file_type="csv"
)
print(f"Relatório salvo em: {file_path}")
```

### Exemplo 2: Relatório com parâmetros personalizados

```python
file_path = client.generate_portfolio_report(
    business_unit="BOT",
    save_path=Path("downloads/portfolio_detalhado.csv"),
    file_type="csv",
    channel="FRANQUIA",
    cycle="2024-01",
    page=1,
    limit=100,
    order="productCode",
    sort="DESC",
    search="perfume",
    hidden_columns="price,stock"
)
```

### Exemplo 3: Listar arquivos exportados

```python
# Obter todos os arquivos exportados
files = client.get_all_exported_files()

for file_data in files:
    print(f"Arquivo: {file_data.get('fileName')}")
    print(f"Status: {file_data.get('status')}")
    print(f"Data: {file_data.get('lastModified')}")
    print("---")
```

### Exemplo 4: Verificar status específico

```python
# Verificar status de um relatório
request_id = "6880e6c3774a846c777e51bb"
status_data = client.check_export_status(request_id)

if status_data:
    print(f"Status: {status_data.get('status')}")
    print(f"Arquivo: {status_data.get('fileName')}")
    if status_data.get('status') == 'completed':
        print(f"URL de download: {status_data.get('downloadUrl')}")
else:
    print("Relatório não encontrado")
```

## Tratamento de Erros

O cliente inclui tratamento de erros robusto:

```python
try:
    client.authenticate()
    file_path = client.generate_portfolio_report(
        business_unit="BOT",
        save_path=Path("downloads/portfolio.csv"),
        file_type="csv"
    )
except Exception as e:
    print(f"Erro: {e}")
    # Tratar erro apropriadamente
```

## Logs

O cliente utiliza o sistema de logs configurado:

```python
from utils.logger import setup_logger

logger = setup_logger(__name__)
logger.info("Iniciando geração de relatório")
```

## Endpoints Utilizados

- `GET /portfolio`: Criar relatório de portfolio
- `GET /getFilesExported`: Listar arquivos exportados

## Headers Utilizados

- `Authorization`: Bearer token
- `X-Api-Key`: Chave da API
- `User-Agent`: Navegador simulado
- `Referer`: Extranet
- `Origin`: Extranet

## Limitações

- Tempo máximo de espera padrão: 5 minutos
- Intervalo de verificação padrão: 10 segundos
- Tipos de arquivo suportados: CSV e XLSX
- Business units devem ser válidos no sistema 