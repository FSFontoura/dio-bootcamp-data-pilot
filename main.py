from src.preprocess import CLEAN_DATA_PATH, clean_sales_data


def main() -> None:
    df_clean = clean_sales_data()
    print(f"Dados limpos salvos em: {CLEAN_DATA_PATH}")
    print(f"Total de registros após limpeza: {len(df_clean)}")


if __name__ == "__main__":
    main()