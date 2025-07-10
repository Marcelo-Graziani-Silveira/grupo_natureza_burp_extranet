# Sistema Extranet - Cliente de Autenticação e API

Sistema modular e extensível para autenticação OAuth2 e acesso à API do Extranet, seguindo o princípio KISS (Keep It Simple, Stupid).

## 📁 Estrutura do Projeto

```
src/extranet/
├── __init__.py          # Interface principal
├── config.py            # Configurações centralizadas
├── utils.py             # Utilitários (PKCE, arquivos)
├── authenticator.py     # Sistema de autenticação OAuth2
├── api_client.py        # Cliente API modular
├── client.py            # Cliente principal unificado
└── endpoints.py         # Exemplos de endpoints customizados

examples/
└── usage_example.py     # Exemplos de uso
```

## 🛠️ Instalação

```bash
# Ou usando o pyproject.toml
pip install -e .
```

## 📖 Uso Básico

### Autenticação e Download Simples

```python
from src.extranet import ExtranetClient

# Criar cliente
client = ExtranetClient()

# Autenticar
client.authenticate("seu_usuario", "sua_senha")

# Download dos indicadores de performance
save_path = client.download_performance_indicators(
    save_directory="./downloads",
    filename="indicadores.xlsx",
    years="2025",
    numRows="10"
)

print(f"Arquivo salvo em: {save_path}")
```

### Verificação de Autenticação

```python
client = ExtranetClient()

# Verificar se está autenticado
print(f"Autenticado: {client.is_authenticated}")

# Autenticar
client.authenticate("usuario", "senha")
print(f"Autenticado: {client.is_authenticated}")

# Ver dados do token
print(f"Token data: {client.token_data}")
```

## 🔧 Configuração

Edite o arquivo `src/extranet/config.py` para configurar:

```python
class ExtranetConfig:
    # URLs base
    BASE_URL = "https://login.extranet.grupoboticario.com.br"
    API_BASE_URL = "https://gi-lojadigital.prd.franqueado.grupoboticario.digital"
    
    # Configurações OAuth2
    CLIENT_ID = "seu_client_id_aqui"
    RESOURCE_ID = "seu_resource_id_aqui"
    
    # API Keys
    API_KEY = "sua_api_key_aqui"
```

## 🔌 Adicionando Novos Endpoints

### 1. Criar Novo Endpoint

```python
from src.extranet.api_client import BaseEndpoint
from typing import Dict, Any

class MeuNovoEndpoint(BaseEndpoint):
    """Endpoint para meu novo recurso"""
    
    def __init__(self, session, access_token, **params):
        super().__init__(session, access_token)
        self.params = {
            "meuParametro": "valor",
            "download": "true",
            **params
        }
    
    def get_url(self) -> str:
        return f"{self.config['base_url']}/meu-endpoint"
    
    def get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "X-Api-Key": self.config['api_key'],
        }
    
    def fetch_download_url(self) -> str:
        response = self.make_request(params=self.params)
        return response.json()['data']
```

### 2. Usar o Novo Endpoint

```python
# Usar diretamente
client = ExtranetClient()
client.authenticate("usuario", "senha")

endpoint = client._api_client.get_endpoint(MeuNovoEndpoint, parametro="valor")
download_url = endpoint.fetch_download_url()

# Fazer download
client.download_file(download_url, "./downloads/meu_arquivo.xlsx")
```

### 3. Adicionar ao Cliente Principal (Opcional)

```python
# Em src/extranet/client.py
def download_meu_recurso(self, save_directory: str, filename: str = "meu_recurso.xlsx", **params) -> str:
    """Download do meu novo recurso"""
    if not self._api_client:
        raise Exception("Cliente não autenticado. Chame authenticate() primeiro.")
    
    ensure_directory(save_directory)
    endpoint = self._api_client.get_endpoint(MeuNovoEndpoint, **params)
    download_url = endpoint.fetch_download_url()
    
    save_path = get_save_path(save_directory, filename)
    self._api_client.download_file(download_url, save_path)
    
    return save_path
```

## 🧪 Exemplos

Execute os exemplos incluídos:

```bash
python examples/usage_example.py
```

## 🤝 Contribuindo

Para adicionar novos endpoints:

1. Crie uma nova classe herdando de `BaseEndpoint`
2. Implemente os métodos obrigatórios (`get_url`, `get_headers`)
3. Adicione métodos específicos conforme necessário
4. Documente o novo endpoint
5. Adicione exemplos de uso

## 📄 Licença

Este projeto é para uso interno da empresa.
