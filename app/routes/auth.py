from flask import Blueprint, request, redirect, render_template, url_for, flash, session
from werkzeug.security import check_password_hash
from app.models import User 

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/',methods=['GET','POST'])
def home():
    return render_template('home.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash,password):
            session['user'] = username
            flash('Login Successful', 'success')
            return redirect(url_for('tasks.view_tasks'))
        else:
            flash('Invalid username or password', 'you fraud')
    
    return render_template('login.html')

@auth_bp.route('/logout',methods=['POST'])
def logout():
    session.pop('user', None)
    flash('Logged out', 'info')
    return redirect(url_for('auth.login'))