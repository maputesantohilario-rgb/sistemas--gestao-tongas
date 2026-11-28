import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Tongas BBQ - Gestão Comercial", page_icon="🔥", layout="wide")

# ---------- ESTILO TONGAS BBQ ----------
st.markdown("""
<style>
    .stApp { background-color: #111111; color: white; }
    header { visibility: hidden; }
    .block-container { padding-top: 1rem; }
    [data-testid="stSidebar"] { background-color: #1A1A1A; border-right: 1px solid #2A2A2A; }
    .stTextInput input, .stSelectbox div[data-baseweb="select"], .stNumberInput input { background-color: #1E1E1E !important; color: white !important; border: 1px solid #333 !important; border-radius: 10px !important; }
    .stButton button { background-color: #FFC107 !important; color: black !important; font-weight: 800 !important; border-radius: 10px !important; height: 48px; width: 100%; border: none; }
    .kpi-card { background: white; color: black; border-radius: 14px; padding: 18px; height: 130px; }
    .kpi-label { color: #666; font-size: 13px; font-weight: 600; }
    .kpi-value { font-size: 28px; font-weight: 800; margin: 6px 0; }
    .kpi-sub { font-size: 12px; }
    .white-box { background: white; color: black; border-radius: 14px; padding: 18px; }
    .logo-title { font-size: 28px; font-weight: 900; }
    .logo-sub { color: #FFC107; font-weight: 700; font-size: 13px; letter-spacing: 2px; }
</style>
""", unsafe_allow_html=True)

# ---------- FICHEIROS - GUARDA PARA SEMPRE ----------
ENTRADAS_FILE = "entradas.csv"
VENDAS_FILE = "vendas.csv"
STOCK_FILE = "stock.csv"

def carregar_csv(ficheiro, colunas):
    if os.path.exists(ficheiro):
        try:
            df = pd.read_csv(ficheiro)
            return df if len(df.columns) > 0 else pd.DataFrame(columns=colunas)
        except:
            return pd.DataFrame(columns=colunas)
    return pd.DataFrame(columns=colunas)

def guardar_csv(df, ficheiro):
    df.to_csv(ficheiro, index=False)

def hora_agora():
    return datetime.now().strftime("%H:%M")
def data_hoje():
    return datetime.now().strftime("%Y-%m-%d")

if "logged" not in st.session_state: st.session_state.logged = False
if "pagina" not in st.session_state: st.session_state.pagina = "📊 Overview"

if "entradas_df" not in st.session_state:
    df = carregar_csv(ENTRADAS_FILE, ["Data", "Hora", "Nome", "Telefone", "Comprou?", "Valor"])
    if df.empty:
        df = pd.DataFrame([
            {"Data": data_hoje(), "Hora": "09:15", "Nome": "San Thiago", "Telefone": "84 123 4567", "Comprou?": "Sim", "Valor": "450 MT"},
            {"Data": data_hoje(), "Hora": "10:02", "Nome": "Ana Matola", "Telefone": "84 987 6543", "Comprou?": "Sim", "Valor": "680 MT"},
            {"Data": data_hoje(), "Hora": "10:40", "Nome": "Visitante", "Telefone": "-", "Comprou?": "Não", "Valor": "0 MT"},
            {"Data": data_hoje(), "Hora": "11:10", "Nome": "João", "Telefone": "82 555 1122", "Comprou?": "Sim", "Valor": "520 MT"},
            {"Data": data_hoje(), "Hora": "11:45", "Nome": "Visitante", "Telefone": "-", "Comprou?": "Não", "Valor": "0 MT"},
        ])
        guardar_csv(df, ENTRADAS_FILE)
    st.session_state.entradas_df = df

if "vendas_df" not in st.session_state:
    df = carregar_csv(VENDAS_FILE, ["Pedido", "Data", "Hora", "Cliente", "Itens", "Valor", "Estado"])
    if df.empty:
        df = pd.DataFrame([
            {"Pedido": "#001", "Data": data_hoje(), "Hora": "09:15", "Cliente": "San Thiago", "Itens": "Frango Grelhado + 2 Cervejas", "Valor": "450,00 MT", "Estado": "Pago"},
            {"Pedido": "#002", "Data": data_hoje(), "Hora": "10:02", "Cliente": "Ana Matola", "Itens": "Costeletas BBQ + Batata", "Valor": "680,00 MT", "Estado": "Pendente"},
            {"Pedido": "#003", "Data": data_hoje(), "Hora": "11:10", "Cliente": "João", "Itens": "Espetada Mista", "Valor": "520,00 MT", "Estado": "Pago"},
        ])
        guardar_csv(df, VENDAS_FILE)
    st.session_state.vendas_df = df

