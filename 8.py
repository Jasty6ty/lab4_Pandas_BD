import time
import duckdb
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

PARQUET_FILE = "task8_data.parquet"
SQLITE_DB = "task8.db"
SQLITE_URL = f"sqlite:///{SQLITE_DB}"
TABLE_NAME = "client_events"
N = 200_000


def main() -> None:
    df_source = pd.DataFrame(
        {
            "id": np.arange(1, N + 1),
            "client_id": np.random.randint(1, 20_000, size=N),
            "category": np.random.choice(["A", "B", "C", "D"], size=N),
            "amount": np.round(np.random.uniform(50.0, 5_000.0, size=N), 2),
        }
    )
    df_source.to_parquet(PARQUET_FILE, index=False)
    con_duck = duckdb.connect()

    t0 = time.perf_counter()
    df_duck = con_duck.execute(
        f"""
        SELECT
            category,
            COUNT(*) AS events_count,
            ROUND(SUM(amount), 2) AS total_amount,
            ROUND(AVG(amount), 2) AS avg_amount
        FROM read_parquet('{PARQUET_FILE}')
        GROUP BY category
        ORDER BY category
        """
    ).df()
    t_duck = time.perf_counter() - t0

    print("Результат из DuckDB по Parquet:")
    print(df_duck)
    print(f"Время (DuckDB + Parquet): {t_duck:.4f} с\n")


    engine = create_engine(SQLITE_URL)
    t0 = time.perf_counter()
    df_source.to_sql(
        TABLE_NAME,
        con=engine,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=5_000,
    )
    df_sqlite = pd.read_sql_query(
        text(
            f"""
            SELECT
                category,
                COUNT(*) AS events_count,
                ROUND(SUM(amount), 2) AS total_amount,
                ROUND(AVG(amount), 2) AS avg_amount
            FROM {TABLE_NAME}
            GROUP BY category
            ORDER BY category
            """
        ),
        con=engine,
    )
    t_sqlite = time.perf_counter() - t0
    print("Результат через цепочку pandas -> SQLite -> pandas:")
    print(df_sqlite)
    print(f"Время (pandas -> SQLite -> pandas): {t_sqlite:.4f} с")

    con_duck.close()
    engine.dispose()


if __name__ == "__main__":
    main()