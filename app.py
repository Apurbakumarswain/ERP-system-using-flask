from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'my_secret_key'  # can be any random string

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Apurba@123",
    database="college_erp"
)
cursor = db.cursor(dictionary=True)

@app.route('/')
def index():
    return redirect(url_for('signup'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']  # NEW
        hashed_password = generate_password_hash(password)

        try:
            cursor.execute(
                "INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)",
                (username, email, hashed_password, role)
            )
            db.commit()
            flash("Signup successful! Please login.")
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash("Username or Email already exists!")
    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if user and check_password_hash(user['password'], password):
            session['user'] = user['username']
            session['role'] = user['role']  # NEW
            flash("Logged in successfully!")

            # Redirect based on role
            if user['role'] == 'faculty':
                return redirect(url_for('home'))  # faculty home
            else:
                return redirect(url_for('student_home'))  # student home
        else:
            flash("Invalid username or password")
    return render_template('login.html')


@app.route('/student_home')
def student_home():
    if 'user' in session and session['role'] == 'student':
        return render_template(
            'student_home.html',
            student_name=session['user'],
            theory_attendance=67,
            lab_attendance=0,
            total_attendance=67
        )
    return redirect(url_for('login'))



@app.route('/home')
def home():
    if 'user' in session:
        return render_template('home.html', user=session['user'])
    else:
        return redirect(url_for('login'))
    
@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)  # Clear role too
    flash("Logged out successfully.")
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)