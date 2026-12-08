"""Smart Attendance Tracker (CSE101). Run: python app.py"""
import csv, json, os, random
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "attendance.csv")
FIELDS = ("date", "roll", "name", "subject", "status")   # tuple
SUBJECTS = ("Python", "Maths", "Electronics")
STATUSES = {"P", "A"}                                    # set


class InvalidRollNumberError(Exception):
    """Raised when a roll number is not registered."""


class Person:
    def __init__(self, name):
        self._name = name                                # encapsulation

    @property
    def name(self):
        return self._name

    def describe(self):
        return self._name


class Student(Person):                                   # inheritance
    def __init__(self, roll, name):
        super().__init__(name)
        self._roll = roll

    @property
    def roll(self):
        return self._roll

    def describe(self):                                  # polymorphism
        return f"{self._roll} - {self._name}"


class Course:
    def __init__(self, title):
        self._title = title

    def record(self, day, student, status):
        return dict(zip(FIELDS, (day, student.roll, student.name, self._title, status)))


NAMES = ["Aarav", "Diya", "Kabir", "Isha", "Rohan", "Meera", "Arjun", "Sara"]
STUDENTS = {101 + i: Student(101 + i, n) for i, n in enumerate(NAMES)}  # dict


def find_student(roll_text):
    try:
        return STUDENTS[int(roll_text)]                  # type casting
    except (ValueError, TypeError, KeyError):
        raise InvalidRollNumberError(f"Roll number {roll_text} is not registered")


def read_rows():                                         # generator
    with open(DATA, newline="") as f:
        yield from csv.DictReader(f)


def write_rows(rows):
    with open(DATA, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def make_sample_data():
    random.seed(7)
    rows = []
    for d in range(10):
        day = str(date.today() - timedelta(days=10 - d))
        for s in STUDENTS.values():
            for title in SUBJECTS:
                chance = 0.6 if s.roll in (103, 107) else 0.88
                status = "P" if random.random() < chance else "A"
                rows.append(Course(title).record(day, s, status))
    rows.append(dict(rows[0]))                           # duplicate, to show cleaning
    rows.append({**rows[1], "subject": "Maths", "status": ""})  # missing value
    write_rows(rows)


def mark(day, roll, subject, status):
    student = find_student(roll)
    day = str(date.fromisoformat(day))                   # validates the date
    if subject not in SUBJECTS or status not in STATUSES:
        raise ValueError("Choose a valid subject and status")
    new = Course(subject).record(day, student, status)
    key = lambda r: (r["date"], str(r["roll"]), r["subject"])
    rows = [r for r in read_rows() if key(r) != key(new)]  # no duplicates
    write_rows(rows + [new])
    return f"Saved: {student.describe()}, {subject}, {status}"


def total(values):                                       # recursion
    return 0 if not values else values[0] + total(values[1:])


def clean_data():
    df = pd.read_csv(DATA)
    df = df.dropna().drop_duplicates(["date", "roll", "subject"], keep="last")
    return df.assign(present=(df["status"] == "P").astype(int))


def analyze():
    df = clean_data()
    per_student = df.groupby(["roll", "name"])["present"].mean() * 100
    summary = [{"roll": int(r), "name": n, "percent": round(float(p), 1)}
               for (r, n), p in per_student.items()]
    summary.sort(key=lambda s: s["percent"])             # lambda sort key
    values = np.array([s["percent"] for s in summary])
    by_subject = df.groupby("subject")["present"].mean() * 100
    return {
        "students": summary,
        "defaulters": [s for s in summary if s["percent"] < 75],
        "mean": round(float(np.mean(values)), 1),
        "median": round(float(np.median(values)), 1),
        "std": round(float(np.std(values)), 1),
        "classes": total(df["present"].groupby(df["date"]).sum().tolist()),
        "best": by_subject.idxmax(),
        "worst": by_subject.idxmin(),
    }


def make_charts():
    df = clean_data()
    plots = {
        "subject": ("Attendance % by subject", "bar", df.groupby("subject")["present"].mean() * 100),
        "trend": ("Day-wise attendance %", "line", df.groupby("date")["present"].mean() * 100),
        "students": ("Attendance % by student", "barh", df.groupby("name")["present"].mean() * 100),
    }
    for filename, (title, kind, series) in plots.items():
        plt.figure(figsize=(7, 4))
        series.plot(kind=kind, title=title, color="#2f5d50")
        plt.xlabel("")
        plt.ylabel("")
        plt.tight_layout()
        plt.savefig(os.path.join(BASE, f"{filename}.png"))
        plt.close()


def write_insights():
    r = analyze()
    names = ", ".join(s["name"] for s in r["defaulters"]) or "none"
    text = (f"Class average: {r['mean']}%\nMedian: {r['median']}%\n"
            f"Standard deviation: {r['std']}\nBest subject: {r['best']}\n"
            f"Weakest subject: {r['worst']}\nBelow 75%: {names}\n")
    with open(os.path.join(BASE, "insights.txt"), "w") as f:
        f.write(text)
    return text


class Handler(BaseHTTPRequestHandler):
    FILES = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
             "/script.js": ("script.js", "text/javascript"),
             **{f"/{n}.png": (f"{n}.png", "image/png") for n in ("subject", "trend", "students")}}

    def send(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else json.dumps(body).encode())

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/report":
            make_charts()
            write_insights()
            report = analyze()
            report["roster"] = [{"roll": s.roll, "name": s.name} for s in STUDENTS.values()]
            report["subjects"] = SUBJECTS
            self.send(200, report)
        elif path in self.FILES:
            name, kind = self.FILES[path]
            with open(os.path.join(BASE, name), "rb") as f:
                self.send(200, f.read(), kind)
        else:
            self.send(404, {"message": "Not found"})

    def do_POST(self):
        if self.path != "/api/mark":
            return self.send(404, {"message": "Not found"})
        try:
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.send(200, {"message": mark(d["date"], d["roll"], d["subject"], d["status"])})
        except (InvalidRollNumberError, ValueError, KeyError, TypeError) as e:
            self.send(400, {"message": str(e)})


def main():
    if not os.path.exists(DATA):
        make_sample_data()
    while True:
        print("\n1. Start website\n2. Show insights\n3. Search student\n4. Exit")
        choice = input("Choice: ").strip()
        if choice == "1":
            print("Open http://127.0.0.1:8000  (Ctrl+C returns to menu)")
            try:
                with HTTPServer(("127.0.0.1", 8000), Handler) as server:
                    server.serve_forever()
            except KeyboardInterrupt:
                continue
        elif choice == "2":
            print(write_insights())
        elif choice == "3":
            try:
                student = find_student(input("Roll number: "))
                row = next(s for s in analyze()["students"] if s["roll"] == student.roll)
                print(f"{student.describe()}: {row['percent']}%")
            except InvalidRollNumberError as e:
                print(e)
        elif choice == "4":
            break
        else:
            print("Enter 1, 2, 3 or 4")


if __name__ == "__main__":
    main()
