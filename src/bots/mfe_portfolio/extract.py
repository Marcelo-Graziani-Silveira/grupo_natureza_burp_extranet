import argparse

from extranet.mfe_client import MFEClient
from utils.path import get_creds_from_json, setup_download_paths


def extract(cycle: str = ""):
    """
    Extracao MFE Portfolio.

    cycle: codigo do ciclo na API (ex. 202606). String vazia = sem filtro (extracao diaria padrao).
    """
    user_creds = get_creds_from_json(credfile="login_extranet.json")
    username = user_creds["user"]
    password = user_creds["password"]

    cycle_val = (cycle or "").strip()

    client = MFEClient()

    try:
        print("Autenticando...")
        client.authenticate(username, password)
        print("Autenticacao bem-sucedida!")

        print("\n=== Gerar relatorios de portfolio completo ===")
        if cycle_val:
            print(f"Ciclo informado: {cycle_val}")
        else:
            print("Ciclo vazio (comportamento padrao / diario).")

        save_path = setup_download_paths(subdirname="mfe_portfolio")["rawdata"]
        business_units = ["BOT", "QDB", "GKD", "OUI"]

        for business_unit in business_units:
            file_path = client.generate_portfolio_report(
                business_unit=business_unit,
                save_path=save_path / f"{business_unit}.csv",
                file_type="csv",
                channel="",
                cycle=cycle_val,
                page=1,
                limit=30,
                order="cycleCode",
                sort="ASC",
            )
            print(f"Relatorio baixado: {file_path}")

    except Exception as e:
        print(f"Erro: {e}")


def _parse_args():
    p = argparse.ArgumentParser(description="Extracao MFE Portfolio.")
    p.add_argument(
        "--cycle",
        default="",
        metavar="CODIGO",
        help="Codigo do ciclo (ex.: 202606). Omitir ou vazio = igual extracao diaria (cycle vazio na API).",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    extract(cycle=args.cycle)
