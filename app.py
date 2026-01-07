from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename
from model.age_progression import age_progress_image
from model.matcher import match_faces


app = Flask(__name__)
app.secret_key = 'your_secret_key'


basedir = os.path.abspath(os.path.dirname(__file__))


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'db', 'users.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

with app.app_context():
    db.create_all()



@app.route('/')
def index():
    return render_template('index.html')  # login page

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        if User.query.filter_by(username=uname).first():
            return 'Username already exists'
        new_user = User(username=uname, password=pwd)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/login', methods=['POST'])
def login():
    uname = request.form['username']
    pwd = request.form['password']
    user = User.query.filter_by(username=uname, password=pwd).first()
    if user:
        session['user'] = uname
        return redirect(url_for('dashboard'))
    return 'Invalid credentials'

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')
    return render_template('dashboard.html', user=session['user'])

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user' not in session:
        return redirect('/')
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        file = request.files['image']
        if file:
            filename = secure_filename(file.filename)
            upload_folder = os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)

            child_path = os.path.join(upload_folder, filename)
            file.save(child_path)

            aged_image_path = os.path.join(upload_folder, f'aged_{filename}')
            age_progress_image(child_path, aged_image_path)

            session['aged_image'] = aged_image_path
            return redirect(url_for('webcam'))
    return render_template('upload.html')

@app.route('/webcam')
def webcam():
    if 'user' not in session:
        return redirect('/')
    return render_template('webcam.html')

@app.route('/match', methods=['POST'])
def match():
    file = request.files['webcam_image']
    if not file or 'aged_image' not in session:
        return "Missing image"

    live_path = os.path.join('static/uploads', 'live.jpg')
    file.save(live_path)

    aged_path = session['aged_image']
    confidence = match_faces(aged_path, live_path)

    return render_template('result.html', confidence=confidence)

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('aged_image', None)
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
