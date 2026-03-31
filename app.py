from flask import Flask, request, jsonify, render_template_string, redirect
import os
import sqlite3

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
DB = 'students.db'


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll TEXT NOT NULL UNIQUE,
            class_name TEXT,
            phone TEXT,
            photo TEXT
        )
    ''')
    conn.commit()
    conn.close()


HTML = """
<!doctype html>
<html>
<head>
    <title>Student Mobile App</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: Arial, sans-serif; background:#f4f4f5; margin:0; padding:20px; }
        .phone { max-width: 420px; margin: 20px auto; background:white; border-radius:24px; box-shadow:0 10px 30px rgba(0,0,0,0.08); padding:20px; }
        h1 { font-size: 24px; margin-bottom: 16px; }
        input { padding: 12px; margin: 6px 0; width: 100%; box-sizing:border-box; border:1px solid #ddd; border-radius:12px; }
        button { padding: 12px; width:100%; border:none; border-radius:12px; background:black; color:white; margin-top:8px; }
        .card { border:1px solid #eee; border-radius:16px; padding:12px; margin-top:12px; background:#fafafa; }
        .label { font-size:12px; color:#666; }
    </style>
</head>
<body>
    <div class="phone">
        <h1>Student Details Portal</h1>

        <form method="get" action="/">
            <input name="q" placeholder="Search by name or roll" value="{{ query }}">
            <button type="submit">Search</button>
        </form>

        <form method="post" action="/add" enctype="multipart/form-data">
            <input name="name" placeholder="Student Name" required>
            <input name="roll" placeholder="Roll Number" required>
            <input name="class_name" placeholder="Class">
            <input name="phone" placeholder="Phone">
            <input type="file" name="photo" accept="image/*">
            <button type="submit">Add Student</button>
        </form>

        {% for s in students %}
        <div class="card">
            {% if s[5] %}<img src="/{{ s[5] }}" style="width:100%;max-height:180px;object-fit:cover;border-radius:12px;margin-bottom:10px;">{% endif %}
            <div><span class="label">Name:</span> {{ s[1] }}</div>
            <div><span class="label">Roll:</span> {{ s[2] }}</div>
            <div><span class="label">Class:</span> {{ s[3] }}</div>
            <div><span class="label">Phone:</span> {{ s[4] }}</div>
            <form method="post" action="/delete/{{ s[0] }}">
                <button type="submit">Delete Student</button>
            </form>
        </div>
        {% endfor %}
    </div>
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
    photo = request.files.get('photo')
    photo_path = ''
    if photo and photo.filename:
        filename = photo.filename
        photo_path = os.path.join(UPLOAD_FOLDER, filename)
        photo.save(photo_path)
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    try:
        cur.execute(
            'INSERT INTO students (name, roll, class_name, phone, photo) VALUES (?, ?, ?, ?, ?)',
            (
                request.form['name'],
                request.form['roll'],
                request.form.get('class_name', ''),
                request.form.get('phone', ''),
                photo_path
            )
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return '<h3 style="font-family:Arial;padding:20px;">❌ Roll number already exists. Please use a unique roll number. <a href="/">Go back</a></h3>'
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


@app.route('/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('DELETE FROM students WHERE id = ?', (student_id,))
    conn.commit()
    conn.close()
    return redirect('/')


if __name__ == '__main__':
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
