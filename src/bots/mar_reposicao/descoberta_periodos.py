r"""
DESCOBERTA dos valores válidos de filterHistoricPeriod (bot mar_reposicao).

Contexto: o reprocessamento (DAG reprocessar_extranet_mar_reposicao) falhou porque
a API MAR rejeitou "2 Meses" -> "Invalid value: 2 Meses". O diário usa "12 Meses"
e funciona. O enum 1..12 Meses da DAG nunca foi validado contra a API. Este script
descobre, AO VIVO, quais grafias a API aceita — para depois corrigir o _FILTER_ENUM
da DAG só com os valores aceitos.

O que faz: autentica (igual ao extract) e, para cada candidato, CRIA um relatório
REPOSICAO (sem baixar) e lê o status:
  - status vira ERROR com "Invalid value..."   -> INVALIDO
  - status CREATED/PROCESSING/SUCCESS           -> VALIDO (aceito)
NÃO espera concluir nem baixa nada. Usa 1 loja só (a validação do período independe
das lojas); cada candidato ACEITO gera um job de export leve no portal (descartável).

Uso (no servidor 172.20.25.17, em D:\GrupoNatureza\Automação\burp_extranet):
    set PYTHONPATH=src && .venv\\Scripts\\python.exe -m bots.mar_reposicao.descoberta_periodos
    # opcional: testar grafias específicas
    set PYTHONPATH=src && .venv\\Scripts\\python.exe -m bots.mar_reposicao.descoberta_periodos "3 Meses" "3 meses" "Ultimos 3 meses"
"""
from __future__ import annotations

import sys
import time

from extranet.mar_client import MARClient
from extranet.mar_user import MARUser
from utils.logger import setup_logger
from utils.path import get_creds_from_json

logger = setup_logger(__name__)

# 1 loja basta — a validação do período não depende das lojas.
STORE_CODES = [24055]
CP_ID = "10145"
REPORT_TYPE = "REPOSICAO"

DEFAULT_CANDIDATOS = [
    "12 Meses",   # controle: deve ACEITAR (é o que o diário usa)
    "1 Mes", "2 Meses", "3 Meses", "4 Meses", "5 Meses", "6 Meses",
    "7 Meses", "8 Meses", "9 Meses", "10 Meses", "11 Meses",
    # variações de grafia, caso a API use outra escrita p/ janelas curtas:
    "1 mes", "2 meses", "6 meses",
]

TIMEOUT_POR_CANDIDATO = 25   # segundos sem ERROR => considera aceito
INTERVALO = 3                # segundos entre checagens de status


def _classificar(mgr, request_id: str):
    """Poll curto do status. Retorna (verdict, status, message)."""
    fim = time.time() + TIMEOUT_POR_CANDIDATO
    ultimo = None
    while time.time() < fim:
        item = mgr.check_report_status(request_id, REPORT_TYPE)
        status = (item or {}).get("status")
        ultimo = status or ultimo
        if status == "ERROR":
            msg = (item or {}).get("message", "")
            verdict = "INVALIDO" if "invalid value" in str(msg).lower() else "ERRO"
            return verdict, status, msg
        if status in ("PROCESSING", "SUCCESS"):
            return "VALIDO", status, ""
        # CREATED (ou ainda não listado): aguarda — inválidos erram em ~2s.
        time.sleep(INTERVALO)
    return "VALIDO?", ultimo, "(sem erro no timeout; ficou em CREATED)"


def main() -> int:
    candidatos = sys.argv[1:] or DEFAULT_CANDIDATOS

    user = MARUser(**get_creds_from_json(credfile="mar_user_extranet.json"))
    client = MARClient(user=user)
    logger.info("Autenticando na Extranet MAR...")
    client.authenticate()
    mgr = client._mar_manager
    logger.info("OK. Testando %d candidato(s) de filterHistoricPeriod.", len(candidatos))
    print()

    resultados = []
    for periodo in candidatos:
        try:
            rid = client.create_report_only(
                store_codes=STORE_CODES,
                report_type=REPORT_TYPE,
                cp_id=CP_ID,
                file_type="XLSX",
                filter_historic_period=periodo,
            )
            verdict, status, msg = _classificar(mgr, rid)
        except Exception as e:  # noqa: BLE001 — sonda: queremos seguir testando
            verdict, status, msg = "EXCECAO", None, str(e)[:160]
        resultados.append((periodo, verdict, status, msg))
        print(f"  {periodo!r:<22} -> {verdict:<9} (status={status}) {msg}")

    print("\n===== RESUMO =====")
    validos = [p for p, v, *_ in resultados if v.startswith("VALIDO")]
    invalidos = [p for p, v, *_ in resultados if v == "INVALIDO"]
    outros = [(p, v) for p, v, *_ in resultados if v in ("ERRO", "EXCECAO")]
    print("ACEITOS pela API :", validos or "(nenhum)")
    print("INVALIDOS        :", invalidos or "(nenhum)")
    if outros:
        print("OUTROS erros     :", outros)
    print("\n-> Ajustar o _FILTER_ENUM da DAG reprocessar_extranet_mar_reposicao para os ACEITOS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
