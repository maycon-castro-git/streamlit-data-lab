
import pandas as pd


def identificar_colunas(df):

    return {
        "numericas": df.select_dtypes(
            include="number"
        ).columns.tolist(),

        "categoricas": df.select_dtypes(
            include=["object", "category", "string", "bool"]
        ).columns.tolist(),

        "temporais": df.select_dtypes(
            include=["datetime", "datetimetz"]
        ).columns.tolist()
    }


def estatisticas_descritivas(df):

    numericas = df.select_dtypes(include="number")

    if numericas.empty:
        return pd.DataFrame()

    return numericas.describe().T


def calcular_correlacao(df):

    numericas = df.select_dtypes(include="number")

    return numericas.corr(method="pearson")


def calcular_frequencias(df, coluna):

    return (
        df[coluna]
        .value_counts(dropna=False)
        .rename_axis("Categoria")
        .reset_index(name="Frequência")
    )


def detectar_outliers(df, coluna):

    q1 = df[coluna].quantile(0.25)
    q3 = df[coluna].quantile(0.75)

    iqr = q3 - q1

    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr

    outliers = df[
        (df[coluna] < limite_inferior) |
        (df[coluna] > limite_superior)
    ]

    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "limite_inferior": limite_inferior,
        "limite_superior": limite_superior,
        "quantidade": len(outliers),
        "registros": outliers
    }

