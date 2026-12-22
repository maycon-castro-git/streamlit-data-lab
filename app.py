
import streamlit as st
import hashlib

from utils.data_loader import (
    carregar_dados,
    analisar_qualidade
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
if st.session_state.get("arquivo_id") != arquivo_id:

    try:
        df = carregar_dados(arquivo)

        st.session_state.df_original = df.copy()
        st.session_state.df_tratado = df.copy()
        st.session_state.arquivo_id = arquivo_id
        st.session_state.historico = []

    except Exception as erro:
        st.error(f"Erro ao carregar: {erro}")
        st.stop()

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
aba1, aba2, aba3, aba4, aba5, aba6 = st.tabs([
    "Visualização",
    "Estrutura",
    "Qualidade",
    "Tratamento",
    "Histórico",
    "Análise Exploratória"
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

    st.subheader("Valores ausentes por coluna")

    st.dataframe(
        df.isna().sum().rename("Valores nulos")
    )

    st.subheader("Registros duplicados")

    st.dataframe(
        df[df.duplicated(keep=False)],
        hide_index=True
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

    if tipos["numericas"]:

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


# Restauração
st.sidebar.divider()

if st.sidebar.button("Restaurar dados originais"):

    st.session_state.df_tratado = (
        st.session_state.df_original.copy()
    )

    st.session_state.historico = []

    st.rerun()

# Exportação
st.sidebar.download_button(
    label="Exportar dados tratados",
    data=exportar_csv(df),
    file_name="dados_tratados.csv",
    mime="text/csv"
)