if "stock_df" not in st.session_state:
    df = carregar_csv(STOCK_FILE, ["Produto", "Atual", "Mínimo", "Estado"])
    if df.empty:
        df = pd.DataFrame([
            {"Produto": "Frango", "Atual": "45 kg", "Mínimo": "20 kg", "Estado": "✅ OK"},
            {"Produto": "Costeletas", "Atual": "12 kg", "Mínimo": "15 kg", "Estado": "⚠️ Baixo"},
            {"Produto": "Cerveja 2M", "Atual": "120 un", "Mínimo": "50 un", "Estado": "✅ OK"},
            {"Produto": "Batata", "Atual": "8 kg", "Mínimo": "10 kg", "Estado": "⚠️ Baixo"},
            {"Produto": "Carvão", "Atual": "5 sacos", "Mínimo": "4 sacos", "Estado": "✅ OK"},
        ])
        guardar_csv(df, STOCK_FILE)
    st.session_state.stock_df = df

# ---------- LOGIN ----------
if not st.session_state.logged:
    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c2:
        st.markdown("<br><br><div style='text-align:center'><div style='font-size:70px;'>🔥</div><div class='logo-title'>TONGAS <span style='color:#FFC107'>BBQ</span></div><div class='logo-sub'>GESTÃO COMERCIAL</div><p style='color:#999; font-size:13px;'>Matola, Moçambique</p></div>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align:center; color:white;'>Bem-vindo de volta</h3><p style='text-align:center; color:#999; font-size:13px;'>Faça login para aceder ao painel</p>", unsafe_allow_html=True)
        tel = st.text_input("Telefone", placeholder="+258 84 000 0000")
        senha = st.text_input("Senha", type="password", placeholder="••••••••")
        if st.button("Entrar"):
            if tel and senha:
                st.session_state.logged = True
                st.rerun()
            else:
                st.error("Preenche telefone e senha.")
        st.markdown("<div style='display:flex; justify-content:space-between; font-size:13px; margin-top:10px;'><span style='color:#999;'>☐ Lembrar-me</span><span style='color:#FFC107;'>Esqueceu a senha?</span></div><p style='text-align:center; color:#777; font-size:12px; margin-top:20px;'>Não tem conta? <span style='color:#FFC107; font-weight:700;'>Criar conta</span></p>", unsafe_allow_html=True)
    st.stop()

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("<div style='text-align:center; padding:10px 0;'><div style='font-size:40px;'>🔥</div><div style='font-size:20px; font-weight:900;'>TONGAS <span style='color:#FFC107'>BBQ</span></div><div style='color:#FFC107; font-size:10px; letter-spacing:2px;'>GESTÃO COMERCIAL</div></div>", unsafe_allow_html=True)
    st.session_state.pagina = st.radio("Menu", ["📊 Overview", "🛒 Vendas", "📦 Stock", "👥 Pessoas / Clientes", "🧾 Faturas", "📈 Relatórios"], label_visibility="collapsed")
    st.markdown("<br><p style='color:#666; font-size:11px; text-align:center;'>✅ Guardado para sempre<br>em CSV</p>", unsafe_allow_html=True)
    if st.button("Sair"):
        st.session_state.logged = False
        st.rerun()
    st.markdown("<p style='color:#666; font-size:11px; text-align:center;'>Administrador<br>admin@tongasbbq.co.mz</p>", unsafe_allow_html=True)

pagina = st.session_state.pagina
entradas_df = st.session_state.entradas_df
vendas_df = st.session_state.vendas_df
stock_df = st.session_state.stock_df

hoje_df = entradas_df[entradas_df["Data"] == data_hoje()] if "Data" in entradas_df.columns else entradas_df
total = len(hoje_df)
compraram = len(hoje_df[hoje_df["Comprou?"] == "Sim"]) if total > 0 else 0
nao_compraram = total - compraram
conversao = round(compraram/total*100, 1) if total > 0 else 0

