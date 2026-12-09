from datetime import date, datetime
import sqlite3

SQL_SCRIPT = """
CREATE TABLE School (
School_Id INTEGER NOT NULL PRIMARY KEY,
School_Name TEXT NOT NULL,
Place_Count INTEGER NOT NULL);

INSERT INTO School (School_Id, School_Name, Place_Count)
VALUES
('1', 'Протон', 200),
('2', 'Преспектива', 300),
('3', 'Спектр', 400),
('4', 'Содружество', 500);

CREATE TABLE Teacher (
Teacher_Id INTEGER NOT NULL PRIMARY KEY,
Teacher_Name TEXT NOT NULL,
School_Id INTEGER NOT NULL,
Joining_Date TEXT NOT NULL,
Speciality TEXT NOT NULL,
Salary INTEGER NOT NULL,
Experience INTEGER);

INSERT INTO Teacher (Teacher_Id, Teacher_Name, School_Id, Joining_Date, Speciality, Salary, Experience)
VALUES
('101', 'Галина', '1', '2021-2-10', 'Физик', '40000', NULL),
('102', 'Мария', '1', '2018-07-23', 'Химик', '20000', NULL),
('103', 'Ольга', '2', '2022-05-19', 'Информатик', '25000', NULL),
('104', 'Полина', '2', '2017-12-28', 'Физик', '28000', NULL),
('105', 'Лидия', '3', '2015-06-04', 'Информатик', '42000', NULL),
('106', 'Анастасия', '3', '2019-09-11', 'Трудовик', '30000', NULL),
('107', 'Ирина', '4', '2020-08-21', 'Информатик', '32000', NULL),
('108', 'Виктория', '4', '2017-10-17', 'Географ', '30000', NULL);
"""

def calculater_exp(joining_date_str: str, today: date | None = None) -> int:
    if today is None:
        today = date.today()
    joined = datetime.strptime(joining_date_str.strip(), "%Y-%m-%d").date()
    years = today.year - joined.year
    if (today.month, today.day) < (joined.month, joined.day):
        years -= 1
    return max(0, years)

def main() -> None:
    conn = sqlite3.connect('test.db')
    cur = conn.cursor()

    cur.executescript(SQL_SCRIPT)
    conn.commit()

    version = cur.execute("SELECT sqlite_version();").fetchone()[0]
    print(f'SQLite version: {version}')

    teachers_opt = cur.execute("SELECT Teacher_Id, Joining_Date FROM Teacher ;").fetchall()
    for teacher_Id, joining in teachers_opt:
        exp_year = calculater_exp(joining)
        cur.execute(
            "UPDATE Teacher SET Experience = ? WHERE Teacher_Id = ?",
            (exp_year, teacher_Id),
        )
    conn.commit()

    print("1.4А Данные по школе")
    schools = cur.execute(
        "SELECT School_Id, School_Name, Place_Count FROM School ORDER BY School_Id;"
    ).fetchall()
    for school_Id, school_Name, Place_Count in schools:
        print(f"ID школы: {school_Id}")
        print(f"Название школы: {school_Name}")
        print(f"Количество мест: {Place_Count}")

    print("\nДанные по учителю")
    teachers = cur.execute(
        """
        SELECT Teacher_Id, Teacher_Name, School_Id, Joining_Date, Speciality, Salary, Experience
        FROM Teacher
        ORDER BY Teacher_Id;
        """
    ).fetchall()
    for t_id, t_name, s_id, j_date, spec, salary, exp in teachers:
        print(f"ID Учителя: {t_id}")
        print(f"Имя учителя: {t_name}")
        print(f"ID школы: {s_id}")
        print(f"Дата начала работы: {j_date}")
        print(f"Специализация: {spec}")
        print(f"Зарплата: {salary}")
        print(f"Опыт работы: {exp}")

    print("\n1.4Б")
    teachers_school = cur.execute(
        """
        SELECT
            t.Teacher_Id,
            t.Teacher_Name,
            t.School_Id,
            s.School_Name,
            t.Joining_Date,
            t.Speciality,
            t.Salary,
            t.Experience
        FROM Teacher t
        JOIN School s ON t.School_Id = s.School_Id
        ORDER BY t.Teacher_Id;
        """
    ).fetchall()
    for t_id, t_name, s_id, s_name, j_date, spec, salary, exp in teachers_school:
        print(f"ID Учителя: {t_id}")
        print(f"Имя учителя: {t_name}")
        print(f"ID школы: {s_id}")
        print(f"Название школы: {s_name}")
        print(f"Дата начала работы: {j_date}")
        print(f"Специализация: {spec}")
        print(f"Зарплата: {salary}")
        print(f"Опыт работы: {exp}")

    conn.close()

if __name__ == '__main__':
    main()