import streamlit as st
import hashlib
import plotly.express as px
from utils.data_visualization import criar_histograma
from datetime import datetime

from utils.data_loader import (
    carregar_dados,
    analisar_qualidade
)

from utils.data_quality import (
    validar_obrigatoriedade,
    validar_unicidade,
    validar_intervalo,
    validar_valores_permitidos,
    gerar_resultado_validacao
)

from utils.data_cleaner import (
    remover_duplicados,
    remover_nulos,
    preencher_nulos,
    converter_tipo,
    exportar_csv
)

from utils.data_analysis import (
    identificar_colunas,
    estatisticas_descritivas,
    calcular_correlacao,
    calcular_frequencias,
    detectar_outliers
)


def calculate_quality_metrics(df):
    total_cells = df.size
    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    completeness = (
        (total_cells - missing_cells) / total_cells * 100
        if total_cells > 0 else 0
    )

    duplicate_rate = (
        duplicate_rows / len(df) * 100
        if len(df) > 0 else 0
    )

    return {
        "completeness": completeness,
        "missing_rate": 100 - completeness if total_cells > 0 else 0,
        "duplicate_rate": duplicate_rate,
        "empty_columns": int(df.isna().all().sum()),
        "constant_columns": int(
            (df.nunique(dropna=True) == 1).sum()
        ),
    }


st.set_page_config(
    page_title="Data Analytics Platform",
    page_icon="📊",
    layout="wide"
)

st.title("Data Analytics & Quality Platform")

st.caption(
    "Importação, exploração, qualidade e tratamento de dados"
)

# Upload
arquivo = st.sidebar.file_uploader(
    "Selecione uma base de dados",
    type=["csv", "xlsx"]
)

if arquivo is None:
    st.info("Importe um arquivo para iniciar.")
    st.stop()

# Identificação do arquivo
arquivo_id = (
    arquivo.name,
    hashlib.sha256(arquivo.getvalue()).hexdigest()
)

# Inicialização do estado
if st.session_state.get("arquivo_id") != arquivo_id or "df_tratado" not in st.session_state:
    try:
        df = carregar_dados(arquivo)
        st.session_state.df_original = df.copy()
        st.session_state.df_tratado = df.copy()
        st.session_state.arquivo_id = arquivo_id
        st.session_state.historico = []
        st.session_state.historico_validacoes = []
    except Exception as erro:
        st.error(f"Erro ao carregar: {erro}")
        st.stop()

for chave in ("historico", "historico_validacoes"):
    if chave not in st.session_state:
        st.session_state[chave] = []

# Função para atualizar os dados
def atualizar_dados(df, descricao):
    st.session_state.df_tratado = df
    st.session_state.historico.append(descricao)
    st.rerun()


df = st.session_state.df_tratado

# Indicadores
qualidade = analisar_qualidade(df)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Registros", qualidade["registros"])
col2.metric("Colunas", qualidade["colunas"])
col3.metric("Valores nulos", qualidade["valores_nulos"])
col4.metric("Duplicados", qualidade["duplicados"])

# Abas
aba1, aba2, aba3, aba4, aba5, aba6, aba7, aba8 = st.tabs([
    "Visualização",
    "Estrutura",
    "Qualidade",
    "Tratamento",
    "Histórico",
    "Análise Exploratória",
    "Gráficos Interativos",
    "Validação de Dados"
])

with aba1:

    st.subheader("Exploração dos dados")

    st.dataframe(df, hide_index=True)


with aba2:

    st.subheader("Tipos de dados")

    st.dataframe(
        df.dtypes.astype(str).rename("Tipo")
    )


