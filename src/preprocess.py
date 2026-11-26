from pathlib import Path
import unicodedata
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / "data" / "sales.csv"
CLEAN_DATA_PATH = BASE_DIR / "data_processed" / "sales_clean.csv"

COLUMN_RENAME_MAP = {
    "order_id": "pedido_id",
    "order_date": "data",
    "date": "data",
    "product": "produto",
    "category": "categoria",
    "customer_id": "cliente_id",
    "city": "cidade",
    "channel": "canal",
    "quantity": "quantidade",
    "unit_price": "preco_unitario",
}


def _normalize_text(value: str) -> str:
    if pd.isna(value):
        return ""
    text = str(value).strip().lower()
    text = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def normalize_status(raw_status: str) -> str:
    norm = _normalize_text(raw_status)
    if norm in {"concluido", "concluida", "completed", "finalizado", "pago", "entregue"}:
        return "Concluído"
    if norm in {"cancelado", "cancelada", "cancelled", "canceled"}:
        return "Cancelado"
    return norm.capitalize() if norm else "Indefinido"


def clean_sales_data(
    input_path: Path = RAW_DATA_PATH,
    output_path: Path = CLEAN_DATA_PATH,
) -> pd.DataFrame:
    df = pd.read_csv(input_path, sep=None, engine="python")
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns=COLUMN_RENAME_MAP)

    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data"]).copy()

    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)
    df["status"] = df["status"].apply(normalize_status)

    for col in ["produto", "categoria", "cidade", "canal", "cliente_id"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    if "pedido_id" in df.columns:
        df = df.drop_duplicates(subset=["pedido_id"], keep="first").copy()
    else:
        df = df.drop_duplicates().copy()

    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df["ano_mes"] = df["data"].dt.to_period("M").astype(str)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, sep=";", decimal=",", index=False, encoding="utf-8-sig")
    return df


def load_clean_sales(clean_path: Path = CLEAN_DATA_PATH) -> pd.DataFrame:
    if not clean_path.exists():
        return clean_sales_data(output_path=clean_path)

    df = pd.read_csv(clean_path, sep=";", decimal=",", encoding="utf-8-sig")
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)
    df["receita"] = pd.to_numeric(df["receita"], errors="coerce").fillna(0.0)
    if "ano_mes" not in df.columns:
        df["ano_mes"] = df["data"].dt.to_period("M").astype(str)
    return df