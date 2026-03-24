from flask import Blueprint, request, redirect, render_template, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import Task,User
from datetime import datetime, date

task_bp = Blueprint('tasks',__name__)

@task_bp.route('/view_tasks',methods=["GET","POST"])
def view_tasks():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    current_user = User.query.filter_by(username=session['user']).first()

    date_str = request.args.get('selected_date')

    if date_str:
        active_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    else:
        active_date = date.today()
    
    # tasks = Task.query.all()
    user_tasks = Task.query.filter_by(user_id=current_user.id, task_date = active_date).all()
    return render_template('tasks.html',tasks=user_tasks, active_date=active_date)

@task_bp.route('/add', methods=['Post'])
def add_task():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    
    current_user = User.query.filter_by(username=session['user']).first()
    title = request.form.get('title')

    # from_date_str = request.form.get('task_date')

    # if from_date_str:
    #     task_date = datetime.strptime(from_date_str, '%Y-%m-%d').date()
    # else:
    #     task_date = date.today()


    if title:
        task_date = date.today()
        new_task = Task(title=title,user_id =current_user.id, status='Pending', task_date = task_date)
        db.session.add(new_task)
        db.session.commit()
        flash('Task addded successfully', 'success')

    return redirect(url_for('tasks.view_tasks',selected_date=date.today()))

@task_bp.route('/toggle/<int:task_id>', methods=['POST'])
def toggle_status(task_id):
    task = Task.query.get(task_id)

    if task:
        if task.status == 'Pending':
            task.status = 'Working'
        elif task.status == 'Working':
            task.status = 'Done'
        elif task.status == 'Done':
            task.status = 'Done'
        else:
            task.status = 'Pending'
        
        db.session.commit()
    return redirect(url_for('tasks.view_tasks'))

@task_bp.route('/delete_task/<int:task_id>',methods=['POST'])
def delete_task(task_id):
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    task_to_delete = Task.query.get_or_404(task_id)
    try:
        db.session.delete(task_to_delete)
        db.session.commit()

        flash('Task deleted successfully','Delete')

        return redirect(url_for('tasks.view_tasks'))
    
    except Exception as e:
        db.session.rollback()
        return f"There was a problem deleting that task: {e}"

@task_bp.route('/edit/<int:task_id>',methods=['POST'])
def edit_task(task_id):
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    task_to_edit = Task.query.get_or_404(task_id)

    try:
        updated_tittled = request.form.get('New_title')

        if updated_tittled:
            task_to_edit.title = updated_tittled
        db.session.commit()

        flash('Task updated successfully','update')
        return redirect(url_for('tasks.view_tasks'))
    
    except Exception as e:
        db.session.rollback()
        return f"There was a problem updating that task: {e}"


@task_bp.route('/clear',methods=['POST'])
def clear_tasks():
    current_user = User.query.filter_by(username=session['user']).first()
    Task.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash('All tasks cleared','info')
    return redirect(url_for('tasks.view_tasks'))

@task_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Check if a user with this email or username already exists
        username_exists = User.query.filter_by(username=username).first()
        
        if username_exists:
            flash('Username already taken. Please choose another.', 'error')
            return redirect(url_for('register'))

        # Hash the password for security before saving it to the database
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

        # Create a new user object and add it to the database
        new_user = User(username=username,password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    # If it's a GET request, just show the registration page
    return render_template('register.html')
