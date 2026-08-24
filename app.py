import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt
import plotly.express as px
import pydeck as pdk

from plotly.subplots import make_subplots

df1 = pd.read_csv("docs\HIST_PAINEL_COVIDBR_2025_Parte1_05set2025.csv", sep=";")
df2 = pd.read_csv("docs\HIST_PAINEL_COVIDBR_2025_Parte2_05set2025.csv", sep=";")

df = pd.concat([df1, df2])

st.title("TP2 - Visualização de Dados da COVID-19")

# EXERCÍCIO 1 - IMPORTÂNCIA DA VISUALIZAÇÃO DE DADOS
# Durante a pandemia a visualização de dados foi de extrema importância devido o efeito devastador na vida das pessoas.
# Nos ajudou a verificar tendências e períodos de maior contaminação, o que nos ajudava a tomar decisões mais informadas, inclusive de foro íntimo.
# Para as autoridades, as informações puderam apoiar decisões na distribuição de recursos, como hospitais, e também na planejamento de estratégias de prevenção.

# EXERCÍCIO 2 - GRÁFICO DE BARRAS COM STREAMLIT

df_sp = df[
    (df["estado"] == "SP") &
    (df["municipio"].isna()) &
    (df["codmun"].isna())
]

df_sp_semana = df_sp.groupby("semanaEpi")["casosNovos"].sum()
df_sp_semana = df_sp_semana.reset_index()

st.subheader("Exercício 2: Casos novos de COVID-19 em São Paulo")

st.bar_chart(
    df_sp_semana,
    x="semanaEpi",
    y="casosNovos"
)

# Interpretação:
# Escolhemos são paulo por possuir a maior população e ter apresentado expressivos casos de COVID-19, o que permite melhor visualização.
# Pelas semanas de 2025, pudemos ver que os casos novos não se mantiveram constantes, com grande variação entre as semanas.

# EXERCÍCIO 3 - GRÁFICO DE LINHA COM STREAMLIT

df_brasil = df[df["regiao"] == "Brasil"]
df_brasil_semana = df_brasil.groupby("semanaEpi")["obitosAcumulado"].last()
df_brasil_semana = df_brasil_semana.reset_index()

st.subheader("Exercício 3: Óbitos acumulados de COVID-19 no Brasil")
st.line_chart(
    df_brasil_semana,
    x="semanaEpi",
    y="obitosAcumulado"
)

# Interpretação:
# A linha parece não apresentar avanço na quantidade de óbitos, mas é por causa do eixo y do grafico, pois a quantidade em 2025 já começa na casa dos 700 mil.
# Talvez uma melhor forma de visualizar fosse transformar os dados por 100 mil habitantes.

# EXERCÍCIO 4 - GRÁFICO DE ÁREA COM STREAMLIT

df_sp_area = df[
    (df["estado"] == "SP") &
    (df["municipio"].isna()) &
    (df["codmun"].isna())
]

df_mg_area = df[
    (df["estado"] == "MG") &
    (df["municipio"].isna()) &
    (df["codmun"].isna())
]

df_rj_area = df[
    (df["estado"] == "RJ") &
    (df["municipio"].isna()) &
    (df["codmun"].isna())
]

st.subheader("Exercício 4: Casos acumulados de COVID-19 em SP, MG e RJ")

sp_semana = df_sp_area.groupby("semanaEpi")["casosAcumulado"].last()
mg_semana = df_mg_area.groupby("semanaEpi")["casosAcumulado"].last()
rj_semana = df_rj_area.groupby("semanaEpi")["casosAcumulado"].last()

df_area = pd.DataFrame({
    "semanaEpi": sp_semana.index,
    "SP": sp_semana.values,
    "MG": mg_semana.values,
    "RJ": rj_semana.values
})


st.area_chart(
    df_area,
    x="semanaEpi",
    y=["SP", "MG", "RJ"]
)

# Interpretação: 
# O maior estado em casos acumulados é o estado de São Paulo, porém o gráfico empilhado não nos ajuda a verificar com tanta facilidade essa diferença.

# EXERCÍCIO 5 - MAPA COM STREAMLIT
df_sp_municipios = df[
    (df["estado"] == "SP") &
    (df["municipio"].notna())
]
data_mais_recente = df_sp_municipios["data"].max()
df_sp_municipios = df_sp_municipios[df_sp_municipios["data"] == data_mais_recente]
df_top5 = df_sp_municipios.sort_values(by="casosAcumulado", ascending=False).head(5)
df_top5 = df_top5.reset_index(drop=True)

df_top5["latitude"] = [
    -23.5503,
    -22.9056,
    -20.8100,
    -23.1805,
    -23.5017
]

df_top5["longitude"] = [
    -46.6339,
    -47.0608,
    -49.3800,
    -45.8873,
    -47.4581
]

st.subheader("Exercício 5: Mapa com os 5 municípios com mais casos acumulados de COVID-19 em São Paulo")
st.map(df_top5[["latitude", "longitude"]])

# Interpretação: 
# Ver geograficamente permite perceber uma maior conexão do leitor, ao acrescentar uma dimensão espacial dos dados, auxiliando na identificação das principais cidades.

# EXERCÍCIO 6 - VISUALIZAÇÃO COM MATPLOTLIB
df_estados = df[
    (df["estado"].notna()) &
    (df["municipio"].isna()) &
    (df["codmun"].isna())
]

