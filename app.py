import os
# pyrefly: ignore [missing-import]
from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import database

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'edu_manager_super_secure_secret_key_998877')

# Initialize DB on startup
database.init_db()

# --- Auth Middleware ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/splash')
def splash():
    return render_template('splash.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = database.verify_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            # We can use flash messages if the template supports it
            return render_template('login.html', error="Invalid username or password")
            
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if database.create_user(username, password):
            return redirect(url_for('login'))
        else:
            return render_template('signup.html', error="Username already exists")
            
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    metrics = database.get_dashboard_metrics()
    return render_template('dashboard.html', metrics=metrics)

@app.route('/student_registration', methods=['GET', 'POST'])
@login_required
def student_registration():
    if request.method == 'POST':
        # Fallback to dummy data if form doesn't have proper names
        student_data = {
            'first_name': request.form.get('first_name', 'Yasir'),
            'last_name': request.form.get('last_name', 'Ahamad'),
            'dob': request.form.get('dob', '2008-05-14'),
            'gender': request.form.get('gender', 'Male'),
            'email': request.form.get('email', 'yasir@example.com'),
            'phone': request.form.get('phone', '+1 555-0000'),
            'grade': request.form.get('grade', '10'),
            'enrollment_date': '2024-05-23'
        }
        database.add_student(student_data)
        return redirect(url_for('search'))
        
    return render_template('student_registration.html')

@app.route('/student_details')
@login_required
def student_details():
    return render_template('student_details.html')

@app.route('/attendance')
@login_required
def attendance():
    return render_template('attendance.html')

@app.route('/marks')
@login_required
def marks():
    return render_template('marks.html')

@app.route('/grades')
@login_required
def grades():
    return render_template('grades.html')

@app.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@app.route('/search')
@login_required
def search():
    students = database.get_all_students()
    return render_template('search.html', students=students)

@app.route('/backup')
@login_required
def backup():
    return render_template('backup.html')

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')


if __name__ == '__main__':
    import threading
    import webbrowser
    import time

    print("\n" + "="*60)
    print("  EduManager v2 (Desktop Application)")
    print("  Initializing...")
    print("="*60)

    PORT = 5000
    URL = f"http://127.0.0.1:{PORT}"

    # Start Flask in a background thread (non-blocking)
    flask_thread = threading.Thread(
        target=lambda: app.run(port=PORT, debug=False, use_reloader=False),
        daemon=True
    )
    flask_thread.start()

    # Give Flask a moment to start up
    time.sleep(1.5)

    try:
        import webview
        print("  Launching native desktop window...")
        window = webview.create_window(
            'EduManager - Student Management System',
            URL,
            width=1280,
            height=800,
            min_size=(800, 600)
        )
        webview.start()
        print("  Application closed.")
    except Exception as e:
        print(f"  Desktop window unavailable ({e})")
        print(f"  Falling back to browser at {URL}")
        webbrowser.open(URL)
        # Keep the Flask thread alive
        flask_thread.join()
