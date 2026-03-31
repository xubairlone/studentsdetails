from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

students = []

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
    <h1>Student Details</h1>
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
            <td>{{ s['name'] }}</td>
            <td>{{ s['roll'] }}</td>
            <td>{{ s['class_name'] }}</td>
            <td>{{ s['phone'] }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML, students=students)

@app.route('/add', methods=['POST'])
def add_student():
    students.append({
        'name': request.form['name'],
        'roll': request.form['roll'],
        'class_name': request.form.get('class_name', ''),
        'phone': request.form.get('phone', '')
    })
    return home()

@app.route('/api/students')
def api_students():
    return jsonify(students)

if __name__ == '__main__':
    app.run(debug=True)
