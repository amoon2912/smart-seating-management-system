from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
import pandas as pd
import os

from seating_logic import generate_seating

app = Flask(__name__)
app.secret_key = "exam_secret_key"

# =========================
# Configuration
# =========================
UPLOAD_FOLDER = "uploads"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# =========================
# MongoDB Connection
# =========================
client = MongoClient("mongodb://localhost:27017/")
db = client["smart_seating_db"]
students_col = db["students"]
admins_col = db["admins"]
# =========================
# Routes
# =========================

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template("login.html")

# ---------- LOGIN ----------
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    admin = admins_col.find_one({
    "username": username,
    "password": password
    })
    if admin:
        return redirect(url_for('exam_config'))
    else:
        return "Invalid Username or Password"

@app.route('/signup', methods=['GET','POST'])
def signup():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # check if admin already exists
        existing = admins_col.find_one({"username": username})

        if existing:
            return "Admin already exists"

        admins_col.insert_one({
            "username": username,
            "password": password
        })

        return redirect(url_for('home'))

    return render_template("signup.html")

# ---------- EXAM CONFIG ----------
@app.route('/exam-config', methods=['GET', 'POST'])
def exam_config():
    if request.method == 'POST':
        session['exam_config'] = {
            "total_students": int(request.form['total_students']),
            "classrooms": int(request.form['classrooms']),
            "capacity": int(request.form['capacity'])
        }
        return redirect(url_for('upload'))

    return render_template('exam_config.html')


# ---------- UPLOAD ----------
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        file = request.files['file']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        # Clear previous student data
        students_col.delete_many({})

        # Read Excel file
        df = pd.read_excel(filepath)

        for _, row in df.iterrows():
            students_col.insert_one({
                "roll_no": row["Roll No"],
                "name": row["Name"],
                "branch": row["Branch"],
                "year": row["Year"]
            })

        return redirect(url_for('generate'))

    return render_template("upload.html")


# ---------- GENERATE SEATING ----------
@app.route('/generate')
def generate():
    students = list(students_col.find({}, {"_id": 0}))

    exam_config = session.get('exam_config')

    classrooms = exam_config["classrooms"]
    capacity = exam_config["capacity"]

    seating = generate_seating(students, classrooms, capacity)

    return render_template("seating.html", seating=seating)


# =========================
# Run Application
# =========================
if __name__ == "__main__":
    app.run(debug=True)
