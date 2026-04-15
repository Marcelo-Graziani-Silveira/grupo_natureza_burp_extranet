"""
Módulo reutilizável para consulta de ciclos na tabela rawdata.ciclos.
Fonte única de verdade para ciclos (banco de dados).
"""
from datetime import datetime, date

import psycopg2

from . import config as c


TABELA_CICLOS = "rawdata.ciclos"


def _parse_data(val):
    """Converte valor do banco (date ou str YYYY-MM-DD) para date."""
    if val is None:
        return None
    if isinstance(val, date) and not isinstance(val, datetime):
        return val
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, str):
        return datetime.strptime(val.strip()[:10], "%Y-%m-%d").date()
    return None


def _data_para_ddmmyyyy(d):
    """Converte date para string dd/mm/yyyy."""
    if d is None:
        return None
    if isinstance(d, str):
        return d
    return d.strftime("%d/%m/%Y")


def get_ciclos_todos():
    """
    Retorna todos os ciclos da tabela rawdata.ciclos.

    Returns:
        list: Lista de dicts com 'ciclo', 'data_inicio', 'data_fim'.
              data_inicio e data_fim como strings YYYY-MM-DD.
    Raises:
        Exception: Em falha de conexão ou query.
    """
    params = c.get_connection_params()
    conn = psycopg2.connect(**params)
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT ciclo, data_inicio, data_fim FROM {TABELA_CICLOS} ORDER BY data_inicio"
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    out = []
    for ciclo, di, df in rows:
        d_inicio = _parse_data(di)
        d_fim = _parse_data(df)
        out.append({
            "ciclo": ciclo,
            "data_inicio": d_inicio.strftime("%Y-%m-%d") if d_inicio else None,
            "data_fim": d_fim.strftime("%Y-%m-%d") if d_fim else None,
        })
    return out


def get_ciclo_por_data(data, formato_saida="yyyy-mm-dd"):
    """
    Retorna o ciclo cujo intervalo contém a data informada.

    Args:
        data: datetime ou date.
        formato_saida: 'yyyy-mm-dd' (default) ou 'ddmmyyyy' para data_inicio/data_fim no retorno.

    Returns:
        dict com 'ciclo', 'data_inicio', 'data_fim' (strings), ou None se não houver ciclo.
    """
    if hasattr(data, "date"):
        d = data.date()
    else:
        d = data if isinstance(data, date) else _parse_data(data)
    if d is None:
        return None
    ciclos = get_ciclos_todos()
    for row in ciclos:
        di = datetime.strptime(row["data_inicio"], "%Y-%m-%d").date()
        df = datetime.strptime(row["data_fim"], "%Y-%m-%d").date()
        if di <= d <= df:
            if formato_saida == "ddmmyyyy":
                return {
                    "ciclo": row["ciclo"],
                    "data_inicio": _data_para_ddmmyyyy(di),
                    "data_fim": _data_para_ddmmyyyy(df),
                }
            return row
    return None


def get_ciclos_entre_datas(data_inicio, data_fim, formato_saida="yyyy-mm-dd"):
    """
    Retorna os ciclos cujo intervalo intercepta [data_inicio, data_fim].

    Args:
        data_inicio: str YYYY-MM-DD ou date/datetime.
        data_fim: str YYYY-MM-DD ou date/datetime.
        formato_saida: 'yyyy-mm-dd' (default) ou 'ddmmyyyy'.

    Returns:
        list: Lista de dicts com 'ciclo', 'data_inicio', 'data_fim', ordenada por data_inicio.
    """
    di_param = _parse_data(data_inicio)
    df_param = _parse_data(data_fim)
    if di_param is None or df_param is None:
        return []
    if di_param > df_param:
        di_param, df_param = df_param, di_param
    ciclos = get_ciclos_todos()
    result = []
    for row in ciclos:
        di = datetime.strptime(row["data_inicio"], "%Y-%m-%d").date()
        df = datetime.strptime(row["data_fim"], "%Y-%m-%d").date()
        if di <= df_param and df >= di_param:
            if formato_saida == "ddmmyyyy":
                result.append({
                    "ciclo": row["ciclo"],
                    "data_inicio": _data_para_ddmmyyyy(di),
                    "data_fim": _data_para_ddmmyyyy(df),
                })
            else:
                result.append(row)
    return result


