from flask import Flask, render_template, request, redirect, session, url_for
import json, datetime, os

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

#  JSON HELPERS 

def load_json(file):
    with open(file, "r") as f:
        return json.load(f)

def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

# File paths
USER_FILE = "data/users.json"
HABIT_FILE = "data/habits.json"
ENTRY_FILE = "data/entries.json"


# PRODUCTIVITY FUNCTION 

def calculate_productivity(habit_id):
    entries = load_json(ENTRY_FILE)

    today = datetime.date.today()
    last_week = today - datetime.timedelta(days=7)

    recent_entries = [
        e for e in entries
        if e["habit_id"] == habit_id
        and datetime.date.fromisoformat(e["date"]) >= last_week
    ]

    unique_days = set(e["date"] for e in recent_entries)
    done_days = len(unique_days)

    return int((done_days / 7) * 100)


# USER REGISTRATION 

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        users = load_json(USER_FILE)

        username = request.form["username"]
        password = request.form["password"]

        # Check duplicate username
        for u in users:
            if u["username"] == username:
                return "Username already exists."

        new_user = {
            "id": len(users) + 1,
            "username": username,
            "password": password
        }

        users.append(new_user)
        save_json(USER_FILE, users)

        return redirect(url_for("login"))

    return render_template("register.html")


# LOGIN 

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        users = load_json(USER_FILE)

        username = request.form["username"]
        password = request.form["password"]

        for u in users:
            if u["username"] == username and u["password"] == password:
                session["user_id"] = u["id"]
                session["username"] = username
                return redirect(url_for("dashboard"))

        return "Invalid username or password."

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


#  DASHBOARD 

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    habits = load_json(HABIT_FILE)
    my_habits = [h for h in habits if h["user_id"] == session["user_id"]]

    return render_template(
        "dashboard.html",
        habits=my_habits,
        calculate_productivity=calculate_productivity
    )


# HABITS 

@app.route("/habits")
def habits():
    if "user_id" not in session:
        return redirect(url_for("login"))

    habits = load_json(HABIT_FILE)
    my_habits = [h for h in habits if h["user_id"] == session["user_id"]]

    return render_template("habits.html", habits=my_habits)


@app.route("/habit/add", methods=["GET", "POST"])
def add_habit():
    if request.method == "POST":
        habits = load_json(HABIT_FILE)

        name = request.form.get("name")
        category = request.form.get("category")
        reminder_time = request.form.get("reminder_time")

        new_habit = {
            "id": len(habits) + 1,
            "user_id": session["user_id"],
            "name": name,
            "category": category,
            "reminder": reminder_time
        }

        habits.append(new_habit)
        save_json(HABIT_FILE, habits)

        return redirect(url_for("habits"))

    return render_template("habit_form.html")


#  HABIT ENTRIES 

@app.route("/habit/<int:habit_id>/entries")
def habit_entries(habit_id):
    habits = load_json(HABIT_FILE)
    entries = load_json(ENTRY_FILE)

    habit = next(h for h in habits if h["id"] == habit_id)
    habit_entries = [e for e in entries if e["habit_id"] == habit_id]

    return render_template("entries.html", habit=habit, entries=habit_entries)


@app.route("/habit/<int:habit_id>/entry/add", methods=["POST"])
def add_entry(habit_id):
    entries = load_json(ENTRY_FILE)

    entry = {
        "id": len(entries) + 1,
        "habit_id": habit_id,
        "quantity": request.form.get("quantity"),
        "notes": request.form.get("notes"),
        "date": str(datetime.date.today())
    }

    entries.append(entry)
    save_json(ENTRY_FILE, entries)

    return redirect(url_for("habit_entries", habit_id=habit_id))


# EDIT ENTRY 

@app.route("/entry/<int:entry_id>/edit", methods=["GET", "POST"])
def edit_entry(entry_id):
    entries = load_json(ENTRY_FILE)
    entry = next(e for e in entries if e["id"] == entry_id)

    if request.method == "POST":
        entry["quantity"] = request.form["quantity"]
        entry["notes"] = request.form["notes"]

        save_json(ENTRY_FILE, entries)

        return redirect(url_for("habit_entries", habit_id=entry["habit_id"]))

    return render_template("entry_edit.html", entry=entry)


# DELETE ENTRY 

@app.route("/entry/<int:entry_id>/delete")
def delete_entry(entry_id):
    entries = load_json(ENTRY_FILE)

    entry = next(e for e in entries if e["id"] == entry_id)
    habit_id = entry["habit_id"]

    updated_entries = [e for e in entries if e["id"] != entry_id]
    save_json(ENTRY_FILE, updated_entries)

    return redirect(url_for("habit_entries", habit_id=habit_id))

if __name__ == "__main__":
    app.run(debug=True)