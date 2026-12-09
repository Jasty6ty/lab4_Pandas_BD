import time
import tracemalloc
import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "sqlite:///lab.db"
TABLE_NAME = "employees"


def test_exmp(engine, target_rows: int = 100_000) -> None:
    with engine.connect() as conn:
        current_count = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME};")).scalar()

    if current_count >= target_rows:
        return

    departments = ["IT", "HR", "Finance", "Sales", "Marketing"]
    rows = []
    start_id = (current_count or 0) + 1
    for i in range(target_rows - (current_count or 0)):
        idx = start_id + i
        rows.append(
            {
                "id": idx,
                "name": f"Сотрудник_{idx}",
                "department": departments[idx % len(departments)],
                "salary": 60_000 + (idx % 10) * 15_000,
                "hire_date": "2022-01-15",
            }
        )

    df_seed = pd.DataFrame(rows)
    df_seed.to_sql(TABLE_NAME, con=engine, if_exists="append", index=False)


def filter_in_pandas(engine, dept: str, min_salary: int) -> pd.DataFrame:
    df_all = pd.read_sql_query(text(f"SELECT * FROM {TABLE_NAME};"), con=engine)
    filtered = df_all[(df_all["department"] == dept) & (df_all["salary"] >= min_salary)]
    return filtered


def filter_in_sql(engine, dept: str, min_salary: int) -> pd.DataFrame:
    stmt = text(
        f"""
        SELECT id, name, department, salary, hire_date
        FROM {TABLE_NAME}
        WHERE department = :dept AND salary >= :min_salary;
        """
    ).bindparams(dept=dept, min_salary=min_salary)

    with engine.connect() as conn:
        return pd.read_sql_query(stmt, con=conn)


def time_res(func, *args) -> tuple[pd.DataFrame, float, float]:
    tracemalloc.start()
    start_time = time.perf_counter()

    result = func(*args)

    elapsed = time.perf_counter() - start_time
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_mb = peak_bytes / (1024 * 1024)
    return result, elapsed, peak_mb


def main() -> None:
    engine = create_engine(DB_URL)

    test_exmp(engine, target_rows=100_000)
    target_dept = "IT"
    target_min_salary = 120_000


    df_pandas, time_pd, mem_pd = time_res(
        filter_in_pandas, engine, target_dept, target_min_salary
    )
    df_sql, time_sql, mem_sql = time_res(
        filter_in_sql, engine, target_dept, target_min_salary
    )

    print(f"Строк найдено (pandas): {len(df_pandas)} | Строк найдено (SQL): {len(df_sql)}\n")
    print(f"Подход 1 (вся таблица, фильтр в pandas): время = {time_pd:.4f} с, пик памяти = {mem_pd:.2f} МБ")
    print(f"Подход 2 (фильтр в SQL)  : время = {time_sql:.4f} с, пик памяти = {mem_sql:.2f} МБ")

    print("\nПервые 5 строк результата (SQL):")
    print(df_sql.head())

    engine.dispose()


if __name__ == "__main__":
    main()