with aba3:

    st.header("Qualidade dos dados")

    quality = calculate_quality_metrics(df)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Completude",
        f"{quality['completeness']:.2f}%"
    )

    col2.metric(
        "Valores ausentes",
        f"{quality['missing_rate']:.2f}%"
    )

    col3.metric(
        "Taxa de duplicidade",
        f"{quality['duplicate_rate']:.2f}%"
    )

    col4, col5 = st.columns(2)

    col4.metric(
        "Colunas vazias",
        quality["empty_columns"]
    )

    col5.metric(
        "Colunas constantes",
        quality["constant_columns"]
    )

    st.divider()

    st.subheader("Valores ausentes por coluna")

    st.dataframe(
        df.isna().sum().rename("Valores nulos")
    )

    st.subheader("Registros duplicados")

    st.dataframe(
        df[df.duplicated(keep=False)],
        hide_index=True
    )


    # Comparação da qualidade dos dados
    st.divider()

    st.subheader("Impacto do tratamento de dados")

    original = st.session_state.df_original

    qualidade_original = calculate_quality_metrics(original)
    qualidade_atual = calculate_quality_metrics(df)

    nulos_original = int(original.isna().sum().sum())
    nulos_atual = int(df.isna().sum().sum())

    duplicados_original = int(original.duplicated().sum())
    duplicados_atual = int(df.duplicated().sum())

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Completude atual",
        f"{qualidade_atual['completeness']:.2f}%",
        delta=(
            f"{qualidade_atual['completeness'] - qualidade_original['completeness']:.2f} p.p."
        )
    )

    col2.metric(
        "Valores ausentes",
        nulos_atual,
        delta=nulos_atual - nulos_original,
        delta_color="inverse"
    )

    col3.metric(
        "Registros duplicados",
        duplicados_atual,
        delta=duplicados_atual - duplicados_original,
        delta_color="inverse"
    )

    comparacao = {
        "Indicador": [
            "Registros",
            "Colunas",
            "Valores ausentes",
            "Registros duplicados",
            "Completude (%)",
            "Colunas vazias",
            "Colunas constantes"
        ],
        "Original": [
            len(original),
            len(original.columns),
            nulos_original,
            duplicados_original,
            round(qualidade_original["completeness"], 2),
            qualidade_original["empty_columns"],
            qualidade_original["constant_columns"]
        ],
        "Tratado": [
            len(df),
            len(df.columns),
            nulos_atual,
            duplicados_atual,
            round(qualidade_atual["completeness"], 2),
            qualidade_atual["empty_columns"],
            qualidade_atual["constant_columns"]
        ]
    }

    st.dataframe(
        comparacao,
        hide_index=True,
        width="stretch"
    )



with aba4:

    st.subheader("Tratamento de dados")

    operacao = st.selectbox(
        "Selecione uma operação",
        [
            "Remover duplicados",
            "Remover valores nulos",
            "Preencher valores nulos",
            "Converter tipo de dados"
        ]
    )

    if operacao == "Remover duplicados":

        if st.button("Remover duplicados"):

            atualizar_dados(
                remover_duplicados(df),
                "Remoção de registros duplicados"
            )

    else:

        coluna = st.selectbox(
            "Selecione a coluna",
            df.columns
        )

        if operacao == "Remover valores nulos":

            if st.button("Remover nulos"):

                atualizar_dados(
                    remover_nulos(df, coluna),
                    f"Remoção de nulos: {coluna}"
                )

        elif operacao == "Preencher valores nulos":

            valor = st.text_input(
                "Informe o valor de preenchimento"
            )

            if st.button("Preencher nulos"):

                try:
                    if df[coluna].dtype.kind in "iuf":
                        valor = float(valor)

                    atualizar_dados(
                        preencher_nulos(df, coluna, valor),
                        f"Preenchimento de nulos: {coluna}"
                    )

                except (ValueError, TypeError) as erro:
                    st.error(f"Erro: {erro}")

        elif operacao == "Converter tipo de dados":

            tipo = st.selectbox(
                "Novo tipo",
                ["Texto", "Inteiro", "Decimal", "Data"]
            )

            if st.button("Converter"):

                try:
                    atualizar_dados(
                        converter_tipo(df, coluna, tipo),
                        f"Conversão: {coluna} para {tipo}"
                    )

                except (ValueError, TypeError) as erro:
                    st.error(f"Erro na conversão: {erro}")


with aba5:

    st.subheader("Histórico de transformações")

    if st.session_state.historico:

        for indice, acao in enumerate(
            st.session_state.historico, start=1
        ):
            st.write(f"{indice}. {acao}")

    else:
        st.info("Nenhuma transformação realizada.")