def ciclo_para_formato_super_plano(ciclo_val):
    """
    Converte o valor 'ciclo' da tabela para formato do dropdown (YYYYCC) e nome do arquivo (NN-YYYY.csv).
    Aceita ciclo como 'MM/YYYY' (ex.: '02/2026') ou já 'YYYYMM' (ex.: '202602').
    Returns:
        tuple: (ciclo_fmt, nome_arquivo) ex.: ('202602', '02-2026.csv')
    """
    if ciclo_val is None:
        return None, None
    s = str(ciclo_val).strip()
    if "/" in s:
        # MM/YYYY
        parts = s.split("/")
        if len(parts) == 2:
            mes = parts[0].zfill(2)
            ano = parts[1]
            ciclo_fmt = f"{ano}{mes}"
            nome_arquivo = f"{mes}-{ano}.csv"
            return ciclo_fmt, nome_arquivo
    if len(s) >= 6 and s.isdigit():
        # YYYYMM
        ano = s[:4]
        mes = s[4:6]
        ciclo_fmt = f"{ano}{mes}"
        nome_arquivo = f"{mes}-{ano}.csv"
        return ciclo_fmt, nome_arquivo
    return None, None


def get_ciclos_entre_datas_super_plano(data_inicio, data_fim, formato_saida="yyyy-mm-dd"):
    """
    Retorna os ciclos no intervalo com campos adicionais para o bot_super_plano_2:
    ciclo_fmt (formato dropdown do site, ex.: '202602') e nome_arquivo (ex.: '02-2026.csv').
    Não altera o comportamento de get_ciclos_entre_datas.
    """
    lista = get_ciclos_entre_datas(data_inicio, data_fim, formato_saida=formato_saida)
    out = []
    for row in lista:
        ciclo_fmt, nome_arquivo = ciclo_para_formato_super_plano(row.get("ciclo"))
        out.append({
            **row,
            "ciclo_fmt": ciclo_fmt,
            "nome_arquivo": nome_arquivo,
        })
    return out


def normalize_ciclo_para_api(ciclo_val):
    """
    Converte o valor de ciclo vindo do banco (MM/YYYY, YYYYMM, etc.) para YYYYMM (API / extranet).
    """
    if ciclo_val is None:
        return None
    fmt, _ = ciclo_para_formato_super_plano(ciclo_val)
    return fmt


def get_datas_intervalo_ciclo(ciclo_api: str):
    """
    Retorna (data_inicio, data_fim) em YYYY-MM-DD para o ciclo no formato API (YYYYMM),
    consultando rawdata.ciclos. Retorna None se não encontrar no banco.
    """
    ciclos = get_ciclos_todos()
    for row in ciclos:
        if normalize_ciclo_para_api(row.get("ciclo")) == ciclo_api:
            return row["data_inicio"], row["data_fim"]
    return None


def ciclos_para_extracao_por_referencia(ref_date):
    """
    Mesma regra de captacao_extendida (data-12 e data), porém resolvendo ciclos via rawdata.ciclos.
    Se o banco não retornar ciclo para alguma data, faz fallback para utils.ciclos.captacao_extendida.

    Args:
        ref_date: datetime.date ou datetime

    Returns:
        list[str]: ciclos em formato YYYYMM (sem duplicatas, ordem preservada)
    """
    from datetime import datetime, timedelta

    if hasattr(ref_date, "date"):
        d_only = ref_date.date()
    else:
        d_only = ref_date

    d1 = d_only - timedelta(days=12)
    d2 = d_only
    out = []
    for d in (d1, d2):
        r = get_ciclo_por_data(d)
        if r:
            api = normalize_ciclo_para_api(r.get("ciclo"))
            if api:
                out.append(api)
    seen = set()
    uniq = []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    if uniq:
        return uniq

    from utils.ciclos import captacao_extendida

    dt = d_only if isinstance(d_only, datetime) else datetime.combine(d_only, datetime.min.time())
    return captacao_extendida(dt)


def ciclos_union_no_intervalo_datas(data_inicio, data_fim):
    """
    União dos ciclos que a extração usaria para cada dia em [data_inicio, data_fim] (inclusivo),
    alinhado à regra data-12 / data (ciclos_para_extracao_por_referencia).

    Args:
        data_inicio: str YYYY-MM-DD ou date/datetime
        data_fim: str YYYY-MM-DD ou date/datetime

    Returns:
        list[str]: ciclos YYYYMM únicos (ordem: primeiro aparecimento)
    """
    from datetime import datetime, timedelta

    di = _parse_data(data_inicio)
    df = _parse_data(data_fim)
    if di is None or df is None:
        return []
    if di > df:
        di, df = df, di
    seen = set()
    union = []
    d = di
    while d <= df:
        for c in ciclos_para_extracao_por_referencia(d):
            if c not in seen:
                seen.add(c)
                union.append(c)
        d += timedelta(days=1)
    return union
