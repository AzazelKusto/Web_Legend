from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import current_user, login_required, login_user, logout_user
from app import db
from app.models import User
from app.forms import RegisterForm, LoginForm
from email_validator import validate_email, EmailNotValidError


auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: # Если уже вошел, нечего тут делать
        return redirect(url_for('main.greet'))
        
    form = RegisterForm()
    if form.validate_on_submit():
        # 1. Проверяем EMAIL
        user_email = User.query.filter_by(email=form.email.data).first()
        email_user = form.email.data
        if user_email:
            flash('Этот email уже занят', 'danger')
            return redirect(url_for('auth.register'))
        
        else:
            try:
                validate_email(email_user, check_deliverability=False)
            except EmailNotValidError as error:
                flash('Некорректный email', 'danger')
                return redirect(url_for('auth.register'))
        # 2. Проверяем USERNAME (ВОТ ЭТОГО НЕ ХВАТАЛО)
        user_name = User.query.filter_by(username=form.username.data).first()
        if user_name:
            flash('Это имя пользователя уже занято', 'danger')
            return redirect(url_for('auth.register'))
            
        # 3. Создаем нового
        new_user = User(username=form.username.data, email=form.email.data)
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Регистрация успешна! Теперь войдите.', 'success')
        return redirect(url_for('auth.register'))
    return render_template('register.html', form=form)

@auth_bp.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.greet'))
        
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user) # Вот она, магия входа!
            flash('Вы вошли в систему!', 'success')
            return redirect(url_for('main.index'))
        else:
            flash('Неверный email или пароль', 'danger')
            
    return render_template('login.html', form=form)

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('main.index'))