with aba6:

    st.header("Análise Exploratória de Dados")

    tipos = identificar_colunas(df)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Colunas numéricas",
        len(tipos["numericas"])
    )

    col2.metric(
        "Colunas categóricas",
        len(tipos["categoricas"])
    )

    col3.metric(
        "Colunas temporais",
        len(tipos["temporais"])
    )

    st.divider()

    # Estatísticas descritivas
    st.subheader("Estatísticas descritivas")

    if tipos["numericas"]:

        st.dataframe(
            estatisticas_descritivas(df)
        )

    else:

        st.info("Nenhuma coluna numérica encontrada.")

    # Distribuição de frequências
    st.divider()

    st.subheader("Distribuição de frequências")

    if tipos["categoricas"]:

        coluna_categoria = st.selectbox(
            "Selecione uma coluna categórica",
            tipos["categoricas"],
            key="eda_categoria"
        )

        frequencias = calcular_frequencias(
            df, coluna_categoria
        )

        st.dataframe(
            frequencias,
            hide_index=True
        )

    else:

        st.info("Nenhuma coluna categórica encontrada.")

    # Correlação
    st.divider()

    st.subheader("Matriz de correlação")

    if len(tipos["numericas"]) >= 2:

        correlacao = calcular_correlacao(df)

        st.dataframe(correlacao)

    else:

        st.info(
            "São necessárias pelo menos duas "
            "colunas numéricas."
        )

        
    # Outliers
    st.divider()

    st.subheader("Detecção de outliers")

    if tipos["numericas"] and not df.empty:

        coluna_outlier = st.selectbox(
            "Selecione uma coluna numérica",
            tipos["numericas"],
            key="eda_outlier"
        )

        resultado = detectar_outliers(
            df, coluna_outlier
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Limite inferior",
            f"{resultado['limite_inferior']:.2f}"
        )

        col2.metric(
            "Limite superior",
            f"{resultado['limite_superior']:.2f}"
        )

        col3.metric(
            "Possíveis outliers",
            resultado["quantidade"]
        )

        if resultado["quantidade"] > 0:

            st.warning(
                "Foram identificados possíveis outliers."
            )

            st.dataframe(
                resultado["registros"],
                hide_index=True
            )

        else:

            st.success(
                "Nenhum outlier identificado pelo IQR."
            )


with aba7:

    st.header("Visualização Interativa de Dados")
    tipos = identificar_colunas(df)
    numericas = list(tipos["numericas"])
    categoricas = list(tipos["categoricas"])
    temporais = list(tipos["temporais"])

    tipo_grafico = st.selectbox(
        "Selecione o tipo de gráfico",
        ["Histograma", "Gráfico de barras", "Dispersão", "Boxplot",
         "Matriz de correlação", "Série temporal"],
        key="tipo_grafico"
    )

    if df.empty:
        st.info("Não há registros para visualizar.")

    elif tipo_grafico == "Histograma":
        if numericas:
            coluna = st.selectbox("Coluna numérica", numericas, key="histograma_coluna")
            bins = st.slider("Número de intervalos", 5, 100, 30)
            fig = criar_histograma(df, coluna, bins)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("Nenhuma coluna numérica disponível.")

    elif tipo_grafico == "Gráfico de barras":
        if categoricas:
            coluna = st.selectbox("Coluna categórica", categoricas, key="barras_coluna")
            frequencias = df[coluna].dropna().astype(str).value_counts().head(20)
            fig = px.bar(x=frequencias.index, y=frequencias.values,
                         labels={"x": str(coluna), "y": "Frequência"},
                         title="Até 20 categorias mais frequentes")
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("Nenhuma coluna categórica disponível.")

    elif tipo_grafico == "Dispersão":
        if len(numericas) >= 2:
            col1, col2 = st.columns(2)
            eixo_x = col1.selectbox("Eixo X", numericas, key="dispersao_x")
            eixo_y = col2.selectbox("Eixo Y", [c for c in numericas if c != eixo_x], key="dispersao_y")
            fig = px.scatter(df, x=eixo_x, y=eixo_y)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("São necessárias pelo menos duas colunas numéricas.")

    elif tipo_grafico == "Boxplot":
        if numericas:
            coluna = st.selectbox("Coluna numérica", numericas, key="boxplot_coluna")
            fig = px.box(df, y=coluna, points="outliers")
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("Nenhuma coluna numérica disponível.")

    elif tipo_grafico == "Matriz de correlação":
        if len(numericas) >= 2:
            correlacao = df[numericas].corr()
            fig = px.imshow(correlacao, zmin=-1, zmax=1,
                            color_continuous_scale="RdBu_r", text_auto=".2f")
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("São necessárias pelo menos duas colunas numéricas.")

    elif tipo_grafico == "Série temporal":
        if temporais and numericas:
            data = st.selectbox("Coluna temporal", temporais, key="serie_data")
            valor = st.selectbox("Coluna numérica", numericas, key="serie_valor")
            serie = df[[data, valor]].dropna().sort_values(data)
            fig = px.line(serie, x=data, y=valor, markers=True)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("São necessárias uma coluna temporal e uma numérica. "
                    "Use a aba Tratamento para converter datas, se necessário.")


