# IMPORTS
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import time
from io import BytesIO


# CONFIGURAÇÕES / SESSION STATE


# FUNÇÕES


# QUESTÃO 8
@st.cache_data
def carregar_dados(fonte):
    df_bruto = pd.read_excel(fonte, sheet_name="T 468", header=None)
    return df_bruto


def tratar_dados(df_bruto):
    df_base = df_bruto.iloc[:, :4].copy()

    meses = [
        "Janeiro",
        "Fevereiro",
        "Março",
        "Abril",
        "Maio",
        "Junho",
        "Julho",
        "Agosto",
        "Setembro",
        "Outubro",
        "Novembro",
        "Dezembro",
    ]

    dados = []
    ano_atual = None

    for _, linha in df_base.iterrows():
        periodo = linha.iloc[0]

        if isinstance(periodo, str) and periodo.startswith("Média "):
            ano_atual = int(periodo.split()[-1])

        elif periodo in meses and ano_atual is not None:
            dados.append(
                {
                    "Ano": ano_atual,
                    "Mes": periodo,
                    "Diaria_media": linha.iloc[1],
                    "Gasto_medio_original": linha.iloc[2],
                    "Permanencia_media": linha.iloc[3],
                }
            )

    df = pd.DataFrame(dados)

    df["Diaria_media"] = pd.to_numeric(df["Diaria_media"], errors="coerce")

    df["Gasto_medio"] = pd.to_numeric(df["Gasto_medio_original"], errors="coerce")

    df["Permanencia_media"] = pd.to_numeric(df["Permanencia_media"], errors="coerce")

    mapa_meses = {
        "Janeiro": 1,
        "Fevereiro": 2,
        "Março": 3,
        "Abril": 4,
        "Maio": 5,
        "Junho": 6,
        "Julho": 7,
        "Agosto": 8,
        "Setembro": 9,
        "Outubro": 10,
        "Novembro": 11,
        "Dezembro": 12,
    }

    df["Mes_num"] = df["Mes"].map(mapa_meses)

    df["Data"] = pd.to_datetime({"year": df["Ano"], "month": df["Mes_num"], "day": 1})

    return df


def gerar_excel(df):
    buffer = BytesIO()
    df.to_excel(buffer, index=False)

    return buffer.getvalue()


# INTERFACE

st.title("Turismo no Rio de Janeiro")
st.header("Diária, gasto e permanência média dos visitantes")
st.write(
    "Análise dos dados de visitantes hospedados em hotéis do Município do Rio de Janeiro entre 1997 e 2002."
)

# QUESTÃO 1
# O dataset escolhido apresenta informações sobre diária média, gasto médio e permanência média dos visitantes
# hospedados em hotéis do Município do Rio de Janeiro entre 1997 e 2002.
# A escolha foi motivada pela possibilidade de analisar a evolução de indicadores relacionados à atividade turística
# ao longo do tempo e pela variedade de informações quantitativas disponíveis para criação
# de diferentes visualizações.
# A Aplicação permitirá selecionar períodos e indicadores, visualizar tabela com dados filtrados,
# realizar download do resultado e acompanhar métricas resumidas. Também serão desenvolvidos gráficos
# de barras e linhas para análise de evolução dos indicadores ao longo do tempo, gráfico de
# pizza para representar categorias derivadas dos dados, além de histograma e gráfico de dispersão
# para analisar a distribuição e a relação entre as variáveis.

st.subheader("Objetivo da aplicação")
st.write(
    """
    Esta aplicação permite explorar os indicadores de diária média, gasto médio
    e permanência média dos visitantes hospedados em hotéis do Município do Rio de Janeiro
    entre 1997 e 2002.
    """
)
st.write(
    """O usuário poderá carregar os dados, aplicar filtros, visualizar tabelas,
    gráficos e métricas e realizar o download dos resultados."""
)

# QUESTÃO 2

st.subheader("Carregamento dos dados")
# arquivo = "dados/468.xls"

arquivo = st.file_uploader(
    "Carregue o arquivo XLS do Data.Rio:",
    type=["xls"],
)

st.write(
    "Fonte dos dados: "
    "https://www.data.rio/documents/04d5bb74aa254d0bae11206e3c7771aa/about"
)

if arquivo is None:
    st.write("Nenhum arquivo foi carregado.")
    st.stop()

# QUESTÃO 6

barra = st.progress(0, "Iniciando processamento...")
time.sleep(2)

with st.spinner("Processando dados...", show_time=True):
    barra.progress(30, "Carregando arquivo xls...")
    time.sleep(2)
    df_bruto = carregar_dados(arquivo)
    barra.progress(70, "Tratando dados...")
    time.sleep(2)
    df = tratar_dados(df_bruto)
    barra.progress(100, "Processamento finalizado!")

st.write("Arquivo carregado e processado com sucesso!")

# QUESTÃO 9

if "ano_selecionado" not in st.session_state:
    st.session_state.ano_selecionado = "Todos"

if "indicador" not in st.session_state:
    st.session_state.indicador = "Diária média"

if "somente_gasto" not in st.session_state:
    st.session_state.somente_gasto = False

if "colunas_selecionadas" not in st.session_state:
    st.session_state.colunas_selecionadas = ["Ano", "Mes", "Diaria_media"]

# QUESTÃO 3

# df = tratar_dados(df_bruto)
st.markdown("---")
st.subheader("Base de dados")
st.dataframe(df)

st.markdown("---")
st.subheader("Filtros e seleção dos dados")

c1, c2, c3 = st.columns(3, border=True)

