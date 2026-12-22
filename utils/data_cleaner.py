
import pandas as pd


def remover_duplicados(df):
    return df.drop_duplicates().reset_index(drop=True)


def remover_nulos(df, coluna):
    return df.dropna(
        subset=[coluna]
    ).reset_index(drop=True)


def preencher_nulos(df, coluna, valor):
    df = df.copy()

    df[coluna] = df[coluna].fillna(valor)

    return df


def converter_tipo(df, coluna, tipo):
    df = df.copy()

    if tipo == "Texto":
        df[coluna] = df[coluna].astype("string")

    elif tipo == "Inteiro":
        df[coluna] = pd.to_numeric(
            df[coluna], errors="raise"
        ).astype("Int64")

    elif tipo == "Decimal":
        df[coluna] = pd.to_numeric(
            df[coluna], errors="raise"
        ).astype("Float64")

    elif tipo == "Data":
        df[coluna] = pd.to_datetime(
            df[coluna],
            errors="raise",
            dayfirst=True
        )

    return df


def exportar_csv(df):
    return df.to_csv(
        index=False,
        sep=";"
    ).encode("utf-8-sig")
