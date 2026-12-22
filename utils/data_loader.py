
import pandas as pd


def carregar_dados(arquivo):

    if arquivo.name.lower().endswith(".csv"):
        return pd.read_csv(arquivo)

    elif arquivo.name.lower().endswith(".xlsx"):
        return pd.read_excel(arquivo)

    else:
        raise ValueError("Formato de arquivo não suportado.")


def analisar_qualidade(df):

    return {
        "registros": len(df),
        "colunas": len(df.columns),
        "valores_nulos": int(df.isna().sum().sum()),
        "duplicados": int(df.duplicated().sum())
    }

