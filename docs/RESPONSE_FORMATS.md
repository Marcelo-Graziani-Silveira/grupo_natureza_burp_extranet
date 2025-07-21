# Formatos de Resposta dos Relatórios MAR

## Visão Geral

Os relatórios MAR (SEM e STOCK) retornam diferentes formatos de resposta, mesmo seguindo o mesmo fluxo de criação, verificação e download.

## Diferenças nos Formatos de Resposta

### Relatório SEM (Reposição)

**Resposta de Criação:**
```json
{
  "requestId": "687e51c3614e7a0d5f0bb77e",
  "status": "CREATED"
}
```

**Campo de ID:** `requestId`

### Relatório STOCK (Estoque)

**Resposta de Criação:**
```json
{
  "id": "687e7a190a1e1e49ec4e99a9",
  "status": "CREATED"
}
```

**Campo de ID:** `id`

## Implementação no Código

O sistema foi adaptado para lidar com ambos os formatos automaticamente:

```python
# STOCK retorna "id", SEM retorna "requestId"
if report_type == "STOCK":
    request_id = data.get('id')
else:
    request_id = data.get('requestId')

if not request_id:
    raise Exception(f"ID não encontrado na resposta para {report_type}")
```

## Fluxo Completo

### 1. Criação do Relatório

**SEM:**
```bash
POST /api/orderdraft/export/SEM
Response: {"requestId": "687e51c3614e7a0d5f0bb77e", "status": "CREATED"}
```

**STOCK:**
```bash
POST /api/export/STOCK
Response: {"id": "687e7a190a1e1e49ec4e99a9", "status": "CREATED"}
```

### 2. Verificação de Status

**SEM:**
```bash
GET /api/orderdraft/export/SEM/sidebar?userId=192746&viewed=true
```

**STOCK:**
```bash
GET /api/export/STOCK/sidebar?userId=192746&viewed=true
```

### 3. Download

**SEM:**
```bash
GET /api/orderdraft/export/{requestId}/download?redirect=false
```

**STOCK:**
```bash
GET /api/export/STOCK/{id}/download?redirect=false
```

## Como Usar

### Uso Programático

```python
from extranet.mar_client import MARClient
from pathlib import Path

client = MARClient()
client.authenticate("usuario", "senha")

# SEM - retorna requestId
sem_id = client.create_report_only([23259], report_type="SEM")
print(f"SEM ID: {sem_id}")  # 687e51c3614e7a0d5f0bb77e

# STOCK - retorna id
stock_id = client.create_report_only([5668], report_type="STOCK")
print(f"STOCK ID: {stock_id}")  # 687e7a190a1e1e49ec4e99a9
```

### Uso via Script

```bash
# Relatório SEM
python scripts/download_mar_reports.py \
    --username "lucas.neris" \
    --password "senha" \
    --stores "23259" \
    --type "SEM" \
    --file-type "XLSX"

# Relatório STOCK
python scripts/download_mar_reports.py \
    --username "lucas.neris" \
    --password "senha" \
    --stores "5668" \
    --type "STOCK" \
    --file-type "CSV"
```

## Testes

### Teste de Ambos os Formatos
```bash
python test_both_formats.py
```

### Teste Específico STOCK
```bash
python test_stock_fix.py
```

## Estados dos Relatórios

Ambos os tipos de relatório seguem os mesmos estados:

- `CREATED`: Relatório criado, aguardando processamento
- `PROCESSING`: Relatório em processamento
- `SUCCESS`: Relatório pronto para download
- `ERROR`: Erro no processamento

## Observações Importantes

1. **IDs Diferentes**: SEM usa `requestId`, STOCK usa `id`
2. **Mesmo Fluxo**: Ambos seguem o mesmo processo de criação → verificação → download
3. **Headers Diferentes**: Cada tipo tem seus próprios headers de autenticação
4. **URLs Diferentes**: Endpoints específicos para cada tipo
5. **Tratamento Automático**: O código trata as diferenças automaticamente

## Exemplo de Saída

```
2025-01-21 15:30:15 - INFO - Criando relatório SEM para 1 lojas
2025-01-21 15:30:16 - INFO - Relatório SEM criado com sucesso. ID: 687e51c3614e7a0d5f0bb77e
2025-01-21 15:30:17 - INFO - Criando relatório STOCK para 1 lojas
2025-01-21 15:30:18 - INFO - Relatório STOCK criado com sucesso. ID: 687e7a190a1e1e49ec4e99a9
```

## Conclusão

O sistema foi projetado para ser transparente ao usuário, tratando automaticamente as diferenças entre os formatos de resposta dos relatórios SEM e STOCK, mantendo a simplicidade de uso seguindo os princípios DRY e KISS. 