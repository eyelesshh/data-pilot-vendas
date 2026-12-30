import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from src import metricas
from src.agente import ErroNoChat, responder
from src.preparo import BRUTO, LIMPO, carregar, limpar, salvar

load_dotenv()
st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")


@st.cache_data
def dados():
    if not LIMPO.exists():
        salvar(limpar(pd.read_csv(BRUTO)))
    return carregar()


def reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def painel(df):
    st.title("Painel de vendas")
    escolha = st.selectbox("Categoria", ["Todas", *sorted(df["category"].unique())])
    filtros = {} if escolha == "Todas" else {"categoria": escolha}

    linha1 = st.columns(3)
    linha1[0].metric("Receita total", reais(metricas.receita_total(df, **filtros)))
    linha1[1].metric("Pedidos concluídos", metricas.total_pedidos(df, **filtros))
    linha1[2].metric("Ticket médio", reais(metricas.ticket_medio(df, **filtros)))
    linha2 = st.columns(3)
    linha2[0].metric("Clientes únicos", metricas.clientes_unicos(df, **filtros))
    linha2[1].metric("Receita por cliente", reais(metricas.receita_por_cliente(df, **filtros)))
    linha2[2].metric("Taxa de cancelamento", f"{metricas.taxa_cancelamento(df, **filtros):.2f}%".replace(".", ","))

    esquerda, direita = st.columns([3, 2])
    meses = pd.Series(metricas.receita_por_mes(df, **filtros))
    fig = px.bar(x=meses.index, y=meses.values, title="Receita por mês", labels={"x": "", "y": "Receita (R$)"})
    fig.update_xaxes(type="category")
    fig.update_layout(separators=",.")
    esquerda.plotly_chart(fig, width="stretch")
    cidades = pd.Series(metricas.top_cidades(df, **filtros)).iloc[::-1]
    fig = px.bar(x=cidades.values, y=cidades.index, orientation="h", title="Cinco cidades que mais vendem",
                 labels={"x": "Receita (R$)", "y": ""})
    fig.update_layout(separators=",.")
    direita.plotly_chart(fig, width="stretch")


def conversa(df):
    st.title("Converse com os dados")
    st.caption("O Python calcula e a IA explica. Exemplo: qual foi a receita de Moda no primeiro semestre de 2025?")
    historico = st.session_state.setdefault("historico", [])
    for mensagem in historico:
        mostrar(mensagem)
    if pergunta := st.chat_input("Pergunte sobre as vendas"):
        mostrar({"role": "user", "content": pergunta})
        enviar = [{"role": m["role"], "content": m["content"]} for m in historico]
        enviar.append({"role": "user", "content": pergunta})
        try:
            with st.spinner("Consultando os dados..."):
                texto, usadas = responder(df, enviar)
        except ErroNoChat as erro:
            st.error(str(erro))
            return
        resposta = {"role": "assistant", "content": texto, "usadas": usadas}
        mostrar(resposta)
        historico += [{"role": "user", "content": pergunta}, resposta]


def mostrar(mensagem):
    with st.chat_message(mensagem["role"]):
        # sem o escape, o Streamlit lê "R$ ... R$" como fórmula
        st.markdown(mensagem["content"].replace("$", "\\$"))
        if mensagem.get("usadas"):
            with st.expander("Cálculos usados", expanded=True):
                st.json(mensagem["usadas"])


menu = st.sidebar.radio("Menu", ["Painel", "Conversa"])
(painel if menu == "Painel" else conversa)(dados())
