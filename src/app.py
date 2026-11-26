from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import plotly.express as px
import streamlit as st

from src import metrics
from src.llm import ask_data_pilot
from src.preprocess import load_clean_sales

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")


def format_brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main() -> None:
    st.title("📊 Data Pilot — Painel & Agente de Vendas")

    df = load_clean_sales()
    if df.empty:
        st.warning("Nenhum dado encontrado em `data_processed/sales_clean.csv`. Execute `python main.py` primeiro.")
        return

    with st.sidebar:
        menu = st.radio("Navegação", ["Painel", "Conversar com os dados"], index=0)
        st.divider()
        st.subheader("Filtros (Pedidos Concluídos)")

        all_categories = sorted(df["categoria"].dropna().unique().tolist())
        all_channels = sorted(df["canal"].dropna().unique().tolist())

        selected_categories = st.multiselect("Categoria", options=all_categories, default=[])
        selected_channels = st.multiselect("Canal de venda", options=all_channels, default=[])

    if menu == "Painel":
        total_rev = metrics.get_total_revenue(df, selected_categories, selected_channels)["receita_total"]
        total_orders = metrics.get_total_orders(df, selected_categories, selected_channels)["total_pedidos_concluidos"]
        avg_ticket = metrics.get_average_ticket(df, selected_categories, selected_channels)["ticket_medio"]

        col1, col2, col3 = st.columns(3)
        col1.metric("Receita Total", format_brl(total_rev))
        col2.metric("Pedidos Concluídos", f"{total_orders}")
        col3.metric("Ticket Médio", format_brl(avg_ticket))

        st.divider()

        monthly_data = metrics.get_revenue_by_month(df, selected_categories, selected_channels)
        if monthly_data:
            fig_month = px.line(
                monthly_data,
                x="ano_mes",
                y="receita_total",
                markers=True,
                title="Receita Mensal (Pedidos Concluídos)",
                labels={"year_month": "Mês", "receita_total": "Receita (R$)"},
            )
            st.plotly_chart(fig_month, width="stretch")
        else:
            st.info("Sem dados de receita mensal para os filtros selecionados.")

        col_left, col_right = st.columns(2)

        with col_left:
            top_cities = metrics.get_top_cities_by_revenue(df, 5, selected_categories, selected_channels)
            if top_cities:
                fig_cities = px.bar(
                    top_cities,
                    x="cidade",
                    y="receita_total",
                    title="Top 5 Cidades que Mais Vendem",
                    labels={"city": "Cidade", "receita_total": "Receita (R$)"},
                )
                st.plotly_chart(fig_cities, width="stretch")
            else:
                st.info("Sem dados por cidade.")

        with col_right:
            by_channel = metrics.get_revenue_by_channel(df, selected_categories, selected_channels)
            if by_channel:
                fig_channel = px.bar(
                    by_channel,
                    x="canal",
                    y="receita_total",
                    title="Receita por Canal de Venda",
                    labels={"channel": "Canal", "receita_total": "Receita (R$)"},
                )
                st.plotly_chart(fig_channel, width="stretch")
            else:
                st.info("Sem dados por canal de venda.")

    else:
        st.subheader("💬 Converse com os dados")
        st.caption("As métricas são calculadas em Python e explicadas pelo modelo via OpenRouter.")

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        for item in st.session_state.chat_history:
            with st.chat_message(item["role"]):
                st.markdown(item["content"])
                if item.get("tools"):
                    st.caption(f"Ferramentas chamadas: {', '.join(item['tools'])}")

        prompt = st.chat_input("Pergunte sobre receita, pedidos, ticket médio, clientes únicos, cancelamentos, cidades ou canais de vendas...")
        if prompt:
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Calculando métricas e consultando o modelo..."):
                    answer, tools_used = ask_data_pilot(
                        prompt,
                        df,
                        active_categories=selected_categories or None,
                        active_channels=selected_channels or None,
                    )
                st.markdown(answer)
                if tools_used:
                    st.caption(f"Ferramentas chamadas: {', '.join(tools_used)}")

            st.session_state.chat_history.append(
                {"role": "assistant", "content": answer, "tools": tools_used}
            )


if __name__ == "__main__":
    main()