# ---------- OVERVIEW ----------
if pagina == "📊 Overview":
    st.markdown("## Overview")
    st.markdown("<p style='color:#999;'>Bem-vindo de volta, Administrador! Aqui está o resumo de hoje.</p>", unsafe_allow_html=True)
    a,b,c,d = st.columns(4)
    with a: st.markdown('<div class="kpi-card"><div class="kpi-label">💰 Vendas Hoje</div><div class="kpi-value">12,450 MT</div><div class="kpi-sub" style="color:green;">▲ 12% vs ontem</div></div>', unsafe_allow_html=True)
    with b: st.markdown(f'<div class="kpi-card"><div class="kpi-label">👥 Entraram Hoje</div><div class="kpi-value">{total} Pessoas</div><div class="kpi-sub">{compraram} compraram • {nao_compraram} não</div></div>', unsafe_allow_html=True)
    with c: st.markdown(f'<div class="kpi-card"><div class="kpi-label">🎯 Conversão</div><div class="kpi-value">{conversao}%</div><div class="kpi-sub" style="color:green;">{compraram} de {total} compraram</div></div>', unsafe_allow_html=True)
    with d: st.markdown('<div class="kpi-card"><div class="kpi-label">📈 Lucro do Mês</div><div class="kpi-value">86,300 MT</div><div class="kpi-sub" style="color:green;">▲ 18% vs mês passado</div></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    colA, colB = st.columns([1.6, 1])
    with colA:
        st.markdown('<div class="white-box"><h3>Lista de Vendas Recentes</h3>', unsafe_allow_html=True)
        st.dataframe(vendas_df.tail(10), hide_index=True, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with colB:
        st.markdown('<div class="white-box"><h3>Produtos Mais Vendidos</h3>', unsafe_allow_html=True)
        st.bar_chart(pd.DataFrame({"Produto": ["Frango Grelhado", "Costeletas BBQ", "Espetada Mista", "Burger BBQ"], "Vendas": [45, 32, 28, 20]}).set_index("Produto"))
        st.markdown('</div>', unsafe_allow_html=True)

# ---------- VENDAS ----------
elif pagina == "🛒 Vendas":
    st.markdown("## 🛒 Vendas")
    st.markdown("### Nova Venda")
    c1,c2,c3 = st.columns(3)
    with c1: cliente = st.text_input("Nome do Cliente")
    with c2: item = st.selectbox("Produto", ["Frango Grelhado", "Costeletas BBQ", "Espetada Mista", "Burger BBQ", "Frango Inteiro"])
    with c3: valor = st.text_input("Valor (MT)", placeholder="450")
    if st.button("Registar Venda"):
        novo = pd.DataFrame([{"Pedido": f"#{len(vendas_df)+1:03d}", "Data": data_hoje(), "Hora": hora_agora(), "Cliente": cliente or "Visitante", "Itens": item, "Valor": f"{valor} MT", "Estado": "Pago"}])
        st.session_state.vendas_df = pd.concat([vendas_df, novo], ignore_index=True)
        guardar_csv(st.session_state.vendas_df, VENDAS_FILE)
        st.success(f"Venda guardada para sempre às {hora_agora()}")
        st.rerun()
    st.markdown("### Todas as Vendas")
    st.dataframe(vendas_df, hide_index=True, use_container_width=True)
    st.download_button("⬇️ Baixar Vendas (CSV)", vendas_df.to_csv(index=False), "vendas_tongas.csv", "text/csv")

# ---------- STOCK ----------
elif pagina == "📦 Stock":
    st.markdown("## 📦 Stock")
    st.dataframe(stock_df, hide_index=True, use_container_width=True)
    st.markdown("### Adicionar / Atualizar Stock")
    c1,c2 = st.columns(2)
    with c1: p = st.text_input("Produto")
    with c2: q = st.text_input("Quantidade Atual", placeholder="Ex: 45 kg")
    if st.button("Guardar Stock"):
        if p and q:
            novo = pd.DataFrame([{"Produto": p, "Atual": q, "Mínimo": "-", "Estado": "✅ OK"}])
            # Se já existe, atualiza, senão adiciona
            if p in stock_df["Produto"].values:
                st.session_state.stock_df.loc[st.session_state.stock_df["Produto"] == p, "Atual"] = q
            else:
                st.session_state.stock_df = pd.concat([stock_df, novo], ignore_index=True)
            guardar_csv(st.session_state.stock_df, STOCK_FILE)
            st.success(f"{p} guardado!")
            st.rerun()

# ---------- PESSOAS / CLIENTES ----------
elif pagina == "👥 Pessoas / Clientes":
    st.markdown("## 👥 Pessoas que Entraram vs Compraram")
    st.markdown(f"**Agora são {hora_agora()} - {data_hoje()}** - a hora entra sozinha e fica guardada para sempre.")
    a,b,c = st.columns(3)
    with a: st.markdown(f'<div class="kpi-card"><div class="kpi-label">🚶 Entraram Hoje</div><div class="kpi-value">{total}</div><div class="kpi-sub">Total hoje</div></div>', unsafe_allow_html=True)
    with b: st.markdown(f'<div class="kpi-card"><div class="kpi-label">✅ Compraram</div><div class="kpi-value">{compraram}</div><div class="kpi-sub" style="color:green;">{conversao}% conversão</div></div>', unsafe_allow_html=True)
    with c: st.markdown(f'<div class="kpi-card"><div class="kpi-label">❌ Não Compraram</div><div class="kpi-value">{nao_compraram}</div><div class="kpi-sub" style="color:red;">Perdidos hoje</div></div>', unsafe_allow_html=True)
    st.markdown("### ⚡ Registo Rápido - 1 Clique")
    st.info("Escreve o nome se souberes e clica. A hora fica automática.")
    nome = st.text_input("Nome (opcional)", placeholder="Ex: San Thiago")
    telf = st.text_input("Telefone (opcional)", placeholder="84 000 0000")
    valor_venda = st.text_input("Se comprou, valor (MT)", placeholder="450")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Entrou e COMPROU"):
            novo = pd.DataFrame([{"Data": data_hoje(), "Hora": hora_agora(), "Nome": nome or "Visitante", "Telefone": telf or "-", "Comprou?": "Sim", "Valor": f"{valor_venda or '0'} MT"}])
            st.session_state.entradas_df = pd.concat([entradas_df, novo], ignore_index=True)
            guardar_csv(st.session_state.entradas_df, ENTRADAS_FILE)
            st.success(f"Guardado para sempre às {hora_agora()}!")
            st.rerun()
    with col2:
        if st.button("❌ Entrou e NÃO Comprou"):
            novo = pd.DataFrame([{"Data": data_hoje(), "Hora": hora_agora(), "Nome": nome or "Visitante", "Telefone": telf or "-", "Comprou?": "Não", "Valor": "0 MT"}])
            st.session_state.entradas_df = pd.concat([entradas_df, novo], ignore_index=True)
            guardar_csv(st.session_state.entradas_df, ENTRADAS_FILE)
            st.warning(f"Guardado para sempre às {hora_agora()}!")
            st.rerun()
    st.markdown("### 📋 Histórico - Nunca se apaga")
    datas = sorted(entradas_df["Data"].unique().tolist(), reverse=True) if "Data" in entradas_df.columns else []
    data_filtro = st.selectbox("Ver dia:", ["Hoje"] + datas)
    mostrar = hoje_df if data_filtro == "Hoje" else entradas_df[entradas_df["Data"] == data_filtro]
    st.dataframe(mostrar, hide_index=True, use_container_width=True)
    st.download_button("⬇️ Baixar Entradas (CSV)", entradas_df.to_csv(index=False), "entradas_tongas.csv", "text/csv")

# ---------- FATURAS ----------
elif pagina == "🧾 Faturas":
    st.markdown("## 🧾 Faturas")
    st.dataframe(vendas_df, hide_index=True, use_container_width=True)
    st.info("Cada venda gera uma fatura. Podes baixar a lista em cima em Vendas.")

# ---------- RELATÓRIOS ----------
elif pagina == "📈 Relatórios":
    st.markdown("## 📈 Relatórios")
    st.markdown("### Por Dia")
    if not entradas_df.empty:
        resumo = entradas_df.groupby("Data").size().reset_index(name="Entraram")
        comprados = entradas_df[entradas_df["Comprou?"] == "Sim"].groupby("Data").size().reset_index(name="Compraram")
        resumo = resumo.merge(comprados, on="Data", how="left").fillna(0)
        resumo["Conversão %"] = (resumo["Compraram"] / resumo["Entraram"] * 100).round(1)
        st.dataframe(resumo, hide_index=True, use_container_width=True)
        st.bar_chart(resumo.set_index("Data")[["Entraram", "Compraram"]])
    else:
        st.info("Ainda sem dados.")
    st.markdown("### Totais Gerais")
    st.write(f"Total entradas guardadas: **{len(entradas_df)}** | Total vendas guardadas: **{len(vendas_df)}**")
    st.download_button("⬇️ Baixar Relatório Entradas", entradas_df.to_csv(index=False), "relatorio_entradas.csv", "text/csv")