with aba8:

    st.header("Validação de Dados")

    st.caption(
        "Defina regras de qualidade e identifique "
        "registros que não atendem aos critérios."
    )

    if len(df.columns) == 0:

        st.info("Nenhuma coluna disponível.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            coluna_validacao = st.selectbox(
                "Selecione a coluna",
                df.columns,
                key="validacao_coluna"
            )

        with col2:

            regra = st.selectbox(
                "Selecione a regra",
                [
                    "Obrigatoriedade",
                    "Unicidade",
                    "Intervalo numérico",
                    "Valores permitidos"
                ],
                key="validacao_regra"
            )

        st.divider()

        if regra == "Obrigatoriedade":

            st.info(
                "Identifica registros com valores ausentes."
            )

        elif regra == "Unicidade":

            st.info(
                "Identifica registros com valores repetidos."
            )

        elif regra == "Intervalo numérico":

            col1, col2 = st.columns(2)

            with col1:

                minimo = st.number_input(
                    "Valor mínimo",
                    value=0.0
                )

            with col2:

                maximo = st.number_input(
                    "Valor máximo",
                    value=100.0
                )

        elif regra == "Valores permitidos":

            opcoes = (
                df[coluna_validacao]
                .dropna()
                .unique()
                .tolist()
            )

            permitidos = st.multiselect(
                "Selecione os valores permitidos",
                opcoes,
                key="validacao_permitidos"
            )

        if st.button(
            "Executar validação",
            key="executar_validacao",
            type="primary"
        ):

            try:

                if regra == "Obrigatoriedade":

                    invalidos = validar_obrigatoriedade(
                        df, coluna_validacao
                    )

                elif regra == "Unicidade":

                    invalidos = validar_unicidade(
                        df, coluna_validacao
                    )

                elif regra == "Intervalo numérico":

                    invalidos = validar_intervalo(
                        df,
                        coluna_validacao,
                        minimo,
                        maximo
                    )

                else:

                    invalidos = validar_valores_permitidos(
                        df,
                        coluna_validacao,
                        permitidos
                    )

                resultado = gerar_resultado_validacao(
                    df, invalidos
                )

                parametros = {}
                if regra == "Intervalo numérico":
                    parametros = {"minimo": minimo, "maximo": maximo}
                elif regra == "Valores permitidos":
                    parametros = {"permitidos": permitidos}

                st.session_state.historico_validacoes.append({
                    "Data e hora": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "Coluna": coluna_validacao,
                    "Regra": regra,
                    "Parâmetros": str(parametros),
                    "Versão dos dados": len(st.session_state.historico),
                    "Total": resultado["total"],
                    "Aprovados": resultado["aprovados"],
                    "Reprovados": resultado["reprovados"],
                    "Conformidade (%)": (
                        round(resultado["taxa_aprovacao"], 2)
                        if resultado["taxa_aprovacao"] is not None else None
                    )
                })

                st.divider()

                st.subheader("Resultado da validação")

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Total de registros",
                    resultado["total"]
                )

                col2.metric(
                    "Aprovados",
                    resultado["aprovados"]
                )

                col3.metric(
                    "Reprovados",
                    resultado["reprovados"]
                )

                taxa = resultado["taxa_aprovacao"]

                col4.metric(
                    "Conformidade",
                    f"{taxa:.2f}%"
                    if taxa is not None else "N/A"
                )

                if resultado["total"] == 0:

                    st.info("A base não possui registros.")

                elif resultado["reprovados"] > 0:

                    st.warning(
                        "Foram encontrados registros "
                        "fora dos critérios definidos."
                    )

                    st.dataframe(
                        resultado["registros_invalidos"],
                        hide_index=True
                    )

                else:

                    st.success(
                        "Todos os registros atenderam "
                        "à regra selecionada."
                    )

            except (ValueError, TypeError) as erro:

                st.error(f"Erro na validação: {erro}")

with aba8:
    st.divider()
    st.subheader("Histórico de validações")
    historico_validacoes = st.session_state.historico_validacoes

    if historico_validacoes:
        st.metric("Validações realizadas", len(historico_validacoes))
        st.dataframe(historico_validacoes, hide_index=True, width="stretch")
        if st.button("Limpar histórico de validações", key="limpar_validacoes"):
            st.session_state.historico_validacoes = []
            st.rerun()
    else:
        st.info("Nenhuma validação realizada.")


# Restauração
st.sidebar.divider()

if st.sidebar.button("Restaurar dados originais", help="Restaura a base e limpa os históricos de transformações e validações."):

    st.session_state.df_tratado = (
        st.session_state.df_original.copy()
    )

    st.session_state.historico = []
    st.session_state.historico_validacoes = []

    st.rerun()

# Exportação
st.sidebar.download_button(
    label="Exportar dados tratados",
    data=exportar_csv(df),
    file_name="dados_tratados.csv",
    mime="text/csv"
)

