from flask import Flask, request, jsonify, render_template_string, redirect
import sqlite3

app = Flask(__name__)
DB = 'students.db'


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll TEXT NOT NULL,
            class_name TEXT,
            phone TEXT
        )
    ''')
    conn.commit()
    conn.close()


HTML = """
<!doctype html>
<html>
<head>
    <title>Student Web App</title>
    <style>
        body { font-family: Arial; max-width: 900px; margin: 40px auto; }
        input { padding: 10px; margin: 5px; width: 200px; }
        button { padding: 10px 16px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 10px; }
    </style>
</head>
<body>
    <h1>Student Details Portal</h1>
    <form method="get" action="/">
        <input name="q" placeholder="Search by name or roll" value="{{ query }}">
        <button type="submit">Search</button>
    </form>
    <form method="post" action="/add">
        <input name="name" placeholder="Student Name" required>
        <input name="roll" placeholder="Roll Number" required>
        <input name="class_name" placeholder="Class">
        <input name="phone" placeholder="Phone">
        <button type="submit">Add Student</button>
    </form>

    <table>
        <tr><th>Name</th><th>Roll</th><th>Class</th><th>Phone</th></tr>
        {% for s in students %}
        <tr>
            <td>{{ s[1] }}</td>
            <td>{{ s[2] }}</td>
            <td>{{ s[3] }}</td>
            <td>{{ s[4] }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""


@app.route('/')
def home():
    query = request.args.get('q', '').strip()
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    if query:
        cur.execute(
            'SELECT * FROM students WHERE name LIKE ? OR roll LIKE ? ORDER BY id DESC',
            (f'%{query}%', f'%{query}%')
        )
    else:
        cur.execute('SELECT * FROM students ORDER BY id DESC')
    students = cur.fetchall()
    conn.close()
    return render_template_string(HTML, students=students, query=query)


@app.route('/add', methods=['POST'])
def add_student():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO students (name, roll, class_name, phone) VALUES (?, ?, ?, ?)',
        (
            request.form['name'],
            request.form['roll'],
            request.form.get('class_name', ''),
            request.form.get('phone', '')
        )
    )
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/api/students')
def api_students():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('SELECT * FROM students ORDER BY id DESC')
    rows = cur.fetchall()
    conn.close()
    return jsonify(rows)


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
