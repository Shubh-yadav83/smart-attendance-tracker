# Smart Attendance Tracker

CSE101 mini-project with a Python backend and a web interface.

**Name:** Shubh Yadav  
**Roll No:** 2601730163

## Features
- Mark students present or absent
- Search students by name or roll number
- Highlight students below 75% attendance
- Show charts by subject, day and student

## How to run
1. Install Python 3.
2. Download this repository (**Code** > **Download ZIP**) and unzip it.
3. Open a terminal in the project folder.
4. Install the libraries: `pip install pandas numpy matplotlib`
5. Start the program: `python app.py`
6. Type `1` and press Enter.
7. Open http://127.0.0.1:8000 in your browser.

Press `Ctrl+C` to return to the menu, then type `4` to exit.
Do not open `index.html` directly, because it needs the Python server.

## How it works
1. On first run, `app.py` creates sample records in `attendance.csv`.
2. The web page asks the Python server for the attendance report.
3. When you save attendance, JavaScript sends it to Python, which checks it and writes it to the CSV file. A repeat entry for the same date, student and subject replaces the old one.
4. Pandas cleans the data (missing values and duplicates) and groups it. NumPy calculates the mean, median and standard deviation.
5. Matplotlib draws three charts, and a summary is saved in `insights.txt`.

## Files
| File | Purpose |
| --- | --- |
| `app.py` | Backend, classes, data analysis and charts |
| `index.html` | Page structure |
| `style.css` | Page design |
| `script.js` | Connects the page to the backend |

## Menu options
1. Start website
2. Show insights
3. Search student
4. Exit
