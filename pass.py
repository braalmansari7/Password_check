from flask import Flask, render_template, request, redirect
import sqlite3
import re
import hashlib

app = Flask(__name__)

# -----------------------------
#   Helper Functions 
# -----------------------------
def is_strong(password):
    pwd = password.strip()
    checks = {
        "length": len(pwd) >= 8,
        "has_upper": bool(re.search(r"[A-Z]", pwd)),
        "has_lower": bool(re.search(r"[a-z]", pwd)),
        "has_digit": bool(re.search(r"[0-9]", pwd)),
       
        "has_symbol": bool(re.search(r"[^A-Za-z0-9]", pwd))
    }
    overall = all(checks.values())
    return overall, checks

def is_compromised(password):
    compromised_list = ["123456", "password", "qwerty", "admin123"]
    return password.strip() in compromised_list

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# -----------------------------
#           ROUTES
# -----------------------------
@app.route("/")
def home():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username", "")
        pwd = request.form.get("password", "")

        if user == "admin" and pwd == "admin123":
            return redirect("/admin")
        else:
            return redirect("/user")

    return render_template("login.html")

@app.route("/user", methods=["GET", "POST"])
def user_page():
    if request.method == "POST":
        password = request.form.get("password", "").strip()

        strong, checks = is_strong(password)
        compromised = is_compromised(password)

        # DEBUG 
        print("========== DEBUG ==========")
        print("Password Entered:", repr(password))
        print("Checks:", checks)
        print("Strong?:", strong)
        print("Compromised?:", compromised)
        print("===========================")

        status = ""
        msg = ""

        if not strong:
            status = "Weak"
            msg = "Your password does not meet strength requirements."
        elif compromised:
            status = "Compromised"
            msg = "This password has appeared in hacked password lists!"
        else:
            status = "Strong"
            msg = "Your password is strong and safe."

        return render_template(
            "results.html",
            status=status,
            msg=msg,
            rec=not (strong and not compromised),
            checks=checks,
            compromised=compromised,
            pwd=password
        )

    return render_template("user_dashboard.html")

@app.route("/recommendations")
def recommendations():
    recs = [
        "Use more than 12 characters.",
        "Always include uppercase, lowercase, numbers, and symbols.",
        "Avoid using names, birthdays or phone numbers.",
        "Never reuse passwords from other websites.",
        "Change your passwords every 3–6 months."
    ]
    return render_template("recommendations.html", recs=recs)

@app.route("/admin")
def admin_page():
    return render_template("admin_dashboard.html")

# -----------------------------
#           Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
