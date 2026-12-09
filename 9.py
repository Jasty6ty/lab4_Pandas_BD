from datetime import date
import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "sqlite:///lab.db"
SOURCE_TABLE = "employees"
TARGET_TABLE = "employees_enriched"


def main() -> None:
    engine = create_engine(DB_URL)

    min_salary = 80_000
    max_id = 4
    extract_query = text(
        f"""
        SELECT id, name, department, salary, hire_date
        FROM {SOURCE_TABLE}
        WHERE salary >= :min_salary AND id <= :max_id
        ORDER BY id
        """
    ).bindparams(min_salary=min_salary, max_id=max_id)

    with engine.connect() as conn:
        df = pd.read_sql_query(extract_query, con=conn)

    print("9.1 Extract (отфильтрованные данные из SQLite):")
    print(df, "\n")

    df["salary_category"] = pd.cut(
        df["salary"],
        bins=[-float("inf"), 99_999, 129_999, float("inf")],
        labels=["junior/mid", "senior", "lead"],
    ).astype(str)

    today = date.today()
    hire_dates = pd.to_datetime(df["hire_date"])
    df["tenure_years"] = (
        today.year
        - hire_dates.dt.year
        - (
            (today.month < hire_dates.dt.month)
            | ((today.month == hire_dates.dt.month) & (today.day < hire_dates.dt.day))
        ).astype(int)
    ).clip(lower=0)

    print("9.2 Transform (обогащённые данные):")
    print(df, "\n")


    df.to_sql(
        TARGET_TABLE,
        con=engine,
        if_exists="replace",
        index=False,
        method="multi",
    )

    agg_query = text(
        f"""
        SELECT
            department,
            salary_category,
            COUNT(*) AS employees_count,
            ROUND(AVG(salary), 2) AS avg_salary,
            ROUND(AVG(tenure_years), 1) AS avg_tenure_years
        FROM {TARGET_TABLE}
        GROUP BY department, salary_category
        ORDER BY department, salary_category
        """
    )

    with engine.connect() as conn:
        df_agg = pd.read_sql_query(agg_query, con=conn)

    print("9.3 Load и итоговая агрегация:")
    print(df_agg)

    engine.dispose()


if __name__ == "__main__":
    main()