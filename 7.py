import time
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "sqlite:///task7.db"
TABLE_NAME = "client"
INDEX_NAME = "idx_client_client_id"
N = 500_000


def main() -> None:
    engine = create_engine(DB_URL)

    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_NAME}"))
        conn.execute(
            text(
                f"""
                CREATE TABLE {TABLE_NAME} (
                    id INTEGER NOT NULL PRIMARY KEY,
                    client_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )
        )

    df_client = pd.DataFrame(
        {
            "id": np.arange(1, N + 1),
            "client_id": np.random.randint(1, 50_000, size=N),
            "amount": np.round(np.random.uniform(100.0, 10_000.0, size=N), 2),
            "status": np.random.choice(["paid", "pending", "cancelled"], size=N),
        }
    )

    df_client.to_sql(
        TABLE_NAME,
        con=engine,
        if_exists="append",
        index=False,
        method="multi",
        chunksize=5_000,
    )

    target_client_id = 25_000
    query = text(f"SELECT id, client_id, amount, status FROM {TABLE_NAME} WHERE client_id = :cid")

    t0 = time.perf_counter()
    with engine.connect() as conn:
        res_no_idx = pd.read_sql_query(query.bindparams(cid=target_client_id), conn)
    t_no_idx = time.perf_counter() - t0
    print(f"SELECT без индекса: {t_no_idx:.5f} с (найдено строк: {len(res_no_idx)})")


    with engine.begin() as conn:
        conn.execute(text(f"CREATE INDEX IF NOT EXISTS {INDEX_NAME} ON {TABLE_NAME} (client_id)"))

    t0 = time.perf_counter()
    with engine.connect() as conn:
        res_with_idx = pd.read_sql_query(query.bindparams(cid=target_client_id), conn)
    t_with_idx = time.perf_counter() - t0
    print(f"SELECT с индексом : {t_with_idx:.5f} с (найдено строк: {len(res_with_idx)})\n")

    engine.dispose()


if __name__ == "__main__":
    main()