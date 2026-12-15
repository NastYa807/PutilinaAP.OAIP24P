from flask import Flask, render_template, request, redirect, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "change-this-key"


def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result():
    name = request.form["username"].strip()
    age_text = request.form["age"]
    direction = request.form["direction"]
    goal = request.form["goal"].strip()

    if not name:
        return render_template("index.html", error="введите имя")

    if len(goal) < 5:
        return render_template(
            "index.html",
            error="цель участия должна содержать от 5 символов"
        )

    try:
        age = int(age_text)
    except ValueError:
        return render_template(
            "index.html",
            error="возраст должен быть числом"
        )

    if age < 14 or age > 100:
        return render_template(
            "index.html",
            error="возраст должен быть от 14 до 100 лет"
        )

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        name=name,
        age=age,
        direction=direction,
        goal=goal
    )


@app.route("/applications")
def add_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM applications")
    applications_list = cursor.fetchall()

    total = len(applications_list)

    cursor.execute("SELECT AVG(age) FROM applications")
    average_age = cursor.fetchone()[0]

    if average_age is not None:
        average_age = round(average_age)
    else:
        average_age = 0

    conn.close()

    return render_template(
        "applications.html",
        applications=applications_list,
        total=total,
        average_age=average_age
    )


@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,)
    )

    application = cursor.fetchone()

    if application is None:
        conn.close()
        return "Заявка не найдена", 404

    if request.method == "POST":
        name = request.form["username"].strip()
        age_text = request.form["age"]
        direction = request.form["direction"]
        goal = request.form["goal"].strip()

        if not name:
            conn.close()
            return render_template(
                "edit.html",
                application=application,
                error="введите имя"
            )

        if len(goal) < 5:
            conn.close()
            return render_template(
                "edit.html",
                application=application,
                error="цель участия должна содержать от 5 символов"
            )

        try:
            age = int(age_text)
        except ValueError:
            conn.close()
            return render_template(
                "edit.html",
                application=application,
                error="возраст должен быть числом"
            )

        if age < 14 or age > 100:
            conn.close()
            return render_template(
                "edit.html",
                application=application,
                error="возраст должен быть от 14 до 100 лет"
            )

        cursor.execute(
            """UPDATE applications
            SET name = ?, age = ?, direction = ?, goal = ?
            WHERE id = ?""",
            (name, age, direction, goal, application_id)
        )

        conn.commit()
        conn.close()

        flash("заявка успешно обновлена)")
        return redirect("/applications")

    conn.close()

    return render_template(
        "edit.html",
        application=application
    )


@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE id = ?",
        (application_id,)
    )

    conn.commit()
    conn.close()

    flash("заявка успешно удалена)")
    return redirect("/applications")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
