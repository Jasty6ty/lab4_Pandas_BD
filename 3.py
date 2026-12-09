import pandas as pd
from sqlalchemy import create_engine

DB_URL = "sqlite:///lab.db"
TABLE_NAME = "employees"

def main() -> None:
    engine = create_engine(DB_URL)

    df_employees = pd.DataFrame(
        [
            {"id": 1, "name": "Мария Миронова", "department": "IT", "salary": 120000, "hire_date": "2022-03-15"},
            {"id": 2, "name": "Владимир Смирнов", "department": "HR", "salary": 85000, "hire_date": "2021-07-01"},
            {"id": 3, "name": "Елена Краснова", "department": "Finance", "salary": 105000, "hire_date": "2023-01-10"},
            {"id": 4, "name": "Дмитрий Кузнецов", "department": "IT", "salary": 140000, "hire_date": "2020-11-20"},
        ]
    )

    df_employees.to_sql(TABLE_NAME, con=engine, if_exists="replace", index=False)
    df_table = pd.read_sql_table(TABLE_NAME, con=engine)
    print("Чтение через pd.read_sql_table:")
    print(df_table, "\n")

    df_table2 = pd.read_sql_query(f"SELECT * FROM {TABLE_NAME}", con=engine)
    print("Чтение через pd.read_sql_query:")
    print(df_table2, "\n")

    engine.dispose()

if __name__ == "__main__":
    main()


