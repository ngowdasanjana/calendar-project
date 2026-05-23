from flask import Flask, render_template, request, redirect, session
from datetime import datetime
import json
import calendar

app = Flask(__name__)
app.secret_key = "calendar_secret_key"

FILE_NAME = "events.json"
USER_FILE = "users.json"


# -----------------------
# Event Functions
# -----------------------

def load_events():
    try:
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_events(events):
    with open(FILE_NAME, "w") as file:
        json.dump(events, file, indent=4)


# -----------------------
# User Functions
# -----------------------

def load_users():
    try:
        with open(USER_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_users(users):
    with open(USER_FILE, "w") as file:
        json.dump(users, file, indent=4)


# -----------------------
# Login
# -----------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        users = load_users()

        if (
            username in users
            and users[username]["password"] == password
        ):

            session["user"] = username

            return redirect("/")

        error = "Invalid Username or Password"

    return render_template(
        "login.html",
        error=error
    )


# -----------------------
# Signup
# -----------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():

    error = None

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]
        question = request.form["question"]
        answer = request.form["answer"]

        users = load_users()

        if username in users:

            error = "Username already exists"

        else:

            users[username] = {
                "password": password,
                "question": question,
                "answer": answer.lower()
            }

            save_users(users)

            return redirect("/login")

    return render_template(
        "signup.html",
        error=error
    )


# -----------------------
# Forgot Password
# -----------------------

@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():

    users = load_users()

    question = None
    username = None
    error = None

    if request.method == "POST":

        action = request.form["action"]

        if action == "find":

            username = request.form["username"]

            if username in users:

                question = users[username]["question"]

            else:

                error = "User not found"

        elif action == "reset":

            username = request.form["username"]
            answer = request.form["answer"].lower()
            new_password = request.form["new_password"]

            if users[username]["answer"] == answer:

                users[username]["password"] = new_password

                save_users(users)

                return redirect("/login")

            else:

                error = "Wrong Answer"

    return render_template(
        "forgot_password.html",
        question=question,
        username=username,
        error=error
    )


# -----------------------
# Logout
# -----------------------

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")


# -----------------------
# Home
# -----------------------

@app.route("/")
def home():

    if "user" not in session:
        return redirect("/login")

    events = load_events()

    events = dict(
        sorted(
            events.items(),
            key=lambda x: x[0]
        )
    )

    total_events = sum(
        len(event_list)
        for event_list in events.values()
    )

    today = datetime.now().strftime(
        "%d %B %Y"
    )

    return render_template(
        "index.html",
        events=events,
        total_events=total_events,
        today=today
    )


# -----------------------
# Add Event
# -----------------------

@app.route("/add", methods=["GET", "POST"])
def add_event():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        date = request.form["date"]
        event = request.form["event"].strip()

        events = load_events()

        if date in events:
            events[date].append(event)
        else:
            events[date] = [event]

        save_events(events)

        return redirect("/?added=1")

    return render_template("add.html")


# -----------------------
# Search Event
# -----------------------

@app.route("/search", methods=["GET", "POST"])
def search():

    if "user" not in session:
        return redirect("/login")

    results = []

    if request.method == "POST":

        search_type = request.form["search_type"]

        events = load_events()

        if search_type == "date":

            date = request.form["date"]

            if date in events:

                for event in events[date]:

                    results.append({
                        "date": date,
                        "event": event
                    })

        elif search_type == "event":

            keyword = request.form[
                "event_name"
            ].strip().lower()

            for date, event_list in events.items():

                for event in event_list:

                    if keyword in event.lower():

                        results.append({
                            "date": date,
                            "event": event
                        })

    return render_template(
        "search.html",
        results=results
    )


# -----------------------
# Delete Event
# -----------------------

@app.route("/delete/<date>/<int:index>")
def delete_event(date, index):

    if "user" not in session:
        return redirect("/login")

    events = load_events()

    if date in events:

        if 0 <= index < len(events[date]):

            events[date].pop(index)

            if len(events[date]) == 0:
                del events[date]

            save_events(events)

    return redirect("/")


# -----------------------
# Calendar Viewer
# -----------------------

@app.route("/calendar", methods=["GET", "POST"])
def show_calendar():

    if "user" not in session:
        return redirect("/login")

    calendar_data = None
    events = load_events()

    if request.method == "POST":

        year = int(request.form["year"])
        month = int(request.form["month"])

        calendar_data = {
            "year": year,
            "month": month,
            "month_name": calendar.month_name[month],
            "weeks": calendar.monthcalendar(year, month),
            "events": events
        }

    return render_template(
        "calendar.html",
        calendar_data=calendar_data
    )


# -----------------------
# Run App
# -----------------------

if __name__ == "__main__":
    app.run(debug=True)