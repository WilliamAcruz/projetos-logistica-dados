"""Control Tower — Painel de operações de centro de distribuição.

Painel demonstrativo em Streamlit: produtividade, atingimento do plano,
OTIF, retrabalho e triagem de gargalos. Todos os dados são simulados.
"""

from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from data import (
    PROCESSOS,
    TURNOS,
    calcular_atingimento,
    calcular_otif,
    calcular_produtividade,
    calcular_taxa_retrabalho,
    detectar_gargalos,
    gerar_dados,
    resumo_por_processo,
)

# ---------------------------------------------------------------------------
# Identidade visual
# ---------------------------------------------------------------------------
AZUL_MARINHO = "#0B1F3A"
AZUL_ESCURO = "#12294D"
TEAL = "#0E9A8B"
TEAL_CLARO = "#2BBBAD"
AMBAR = "#F5A623"
VERMELHO = "#E4572E"
CINZA_TEXTO = "#5B6B7F"
FUNDO_CLARO = "#F4F7FA"


def gerar_banner() -> Image.Image:
    """Gera o banner do painel em tempo de execução (sem arquivo de imagem)."""
    largura, altura = 1200, 300
    img = Image.new("RGB", (largura, altura), (11, 31, 58))
    desenho = ImageDraw.Draw(img)
    for i in range(largura):
        tom = int(11 + 18 * i / largura)
        desenho.line([(i, 0), (i, altura)], fill=(tom, 41, 77))
    for x in range(60, largura - 60, 150):
        desenho.rectangle([x, 90, x + 110, 240], outline=(43, 187, 173), width=3)
        desenho.line([(x, 140), (x + 110, 140)], fill=(43, 187, 173), width=2)
        desenho.line([(x, 190), (x + 110, 190)], fill=(43, 187, 173), width=2)
    for x in range(90, largura - 60, 150):
        desenho.rectangle([x, 200, x + 50, 240], fill=(245, 166, 35))
    try:
        fonte = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
        fonte_menor = ImageFont.truetype("DejaVuSans.ttf", 30)
    except OSError:
        fonte = ImageFont.load_default()
        fonte_menor = fonte
    desenho.text((60, 20), "CONTROL TOWER", fill=(255, 255, 255), font=fonte)
    desenho.text(
        (60, 250),
        "Operações de CD — volume, OTIF, produtividade e gargalos",
        fill=(185, 200, 220),
        font=fonte_menor,
    )
    return img

