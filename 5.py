import time
import tracemalloc
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///lab5.db")

n = 2_000_000
df = pd.DataFrame({
    "id": np.arange(1, n + 1),
    "category": np.random.choice(["A", "B", "C", "D"], size=n),
    "amount": np.random.randint(10, 1000, size=n),
})

df.to_sql("events", engine, if_exists="replace", index=False)
del df

#чтение через pd.read_sql
tracemalloc.start()
t0 = time.perf_counter()
df_full = pd.read_sql("SELECT * FROM events", engine)
t_full = time.perf_counter() - t0
_, mem_full = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(f"Чтение целиком: {t_full:.2f} с, пик памяти: {mem_full / 1024**2:.1f} МБ")
del df_full

#чтение по частям
tracemalloc.start()
t0 = time.perf_counter()
parts = []
for chunk in pd.read_sql("SELECT category, amount FROM events", engine, chunksize=100_000):
    parts.append(chunk.groupby("category", as_index=False)["amount"].sum())

agg_chunks = pd.concat(parts).groupby("category", as_index=False)["amount"].sum()
t_chunks = time.perf_counter() - t0
_, mem_chunks = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(f"Чтение частями: {t_chunks:.2f} с, пик памяти: {mem_chunks / 1024**2:.1f} МБ")

#sql
agg_sql = pd.read_sql(
    text("SELECT category, SUM(amount) AS amount FROM events GROUP BY category"),
    engine,
)

print("\nПо чанкам:\n", agg_chunks)
print("\nВ SQL:\n", agg_sql)

engine.dispose()