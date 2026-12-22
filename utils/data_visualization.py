import plotly.express as px


def criar_histograma(df, coluna, bins=30):

    return px.histogram(
        df,
        x=coluna,
        nbins=bins,
        marginal="rug",
        title=f"Distribuição de {coluna}",
        template="plotly_white"
    )


def criar_barras(df, coluna, limite=20):

    frequencias = (
        df[coluna]
        .value_counts()
        .head(limite)
        .rename_axis("Categoria")
        .reset_index(name="Frequencia")
    )

    return px.bar(
        frequencias,
        x="Categoria",
        y="Frequencia",
        title=f"Frequência de {coluna}",
        template="plotly_white"
    )


def criar_dispersao(df, eixo_x, eixo_y, cor=None):

    return px.scatter(
        df,
        x=eixo_x,
        y=eixo_y,
        color=cor,
        title=f"{eixo_y} versus {eixo_x}",
        template="plotly_white"
    )


def criar_boxplot(df, coluna, categoria=None):

    return px.box(
        df,
        x=categoria,
        y=coluna,
        points="outliers",
        title=f"Boxplot de {coluna}",
        template="plotly_white"
    )


def criar_serie_temporal(
    df, data, valor, frequencia, agregacao
):

    dados = (
        df.dropna(subset=[data])
        .set_index(data)[valor]
        .resample(frequencia)
        .agg(agregacao)
        .reset_index()
    )

    return px.line(
        dados,
        x=data,
        y=valor,
        markers=True,
        title=f"Evolução temporal de {valor}",
        template="plotly_white"
    )


def criar_heatmap(df):

    correlacao = (
        df.select_dtypes(include="number")
        .corr(method="pearson")
    )

    return px.imshow(
        correlacao,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Matriz de correlação",
        aspect="auto"
    )



