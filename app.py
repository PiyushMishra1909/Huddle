from flask import Flask, render_template, request, session, redirect
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3


def init_db():
    conn = sqlite3.connect("huddle.db")
    conn.execute("""

    CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL, 
    password TEXT NOT NULL
    
    )


""")

    conn.commit()
    conn.close()


app = Flask(__name__)
app.secret_key = "Huddleisbestfr"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/Register", methods=["GET", "POST"])
def Register():
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        hashed = generate_password_hash(password)
        conn = sqlite3.connect("huddle.db")
        try:
            conn.execute(
                "INSERT INTO users(username,password) VALUES(? , ?)",
                (username, hashed)
            )
            print("REGISTER:", repr(username), len(password))
            conn.commit()
            return "Account created"

        except sqlite3.IntegrityError:
            return "Username already taken"
        finally:
            conn.close()

    return render_template("Register.html")


@app.route("/login", methods=["GET", "POST"])
def Login():
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("huddle.db")

        user = conn.execute("SELECT password FROM users WHERE username = ?",
                            (username,)).fetchone()
        print("Found user:", user is not None)
        print("LOGIN:", repr(username), len(password))
        conn.close()

        if user and check_password_hash(user[0], password):
            session["username"] = username
            return redirect("\Dashboard")

        return "Incorrect username or password"

    return render_template("login.html")


@app.route("/Dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    return "Welcome, " + session["username"]


@app.route("/logout")
def logout() : 
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    init_db()
    print(app.url_map)
    app.run(debug=True)