df_semanas = df_estados.groupby("semanaEpi")[["casosNovos", "obitosNovos"]].sum()
df_semanas = df_semanas.reset_index()
# neste ponto precisei colocar regra para não pegar semanas em que os valores estão zerados como a semana 36.
df_semanas = df_semanas[
    (df_semanas["casosNovos"] != 0) |
    (df_semanas["obitosNovos"] != 0)
]
semana_recente = df_semanas["semanaEpi"].max()

df_semana_recente = df_estados[df_estados["semanaEpi"] == semana_recente]
df_estado_semana = df_semana_recente.groupby("estado")[["casosNovos", "obitosNovos"]].sum()
df_estado_semana = df_estado_semana.reset_index()

st.subheader(f"Exercício 6: Casos novos e óbitos novos por estado - Semana {semana_recente}")

fig, ax = plt.subplots(2, 1, figsize=(14, 10))

ax[0].bar(
    df_estado_semana["estado"],
    df_estado_semana["casosNovos"]
)

ax[0].set_title("Casos novos")
ax[0].set_xlabel("Estado")
ax[0].set_ylabel("Quantidade")


ax[1].bar(
    df_estado_semana["estado"],
    df_estado_semana["obitosNovos"]
)

ax[1].set_title("Óbitos novos")
ax[1].set_xlabel("Estado")
ax[1].set_ylabel("Quantidade")

st.pyplot(fig)

# Interpretação:
# A principal diferencia entre os dois gráficos, é que a notificação de casos novos, não acontece ao mesmo tempo aos óbitos.
# Durante a pandemia, essa era a realidade, havia um tempo após os novos casos diagnósticados e notificados, até que os óbitos iam aparecendo.

# EXERCÍCIO 7 - BOXPLOT COM SEABORN

df_regioes = df_estados[df_estados["regiao"].isin(["Norte", "Nordeste", "Sudeste"])]
df_regioes_semana = df_regioes.groupby(["regiao", "semanaEpi"])["casosNovos"].sum()
df_regioes_semana = df_regioes_semana.reset_index()

st.subheader("Exercício 7: Distribuição semanal dos casos novos por região")

fig, ax = plt.subplots(figsize=(10, 6))

sns.boxplot(
    data=df_regioes_semana,
    x="regiao",
    y="casosNovos"
)

st.pyplot(fig)

# Interpretação:
# O Sudeste apresenta a maior mediana, indicado que suas semanas típicas tiveram volumes superiores aos observadods nas demais regiões.

# EXERCÍCIO 8 - GRÁFICO DE ÁREA COM ALTAIR
df_sudeste = df_estados[df_estados["regiao"] == "Sudeste"]

df_sudeste = df_estados[df_estados["regiao"] == "Sudeste"]
df_sudeste_semana = df_sudeste.groupby("semanaEpi")["casosNovos"].sum()

df_sudeste_semana = df_sudeste_semana.reset_index()
df_sudeste_semana = df_sudeste_semana[df_sudeste_semana["semanaEpi"] <= semana_recente]

st.subheader("Exercício 8: Casos novos de COVID-19 na Região Sudeste")

grafico_area = alt.Chart(
    df_sudeste_semana
).mark_area().encode(
    x="semanaEpi",
    y="casosNovos"
)

st.altair_chart(grafico_area)

# Interpretação:
# Novamente a escolha da região foi por possuir uma grande população e quantidade expressiva de novos casos notificados.
# O gráfico nos mostra que 2025 não houve uma constante nos novos casos, com apenas alguns picos importantes.
# Pode haver problemas de notificação, tendo em vista que nesta época, a imunização populacional já era uma realidade.

# EXERCÍCIO 9 - HEATMAP COM ALTAIR

df_sp_correlacao = df_estados[
    (df_estados["estado"] == "SP") &
    (df_estados["semanaEpi"] <= semana_recente)
]

matriz_correlacao = df_sp_correlacao[
    ["casosNovos", "obitosNovos"]
].corr()

df_correlacao = pd.DataFrame({
    "Variavel_X": [
        "Casos novos",
        "Casos novos",
        "Óbitos novos",
        "Óbitos novos"
    ],

    "Variavel_Y": [
        "Casos novos",
        "Óbitos novos",
        "Casos novos",
        "Óbitos novos"
    ],

    "Correlacao": [
        matriz_correlacao.loc["casosNovos", "casosNovos"],
        matriz_correlacao.loc["casosNovos", "obitosNovos"],
        matriz_correlacao.loc["obitosNovos", "casosNovos"],
        matriz_correlacao.loc["obitosNovos", "obitosNovos"]
    ]
})

st.subheader("Exercício 9: Correlação entre casos novos e óbitos novos em São Paulo")

heatmap = alt.Chart(df_correlacao).mark_rect().encode(
    x="Variavel_X:N",
    y="Variavel_Y:N",
    color="Correlacao:Q"
)

st.altair_chart(
    heatmap,
    use_container_width=True
)

# Interpretação:
# A correlação entre casos novos e óbitos novos é alta, mas não podemos dizer se eram as mesmas pessoas.
# O interessante seria termos outras variáveis para estabelecer correlações mais profundas

# EXERCÍCIO 10


# EXERCÍCIO 11


# EXERCÍCIO 12