
import pandas as pd


def validar_obrigatoriedade(df, coluna):
    return df[df[coluna].isna()].copy()


def validar_unicidade(df, coluna):
    mascara = (
        df[coluna].notna()
        & df[coluna].duplicated(keep=False)
    )

    return df[mascara].copy()


def validar_intervalo(df, coluna, minimo, maximo):
    if minimo > maximo:
        raise ValueError(
            "O mínimo não pode ser maior que o máximo."
        )

    valores = pd.to_numeric(
        df[coluna],
        errors="coerce"
    )

    mascara = df[coluna].notna() & (
        valores.isna()
        | (valores < minimo)
        | (valores > maximo)
    )

    return df[mascara].copy()


def validar_valores_permitidos(df, coluna, permitidos):
    mascara = (
        df[coluna].notna()
        & ~df[coluna].isin(permitidos)
    )

    return df[mascara].copy()


def gerar_resultado_validacao(df, invalidos):
    total = len(df)
    falhas = len(invalidos)
    aprovados = total - falhas

    return {
        "total": total,
        "aprovados": aprovados,
        "reprovados": falhas,
        "taxa_aprovacao": (
            aprovados / total * 100
            if total > 0 else None
        ),
        "registros_invalidos": invalidos
    }

