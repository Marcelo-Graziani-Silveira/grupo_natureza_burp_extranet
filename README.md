# Cliente de Autenticação e extração RPA do Boticário Extranet via API

Sistema RPA baseado na engenharia reversa das APIs do Boticário Extranet.

Internamente, autenticamos por OAuth2 e obtemos o token JWT.
A partir disso, podemos fazer requisições às APIs do Extranet, e baixar as planilhas de relatório.

O padrão de código desse projeto é baseado no princípio KISS (Keep It Simple Stupid) e DRY (Don't Repeat Yourself).
A ideia é deixar o código o mais simples possível, fácil de manter e atualizar conforme o necessário.

## 📁 Estrutura do Projeto

```
.
├── README.md
├── docs
│   └── TODO.md
├── mkdocs.yml
├── pyproject.toml
└── src
    ├── bots
    │   ├── loja_digital
    │   │   ├── __init__.py
    │   │   └── extract.py
    │   └── segmentacao_base
    │       ├── __init__.py
    │       └── extract.py
    ├── extranet
    │   ├── __init__.py
    │   ├── authenticator.py
    │   ├── client.py
    │   ├── config.py
    │   ├── downloader.py
    │   └── endpoints.py
    └── utils
        ├── __init__.py
        ├── args.py
        ├── crypto.py
        ├── logger.py
        └── path.py
```

## 🛠️ Instalação

```bash
# Instalar dependências a partir do pyproject.toml
pip install -e .
```

## 📖 Uso Básico

```bash
python -m bots.loja_digital.extract 01-07-2025 15-07-2025
```

## 🔧 Configuração

Edite o arquivo `src/extranet/config.py` para configurar componentes de autenticação do Extranet.

## 🔌 Adicionando Novos RPAs

Basicamente, temos que definir um novo `endpoint`. Os códigos seguem o seguinte padrão:

```python
def main():
    # Obtém as datas a partir da linha de comando ou usa padrão
    dates = parse_date_args()

    # Configuração do endpoint
    endpoint = Endpoint(
        label="loja_digital",
        route="https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators",
        key="sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7",
        params={
            "aggregation": "pdv",
            "orderBy": "customerReferred",
            "order": "DESC",
            "numPage": "1",
            "numRows": "7",
            "years": dates["years"],
            "pillars": "Todos",
            "startCurrentDate": dates["startCurrentDate"],
            "endCurrentDate": dates["endCurrentDate"],
            "startPreviousDate": dates["startPreviousDate"],
            "endPreviousDate": dates["endPreviousDate"],
            "calendarType": "calendar",
            "previousPeriodCycleType": "retail-year",
            "previousPeriodCalendarType": "retail-year",
            "hour": "00:00+-+23:00",
            "separationType": "businessDays",
            "download": "true"
        }
    )

    # Execução do download
    paths = setup_download_paths(
        subdirname='extranet_loja_digital',
        extradirs=['rawdata_hist', 'tratado_hist']
    )
    download([endpoint], paths['rawdata'])
```

## 📄 Licença

Este projeto é para uso interno da empresa.
