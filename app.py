from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "mysecretkey"
def init_db():
    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY 
AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        course TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    date TEXT NOT NULL,
    status TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=students
    )


@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        course = request.form["course"]

        conn = sqlite3.connect("students.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO students(name, age, course) VALUES (?, ?, ?)",
            (name, age, course)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add_student.html")


@app.route("/delete/<int:id>")
def delete_student(id):

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        course = request.form["course"]

        cur.execute(
            """
            UPDATE students
            SET name=?, age=?, course=?
            WHERE id=?
            """,
            (name, age, course, id)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    cur.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )

    student = cur.fetchone()

    conn.close()

    return render_template(
        "edit_student.html",
        student=student
    )

@app.route("/search", methods=["GET", "POST"])
def search():

    students = []

    if request.method == "POST":
        keyword = request.form["keyword"]

        conn = sqlite3.connect("students.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM students WHERE name LIKE ?",
            ('%' + keyword + '%',)
        )

        students = cur.fetchall()
        conn.close()

    return render_template(
        "search.html",
        students=students
    )

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["user"] = username
            return redirect("/")

        return "Invalid Username or Password"

    return render_template("login.html")

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")

@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM students")
    total = cur.fetchone()[0]

    conn.close()

    return f"Total Students: {total}"

@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    if request.method == "POST":

        student_name = request.form["student_name"]
        date = request.form["date"]
        status = request.form["status"]

        cur.execute(
            """
            INSERT INTO attendance
            (student_name, date, status)
            VALUES (?, ?, ?)
            """,
            (student_name, date, status)
        )

        conn.commit()

    cur.execute("SELECT * FROM attendance")
    records = cur.fetchall()

    conn.close()

    return render_template(
        "attendance.html",
        records=records
    )

if __name__ == "__main__":
    app.run(debug=True)