st.set_page_config(
    page_title="Control Tower — Operações de CD",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = f"""
<style>
    .stApp {{ background-color: {FUNDO_CLARO}; }}
    [data-testid="stSidebar"] {{ background-color: {AZUL_MARINHO}; }}
    [data-testid="stSidebar"] * {{ color: #E8EEF5 !important; }}
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label,
    [data-testid="stSidebar"] .stDateInput label {{ color: #B9C8DC !important; }}
    h1, h2, h3,
    [data-testid="stHeading"] h1, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {{
        color: {AZUL_MARINHO} !important; font-weight: 700 !important;
    }}
    [data-testid="stTabs"] button p {{
        color: {CINZA_TEXTO} !important; font-weight: 600 !important;
    }}
    [data-testid="stTabs"] button[aria-selected="true"] p {{
        color: {TEAL} !important; font-weight: 700 !important;
    }}
    [data-testid="stMetricLabel"] label, [data-testid="stMetricValue"] div {{
        color: {AZUL_MARINHO} !important;
    }}
    .kpi-card {{
        background: #FFFFFF;
        border-radius: 14px;
        padding: 18px 20px;
        border-left: 6px solid {TEAL};
        box-shadow: 0 2px 10px rgba(11,31,58,0.08);
    }}
    .kpi-card.amber {{ border-left-color: {AMBAR}; }}
    .kpi-card.red {{ border-left-color: {VERMELHO}; }}
    .kpi-card.navy {{ border-left-color: {AZUL_MARINHO}; }}
    .kpi-label {{ font-size: 13px; color: {CINZA_TEXTO}; text-transform: uppercase;
        letter-spacing: 0.08em; margin-bottom: 4px; }}
    .kpi-value {{ font-size: 30px; font-weight: 700; color: {AZUL_MARINHO}; line-height: 1.1; }}
    .kpi-sub {{ font-size: 13px; color: {CINZA_TEXTO}; margin-top: 4px; }}
    .alert-box {{
        background: #FFF4E5; border: 1px solid {AMBAR}; border-left: 6px solid {AMBAR};
        border-radius: 10px; padding: 14px 16px; margin: 8px 0; color: #5C3D00;
    }}
    .alert-box.critico {{
        background: #FDECEA; border-color: {VERMELHO}; border-left-color: {VERMELHO};
        color: #5C1A0A;
    }}
    .banner-caption {{ font-size: 13px; color: {CINZA_TEXTO}; }}
    div.stButton > button {{
        background-color: {TEAL}; color: white; border-radius: 10px;
        border: none; font-weight: 600; padding: 0.5rem 1.2rem;
    }}
    div.stButton > button:hover {{ background-color: #0B7E72; color: white; }}
    div.stDownloadButton > button {{
        background-color: {AZUL_MARINHO}; color: white; border-radius: 10px;
        border: none; font-weight: 600;
    }}
    div.stDownloadButton > button:hover {{ background-color: {AZUL_ESCURO}; color: white; }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def estilizar(fig):
    """Aplica contraste forte aos textos dos gráficos (títulos, eixos e legenda)."""
    cor = "#0B1F3A"
    fig.update_layout(
        font=dict(color=cor, size=13),
        title_font=dict(color=cor, size=15),
        legend=dict(font=dict(color=cor, size=12)),
        xaxis=dict(
            tickfont=dict(color=cor, size=12),
            title_font=dict(color=cor, size=13),
        ),
        yaxis=dict(
            tickfont=dict(color=cor, size=12),
            title_font=dict(color=cor, size=13),
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# Dados (com atualização sob demanda)
# ---------------------------------------------------------------------------


def kpi_card(label: str, value: str, sub: str, estilo: str = "") -> str:
    """Cartão de indicador em HTML."""
    return (
        f'<div class="kpi-card {estilo}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div></div>'
    )


def classificar(valor: float, bom: float, atencao: float) -> str:
    """Classificação de indicador: Excelente, Atenção ou Crítico."""
    if valor >= bom:
        return "Excelente"
    if valor >= atencao:
        return "Atenção"
    return "Crítico"


# ---------------------------------------------------------------------------
# Dados (com atualização sob demanda)
# ---------------------------------------------------------------------------
if "seed" not in st.session_state:
    st.session_state.seed = 42

df_base = gerar_dados(seed=st.session_state.seed, dias=30)

# ---------------------------------------------------------------------------
# Barra lateral — filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image(gerar_banner(), width="stretch")
    st.markdown("### Filtros da operação")
    data_fim = df_base["data"].max().date()
    data_inicio_padrao = data_fim - timedelta(days=13)
    periodo = st.date_input(
        "Período",
        value=(data_inicio_padrao, data_fim),
        min_value=df_base["data"].min().date(),
        max_value=data_fim,
    )
    turnos = st.multiselect("Turno", TURNOS, default=TURNOS)
    processos = st.multiselect("Processo", PROCESSOS, default=PROCESSOS)
    st.markdown("---")
    if st.button("🔄 Atualizar dados simulados", width="stretch"):
        st.session_state.seed = st.session_state.seed + 1
        st.rerun()
    st.markdown(
        "<p style='font-size:12px; color:#B9C8DC;'>"
        "Dados simulados e demonstrativos.<br>"
        "Nenhum dado real de empresa é usado."
        "</p>",
        unsafe_allow_html=True,
    )

if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
    inicio, fim = periodo
else:
    inicio, fim = data_inicio_padrao, data_fim

df = df_base[
    (df_base["data"].dt.date >= inicio)
    & (df_base["data"].dt.date <= fim)
    & (df_base["turno"].isin(turnos))
    & (df_base["processo"].isin(processos))
].copy()

# ---------------------------------------------------------------------------
# Cabeçalho
# ---------------------------------------------------------------------------
st.image(gerar_banner(), width="stretch")
st.title("📦 Control Tower — Operações de CD")
st.markdown(
    "Painel de acompanhamento da operação do centro de distribuição: "
    "volume, atingimento do plano, OTIF, produtividade e gargalos. "
    "Os dados exibidos são **simulados e demonstrativos**."
)

if df.empty:
    st.warning("Nenhum registro no recorte selecionado. Ajuste os filtros.")
    st.stop()

# ---------------------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------------------
volume = int(df["realizado"].sum())
otif = calcular_otif(df)
produtividade = calcular_produtividade(df)
retrabalho = calcular_taxa_retrabalho(df)
atingimento = calcular_atingimento(df)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        kpi_card("Volume realizado", f"{volume:,}".replace(",", "."),
                 f"Atingimento do plano: {atingimento}%", "navy"),
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        kpi_card("OTIF", f"{otif}%",
                 f"Classificação: {classificar(otif, 95, 90)}", ""),
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        kpi_card("Produtividade", f"{produtividade} un/h",
                 "Unidades realizadas por hora trabalhada", "amber"),
        unsafe_allow_html=True,
    )
with col4:
    st.markdown(
        kpi_card("Taxa de retrabalho", f"{retrabalho}%",
                 f"Classificação: {classificar(100 - retrabalho, 98, 96)}", "red"),
        unsafe_allow_html=True,
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# Abas
# ---------------------------------------------------------------------------
aba_visao, aba_prod, aba_exp, aba_gargalos = st.tabs(
    ["Visão geral", "Produtividade", "Expedição", "Gargalos"]
)

with aba_visao:
    st.subheader("Planejado x realizado por processo")
    resumo = resumo_por_processo(df)
    fig = px.bar(
        resumo,
        x="processo",
        y=["planejado", "realizado"],
        barmode="group",
        color_discrete_map={"planejado": "#B9C8DC", "realizado": TEAL},
        labels={"value": "Unidades", "processo": "Processo", "variable": ""},
    )
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(estilizar(fig), width="stretch")

    st.subheader("Evolução diária do volume")
    diario = df.groupby("data").agg(
        planejado=("planejado", "sum"), realizado=("realizado", "sum")
    ).reset_index()
    fig2 = px.line(
        diario, x="data", y=["planejado", "realizado"],
        color_discrete_map={"planejado": AMBAR, "realizado": TEAL},
        labels={"value": "Unidades", "data": "Data", "variable": ""},
        markers=True,
    )
    fig2.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                        legend=dict(orientation="h", y=1.1))
    st.plotly_chart(estilizar(fig2), width="stretch")

    st.subheader("Desempenho por processo")
    st.dataframe(
        resumo.style.format(
            {"atingimento": "{:.1f}%", "produtividade": "{:.1f}",
             "taxa_retrabalho": "{:.2f}%"}
        ),
        width="stretch",
    )

with aba_prod:
    st.subheader("Produtividade por turno")
    por_turno = (
        df.groupby("turno")
        .apply(
            lambda g: g["realizado"].sum() / max(1.0, g["horas_trabalhadas"].sum()),
            include_groups=False,
        )
        .reset_index(name="produtividade")
    )
    ordem = {"Manhã": 0, "Tarde": 1, "Noite": 2}
    por_turno["ordem"] = por_turno["turno"].map(ordem)
    por_turno = por_turno.sort_values("ordem")
    fig3 = px.bar(
        por_turno, x="turno", y="produtividade",
        color="turno",
        color_discrete_map={"Manhã": TEAL, "Tarde": AMBAR, "Noite": AZUL_MARINHO},
        labels={"produtividade": "Unidades/hora", "turno": "Turno"},
    )
    fig3.update_layout(plot_bgcolor="white", paper_bgcolor="white", showlegend=False)
    st.plotly_chart(estilizar(fig3), width="stretch")

    st.subheader("Produtividade por processo")
    fig4 = px.bar(
        resumo.sort_values("produtividade"),
        x="produtividade", y="processo", orientation="h",
        color="produtividade", color_continuous_scale=["#F5A623", "#0E9A8B", "#0B1F3A"],
        labels={"produtividade": "Unidades/hora", "processo": "Processo"},
    )
    fig4.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(estilizar(fig4), width="stretch")

with aba_exp:
    st.subheader("OTIF — tendência diária")
    diario_otif = df.groupby("data").agg(
        pedidos=("pedidos", "sum"),
        ok=("pedidos_no_prazo_e_completos", "sum"),
    ).reset_index()
    diario_otif["otif"] = (diario_otif["ok"] / diario_otif["pedidos"] * 100).round(1)
    fig5 = px.line(
        diario_otif, x="data", y="otif", markers=True,
        labels={"otif": "OTIF (%)", "data": "Data"},
    )
    fig5.update_traces(line_color=TEAL, line_width=3)
    fig5.add_hline(y=95, line_dash="dash", line_color=AMBAR,
                    annotation_text="Meta 95%")
    fig5.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(estilizar(fig5), width="stretch")

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Pedidos no período", f"{int(df['pedidos'].sum()):,}".replace(",", "."))
    col_b.metric("Pedidos no prazo", f"{int(df['pedidos_no_prazo'].sum()):,}".replace(",", "."))
    col_c.metric("Pedidos completos", f"{int(df['pedidos_completos'].sum()):,}".replace(",", "."))

    st.subheader("Expedição por turno")
    exp = df[df["processo"] == "Expedição"].groupby("turno").agg(
        realizado=("realizado", "sum"), pedidos=("pedidos", "sum")
    ).reset_index()
    st.dataframe(exp, width="stretch")

with aba_gargalos:
    st.subheader("Triagem de gargalos")
    st.markdown(
        "Processos com produtividade abaixo de **85% da média** dos processos "
        "no recorte. É uma triagem inicial — não prova a causa do desvio."
    )
    gargalos = detectar_gargalos(df)
    if gargalos.empty:
        st.success("Nenhum processo abaixo de 85% da média no recorte selecionado.")
    else:
        for _, linha in gargalos.iterrows():
            critico = linha["produtividade"] < 0.75 * linha["media_geral"]
            classe = "critico" if critico else ""
            rotulo = "Crítico" if critico else "Atenção"
            st.markdown(
                f'<div class="alert-box {classe}"><strong>{rotulo} — '
                f"{linha['processo']}</strong><br>"
                f"Produtividade de {linha['produtividade']} un/h, "
                f"abaixo da média de {linha['media_geral']} un/h. "
                "Verificar capacidade, abastecimento e fila de tarefas.</div>",
                unsafe_allow_html=True,
            )
    st.subheader("Produtividade por processo no recorte")
    st.dataframe(
        resumo[["processo", "produtividade", "atingimento", "taxa_retrabalho"]]
        .sort_values("produtividade"),
        width="stretch",
    )

# ---------------------------------------------------------------------------
# Ações
# ---------------------------------------------------------------------------
st.markdown("---")
st.subheader("Ações")
col_e, col_r = st.columns(2)
with col_e:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Exportar dados filtrados (CSV)",
        data=csv,
        file_name="control_tower_dados_filtrados.csv",
        mime="text/csv",
        width="stretch",
    )
with col_r:
    relatorio = (
        "# Relatório — Control Tower (demonstrativo)\n\n"
        f"Período: {inicio} a {fim}\n"
        f"Turnos: {', '.join(turnos) or 'nenhum'}\n"
        f"Processos: {', '.join(processos) or 'nenhum'}\n\n"
        f"- Volume realizado: {volume} unidades\n"
        f"- Atingimento do plano: {atingimento}%\n"
        f"- OTIF: {otif}% ({classificar(otif, 95, 90)})\n"
        f"- Produtividade: {produtividade} un/h\n"
        f"- Taxa de retrabalho: {retrabalho}%\n\n"
        "Dados simulados e demonstrativos — sem dados reais de empresa.\n"
    )
    st.download_button(
        "📄 Baixar relatório do período",
        data=relatorio.encode("utf-8"),
        file_name="control_tower_relatorio.md",
        mime="text/markdown",
        width="stretch",
    )

st.markdown(
    "<p class='banner-caption'>Control Tower — painel demonstrativo. "
    "Dados simulados com semente fixa; use o botão de atualização para "
    "gerar uma nova simulação.</p>",
    unsafe_allow_html=True,
)
