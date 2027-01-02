from flask import Flask, render_template, request, session, redirect
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import secrets

# DATABSE------------


def init_db():
    conn = sqlite3.connect("huddle.db")
    conn.execute("""

    CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL, 
    password TEXT NOT NULL
    
    )
    """)

    conn.execute("""

    CREATE TABLE IF NOT EXISTS huddles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, 
        code TEXT UNIQUE NOT NULL
        )
    """)

    conn.execute("""
    
    CREATE TABLE IF NOT EXISTS members(
        huddle_id INTEGER NOT NULL,
        username TEXT NOT NULL, 
        UNIQUE(huddle_id,username)
        )
    """)

    conn.commit()
    conn.close()

# ---------------------------------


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
            return redirect("/Dashboard")

        return "Incorrect username or password"

    return render_template("login.html")


@app.route("/Dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    return render_template("Dashboard.html", username=session["username"])


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/huddlecreate", methods=["GET", "POST"])
def CreateHuddle():

    if "username" not in session:
        return redirect("/login")

    if request.method == "POST":
        Huddlename = request.form["Huddlename"]
        Huddlename = Huddlename.strip()

        if not Huddlename:
            return "Group name can't be empty!"

        InviteCode = secrets.token_hex(3)

        conn = sqlite3.connect("huddle.db")

        cursor = conn.execute(
            "INSERT INTO Huddles (name,code) VALUES(?,?)", (Huddlename, InviteCode))

        huddle_id = cursor.lastrowid
        conn.execute("INSERT INTO members (huddle_id, username) VALUES(?, ?)",
                     (huddle_id, session["username"]))
        conn.commit()
        conn.close()

        return "Huddle created! <br>Invite code : " + InviteCode
    return render_template("huddlecreate.html")


if __name__ == "__main__":
    init_db()
    print(app.url_map)
    app.run(debug=True)