with c1:
    anos = df["Ano"].unique().tolist()
    opcoes_anos = ["Todos"] + anos
    ano_selecionado = st.selectbox(
        "Ano:",
        opcoes_anos,
        index=opcoes_anos.index(st.session_state["ano_selecionado"]),
    )
    st.session_state["ano_selecionado"] = ano_selecionado


with c2:
    opcoes_indicadores = ["Diária média", "Gasto médio", "Permanência média"]
    indicador = st.radio(
        "Indicador:",
        opcoes_indicadores,
        index=opcoes_indicadores.index(st.session_state["indicador"]),
    )
    st.session_state["indicador"] = indicador

with c3:
    somente_gasto = st.checkbox(
        "Com gasto médio disponível", value=st.session_state["somente_gasto"]
    )
    st.session_state["somente_gasto"] = somente_gasto

df_filtrado = df.copy()

if ano_selecionado != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Ano"] == ano_selecionado]

if somente_gasto:
    df_filtrado = df_filtrado[df_filtrado["Gasto_medio"].notna()]

if indicador == "Diária média":
    coluna_indicador = "Diaria_media"
elif indicador == "Gasto médio":
    coluna_indicador = "Gasto_medio"
else:
    coluna_indicador = "Permanencia_media"

# df_visualizacao = df_filtrado[["Ano", "Mes", coluna_indicador]]

# st.write(st.session_state)

# QUESTÃO 4

st.markdown("---")
st.subheader("Tabela dos dados filtrados")

colunas_disponiveis = ["Ano", "Mes", "Diaria_media", "Gasto_medio", "Permanencia_media"]

colunas_selecionadas = st.multiselect(
    "Selecione as colunas que deseja visualizar",
    colunas_disponiveis,
    default=st.session_state["colunas_selecionadas"],
)
st.session_state["colunas_selecionadas"] = colunas_selecionadas

if colunas_selecionadas:
    df_tabela = df_filtrado[colunas_selecionadas]
    st.dataframe(df_tabela)
else:
    st.write("Nenhuma coluna selecionada.")

# QUESTÃO 5

st.markdown("---")
st.subheader("Download dos dados filtrados")

if colunas_selecionadas:
    arquivo_excel = gerar_excel(df_tabela)
    st.download_button(
        "Baixar dados filtrados",
        arquivo_excel,
        file_name="dados_turismo_filtrados.xls",
    )
else:
    st.write("Selecionar pelo menos uma coluna para baixar os dados.")

# QUESTÃO 7 - Usando ajuda de IA, pois não foi ensinado na aula o uso de CSS para alteração de fundo da aplicação

st.markdown("---")
st.subheader("Personalização da Interface")

c1, c2 = st.columns(2)

with c1:
    cor_fundo = st.color_picker("Cor de fundo:", value="#FFFFFF")

with c2:
    cor_texto = st.color_picker("Cor do texto:", value="#000000")

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {cor_fundo};
        color: {cor_texto};
    }}

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp p,
    .stApp label {{
        color: {cor_texto};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# QUESTÃO 10

st.markdown("---")
st.subheader("Visualização dos indicadores")

df_grafico = df_filtrado.dropna(subset=[coluna_indicador])

df_pizza = df_filtrado.copy()
df_pizza["Faixa_permanencia"] = np.where(
    df_pizza["Permanencia_media"] >= 3, "3 dias ou mais", "Menos de 3 dias"
)

df_pizza = df_pizza["Faixa_permanencia"].value_counts().reset_index()
df_pizza.columns = ["Faixa", "Quantidade"]

c1, c2 = st.columns(2)

with c1:
    st.write("**Gráfico de barras**")
    st.bar_chart(df_grafico, x="Data", y=coluna_indicador)

with c2:
    fig_pizza = px.pie(
        df_pizza,
        names="Faixa",
        values="Quantidade",
        title="Meses por faixa de permanência média",
    )

    st.plotly_chart(fig_pizza)

st.write("**Evolução ao longo do tempo**")
st.line_chart(df_grafico, x="Data", y=coluna_indicador)

# QUESTÃO 11

st.markdown("---")
st.subheader("Visualizações avançadas")

c1, c2 = st.columns(2)

with c1:
    st.write("**Histograma**")
    fig_hist, ax_hist = plt.subplots()
    ax_hist.hist(df_grafico[coluna_indicador])
    ax_hist.set_xlabel(indicador)
    ax_hist.set_ylabel("Frequência")
    st.pyplot(fig_hist)

with c2:
    st.write("**Gráfico de dispersão**")
    df_scatter = df_filtrado.dropna(subset=["Diaria_media", "Permanencia_media"])
    fig_scatter, ax_scatter = plt.subplots()
    ax_scatter.scatter(df_scatter["Diaria_media"], df_scatter["Permanencia_media"])
    ax_scatter.set_xlabel("Diária média")
    ax_scatter.set_ylabel("Permanência média")
    st.pyplot(fig_scatter)

# QUESTAO 12

st.markdown("---")
st.subheader("Resumo dos dados")

quantidade_registros = len(df_grafico)

media_indicador = df_grafico[coluna_indicador].mean()
soma_indicador = df_grafico[coluna_indicador].sum()

if indicador == "Permanência média":
    valor_media = f"{media_indicador:.2f} dias"
    valor_soma = f"{soma_indicador:.2f} dias"
else:
    valor_media = f"{media_indicador:.2f} R$"
    valor_soma = f"{soma_indicador:.2f} R$"

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Quantidade de registros", quantidade_registros)

with c2:
    st.metric(f"Média - {indicador}", valor_media)

with c3:
    st.metric(f"Soma - {indicador}", valor_soma)

st.caption(
    """A soma representa a soma artimética dos valores médios do período
    filtrado e não deve ser interpretada como um total de gastos, diárias
    ou permanência dos visitantes."""
)
