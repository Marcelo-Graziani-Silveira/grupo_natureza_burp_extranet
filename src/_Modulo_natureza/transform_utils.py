import pandas as pd
from unidecode import unidecode

# Trata itens unicode
def normalize_dataframe(df):
    # Itera por cada coluna e aplica as transformações em colunas do tipo string
    for column in df.columns:
        if df[column].dtype == 'object':  # Somente colunas de strings
            df[column] = df[column].apply(lambda x: unidecode(str(x).strip()).lower() if pd.notnull(x) else x)
    return df

# Converte os tipo de das colunas com base em um dicionario
def convert_dataframe_types(df, column_types):
    for column, dtype in column_types.items():
        if column in df.columns:
            try:
                if 'int' in dtype:
                    df[column] = df[column].apply(lambda x: pd.NA if pd.isna(x) or x == '' else int(x))
                elif 'str' in dtype:
                    df[column] = df[column].replace("nan", "").fillna('').astype(str)
                elif 'timestamp' in dtype or 'datetime' in dtype:
                    df[column] = df[column].replace(['', 'NaN'], None).apply(lambda x: pd.to_datetime(x) if pd.notnull(x) else None)
                else:
                    df[column] = df[column].astype(dtype)
            except Exception as e:
                print(f"Erro ao converter coluna {column}: {e}")
    return df