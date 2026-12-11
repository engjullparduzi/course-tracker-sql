import sqlite3

DB_NAME = "courses.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                semester INTEGER NOT NULL CHECK(semester BETWEEN 1 AND 8),
                credits INTEGER NOT NULL CHECK(credits > 0),
                grade INTEGER NOT NULL CHECK(grade BETWEEN 6 AND 10)
            )
            """
        )


def add_course():
    code = input("\nCourse Code (e.g., CS101): ").strip().upper()
    name = input("Course Name: ").strip()
    if not code or not name:
        print("Course code and name cannot be empty.")
        return

    try:
        semester = int(input("Semester (1-8): "))
        credits = int(input("Credits (ECTS): "))
        grade = int(input("Final Grade (6-10): "))
    except ValueError:
        print("Invalid input. Semester, credits, and grade must be integers.")
        return

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO courses (code, name, semester, credits, grade)
                VALUES (?, ?, ?, ?, ?)
                """,
                (code, name, semester, credits, grade),
            )
        print(f"Course '{code}' added successfully.")
    except sqlite3.IntegrityError as err:
        print(f"Database constraint error: {err}")


def list_courses(semester_filter=None):
    with get_connection() as conn:
        if semester_filter is not None:
            rows = conn.execute(
                """
                SELECT code, name, semester, credits, grade
                FROM courses
                WHERE semester = ?
                ORDER BY code
                """,
                (semester_filter,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT code, name, semester, credits, grade
                FROM courses
                ORDER BY semester, code
                """
            ).fetchall()

    if not rows:
        print("\nNo matching courses found.")
        return

    print(f"\n{'Code':<10} {'Course Name':<30} {'Sem':<5} {'ECTS':<6} {'Grade':<6}")
    print("-" * 62)
    for code, name, semester, credits, grade in rows:
        print(f"{code:<10} {name[:29]:<30} {semester:<5} {credits:<6} {grade:<6}")


def update_grade():
    code = input("\nEnter Course Code to update grade: ").strip().upper()
    try:
        new_grade = int(input("Enter New Grade (6-10): "))
    except ValueError:
        print("Invalid grade.")
        return

    try:
        with get_connection() as conn:
            cur = conn.execute(
                "UPDATE courses SET grade = ? WHERE code = ?",
                (new_grade, code),
            )
            if cur.rowcount > 0:
                print(f"Grade updated for '{code}'.")
            else:
                print(f"Course '{code}' not found.")
    except sqlite3.IntegrityError:
        print("Grade must be between 6 and 10.")


def delete_course():
    code = input("\nEnter Course Code to delete: ").strip().upper()
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM courses WHERE code = ?", (code,))
        if cur.rowcount > 0:
            print(f"Course '{code}' deleted.")
        else:
            print(f"Course '{code}' not found.")


def show_academic_summary():
    with get_connection() as conn:
        result = conn.execute(
            """
            SELECT
                COUNT(*),
                SUM(credits),
                AVG(grade),
                SUM(credits * grade) * 1.0 / SUM(credits)
            FROM courses
            """
        ).fetchone()

    count, total_ects, simple_avg, weighted_gpa = result
    if count == 0:
        print("\nNo courses recorded yet.")
        return

    print("\n--- Academic Summary ---")
    print(f"Completed Courses:   {count}")
    print(f"Total ECTS Earned:   {total_ects}")
    print(f"Simple Average:      {simple_avg:.2f}")
    print(f"Weighted GPA (ECTS): {weighted_gpa:.2f}")


def main():
    init_db()
    while True:
        print("\n====== University Course & Grade Tracker ======")
        print("1. Add Course")
        print("2. View All Courses")
        print("3. Filter Courses by Semester")
        print("4. Update Course Grade")
        print("5. Delete Course")
        print("6. View Academic Summary (ECTS & GPA)")
        print("7. Exit")

        choice = input("Select an option: ").strip()
        if choice == "1":
            add_course()
        elif choice == "2":
            list_courses()
        elif choice == "3":
            try:
                sem = int(input("Enter Semester (1-8): "))
                list_courses(semester_filter=sem)
            except ValueError:
                print("Invalid semester number.")
        elif choice == "4":
            update_grade()
        elif choice == "5":
            delete_course()
        elif choice == "6":
            show_academic_summary()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid selection. Please choose 1-7.")


if __name__ == "__main__":
    main()
