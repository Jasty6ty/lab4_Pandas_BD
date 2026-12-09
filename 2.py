import sqlite3
import pandas as pd

DB = "Students.db"
EXCEL_FILE = "task2.xlsx"


def main() -> None:
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    df_students = pd.read_sql_query("SELECT * FROM Students;", conn)
    print("Исходная таблица Students:")
    print(df_students, "\n")

    # Проверка от дублирования ID
    existing_ids = set(df_students["Student_id"].tolist()) if not df_students.empty else set()
    next_id = (max(existing_ids) + 1) if existing_ids else 1

    new_students = pd.DataFrame(
        [
            {"Student_id": next_id, "Student_name": "Артемий", "School_id": 1},
            {"Student_id": next_id + 1, "Student_name": "Мария", "School_id": 2},
            {"Student_id": next_id + 2, "Student_name": "Владимир", "School_id": 1},
        ]
    )

    new_students.to_sql("Students", conn, if_exists="append", index=False)
    conn.commit()

    df_students_update = pd.read_sql_query("SELECT * FROM Students;", conn)
    print("Таблица Students после добавления 3 студентов:")
    print(df_students_update, "\n")

    cur.execute("DROP TABLE IF EXISTS Cars;")
    cur.execute(
        """
        CREATE TABLE Cars (
            Car TEXT NOT NULL,
            Student_Id INTEGER NOT NULL
        );
        """
    )

    cars_data = [
        ("Toyota Camry", int(next_id)),
        ("Mazda MX-5 Miata", int(next_id + 1)),
        ("Ford Mustang", int(next_id + 2)),
    ]
    cur.executemany("INSERT INTO Cars (Car, Student_Id) VALUES (?, ?);", cars_data)
    conn.commit()

    res_df = pd.read_sql_query(
        """
        SELECT
            s.Student_name AS Student_Name,
            c.Car AS Car
        FROM Cars c
        JOIN Students s ON c.Student_Id = s.Student_id
        ORDER BY c.Student_Id;
        """,
        conn,
    )
    print("Результат:")
    print(res_df, "\n")

    res_df.to_excel(EXCEL_FILE, index=False)
    print(f"Файл {EXCEL_FILE} успешно сохранён.")

    conn.close()


if __name__ == "__main__":
    main()