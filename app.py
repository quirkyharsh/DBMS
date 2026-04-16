from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def init_db():
    # Connects to SQLite (creates the file student.db if it doesn't exist)
    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()
    # Create the students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            course TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    # Connect to the database and fetch records
    conn = sqlite3.connect('student.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Check if a search ID was provided
    search_id = request.args.get('search_id')
    
    if search_id:
        cursor.execute("SELECT * FROM students WHERE id = ?", (search_id,))
    else:
        cursor.execute("SELECT * FROM students")
        
    students = cursor.fetchall()
    conn.close()
    
    return render_template('index.html', students=students)

@app.route('/add', methods=['POST'])
def add():
    # Get form data
    student_id = request.form.get('id')
    name = request.form.get('name')
    age = request.form.get('age')
    course = request.form.get('course')
    
    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()
    
    # Insert new student, ignore if ID already exists (for simplicity)
    try:
        cursor.execute("INSERT INTO students (id, name, age, course) VALUES (?, ?, ?, ?)", 
                       (student_id, name, age, course))
        conn.commit()
    except sqlite3.IntegrityError:
        pass # To keep it simple, we ignore duplicate primary key errors
    finally:
        conn.close()
        
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    # Delete student by ID
    conn = sqlite3.connect('student.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000)
