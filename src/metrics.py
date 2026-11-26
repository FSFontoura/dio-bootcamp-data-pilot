from typing import Optional
import pandas as pd


def _filter_sales(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
    only_completed: bool = True,
) -> pd.DataFrame:
    filtered = df.copy()
    if categories:
        filtered = filtered[filtered["categoria"].isin(categories)]
    if channels:
        filtered = filtered[filtered["canal"].isin(channels)]
    if only_completed:
        filtered = filtered[filtered["status"] == "Concluído"]
    return filtered


def get_total_revenue(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> dict:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    return {"receita_total": round(float(completed["receita"].sum()), 2)}


def get_total_orders(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> dict:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    return {"total_pedidos_concluidos": int(len(completed))}


def get_average_ticket(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> dict:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    ticket = float(completed["receita"].mean()) if len(completed) > 0 else 0.0
    return {"ticket_medio": round(ticket, 2)}


def get_unique_customers(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> dict:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    unique_count = int(completed["cliente_id"].nunique()) if "cliente_id" in completed.columns else 0
    return {"clientes_unicos": unique_count}


def get_cancellation_rate(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> dict:
    all_filtered = _filter_sales(df, categories, channels, only_completed=False)
    total_orders = len(all_filtered)
    if total_orders == 0:
        return {"taxa_cancelamento_pct": 0.0, "pedidos_cancelados": 0, "total_pedidos": 0}
    canceled = int((all_filtered["status"] == "Cancelado").sum())
    rate = (canceled / total_orders) * 100.0
    return {
        "taxa_cancelamento_pct": round(rate, 2),
        "pedidos_cancelados": canceled,
        "total_pedidos": total_orders,
    }


def get_average_revenue_by_city(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> list[dict]:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    if completed.empty:
        return []
    grouped = (
        completed.groupby("cidade", as_index=False)["receita"]
        .mean()
        .sort_values("receita", ascending=False)
    )
    return [
        {"cidade": row["cidade"], "receita_media": round(float(row["receita"]), 2)}
        for _, row in grouped.iterrows()
    ]


def get_revenue_by_channel(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> list[dict]:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    if completed.empty:
        return []
    grouped = (
        completed.groupby("canal", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
    )
    return [
        {"canal": row["canal"], "receita_total": round(float(row["receita"]), 2)}
        for _, row in grouped.iterrows()
    ]


def get_revenue_by_month(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> list[dict]:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    if completed.empty:
        return []
    grouped = (
        completed.groupby("ano_mes", as_index=False)["receita"]
        .sum()
        .sort_values("ano_mes", ascending=True)
    )
    return [
        {"ano_mes": row["ano_mes"], "receita_total": round(float(row["receita"]), 2)}
        for _, row in grouped.iterrows()
    ]


def get_top_cities_by_revenue(
    df: pd.DataFrame,
    top_n: int = 5,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> list[dict]:
    completed = _filter_sales(df, categories, channels, only_completed=True)
    if completed.empty:
        return []
    grouped = (
        completed.groupby("cidade", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(top_n)
    )
    return [
        {"cidade": row["cidade"], "receita_total": round(float(row["receita"]), 2)}
        for _, row in grouped.iterrows()
    ]


def get_sales_summary(
    df: pd.DataFrame,
    categories: Optional[list[str]] = None,
    channels: Optional[list[str]] = None,
) -> dict:
    return {
        "total_revenue": get_total_revenue(df, categories=categories, channels=channels),
        "total_orders": get_total_orders(df, categories=categories, channels=channels),
        "average_ticket": get_average_ticket(df, categories=categories, channels=channels),
        "unique_customers": get_unique_customers(df, categories=categories, channels=channels),
        "cancellation_rate": get_cancellation_rate(df, categories=categories, channels=channels),
    }
    