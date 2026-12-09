import sqlite3
import time
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

DB_NAME = "task6.db"
DB_URL = f"sqlite:///{DB_NAME}"
TABLE_DEFAULT = "t_default"
TABLE_MULTI = "t_multi"
TABLE_NATIVE = "t_native"
TABLE_MODE = "t_mode"
N = 200_000


def main() -> None:
    df = pd.DataFrame(
        {
            "id": np.arange(1, N + 1),
            "category": np.random.choice(["A", "B", "C", "D"], size=N),
            "value": np.random.randn(N),
        }
    )

    engine = create_engine(DB_URL)

    #to_sql по умолчанию
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_DEFAULT}"))

    t0 = time.perf_counter()
    df.to_sql(TABLE_DEFAULT, con=engine, if_exists="replace", index=False)
    t_default = time.perf_counter() - t0
    print(f"Способ 1 (to_sql по умолчанию): {t_default:.3f} с")

    #to_sql с method='multi' и chunksize
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_MULTI}"))

    t0 = time.perf_counter()
    df.to_sql(
        TABLE_MULTI,
        con=engine,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=5_000,
    )
    t_multi = time.perf_counter() - t0
    print(f"Способ 2 (to_sql method='multi', chunksize=5000): {t_multi:.3f} с")

    #нативный bulk-insert через executemany в sqlite3
    conn_sq = sqlite3.connect(DB_NAME)
    cur_sq = conn_sq.cursor()
    cur_sq.execute(f"DROP TABLE IF EXISTS {TABLE_NATIVE}")
    cur_sq.execute(f"CREATE TABLE {TABLE_NATIVE} (id INTEGER, category TEXT, value REAL)")
    conn_sq.commit()

    rows = list(df.itertuples(index=False, name=None))
    t0 = time.perf_counter()
    cur_sq.executemany(
        f"INSERT INTO {TABLE_NATIVE} (id, category, value) VALUES (?, ?, ?)",
        rows,
    )
    conn_sq.commit()
    t_native = time.perf_counter() - t0
    conn_sq.close()
    print(f"Способ 3 (executemany через sqlite3): {t_native:.3f} с\n")

    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {TABLE_MODE}"))

    df.to_sql(
        TABLE_MODE,
        con=engine,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=10_000,
    )

    t0 = time.perf_counter()
    df.to_sql(
        TABLE_MODE,
        con=engine,
        if_exists="append",
        index=False,
        method="multi",
        chunksize=10_000,
    )
    t_append = time.perf_counter() - t0

    t0 = time.perf_counter()
    df.to_sql(
        TABLE_MODE,
        con=engine,
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=10_000,
    )
    t_replace = time.perf_counter() - t0

    print(f"if_exists='append': {t_append:.3f} с")
    print(f"if_exists='replace': {t_replace:.3f} с\n")

    engine.dispose()


if __name__ == "__main__":
    main()