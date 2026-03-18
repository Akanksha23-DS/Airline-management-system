import random
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from database.models import db, User, Passenger

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'customer':
            return redirect(url_for('customer.home'))
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=request.form.get('remember'))
            flash(f'Welcome back, {user.username}!', 'success')
            if user.role == 'customer':
                return redirect(url_for('customer.home'))
            return redirect(request.args.get('next') or url_for('dashboard.index'))
        flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('customer.home'))

    if request.method == 'POST':
        username  = request.form.get('username', '').strip()
        email     = request.form.get('email', '').strip()
        password  = request.form.get('password', '')
        confirm   = request.form.get('confirm_password', '')
        first_name= request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        phone     = request.form.get('phone', '').strip()

        # Validations
        if not all([username, email, password, first_name, last_name]):
            flash('All fields marked * are required.', 'warning')
            return render_template('auth/register.html')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'warning')
            return render_template('auth/register.html')

        if User.query.filter_by(username=username).first():
            flash('Username already taken. Please choose another.', 'danger')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
            return render_template('auth/register.html')

        # Create User account
        user = User(username=username, email=email, role='customer')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # get user.id

        # Create linked Passenger profile
        ffid = f'FF{random.randint(100000, 999999)}'
        passenger = Passenger(
            user_id    = user.id,
            first_name = first_name,
            last_name  = last_name,
            email      = email,
            phone      = phone,
            frequent_flyer_id   = ffid,
            frequent_flyer_tier = 'bronze',
            miles_earned        = 0,
        )
        db.session.add(passenger)
        db.session.commit()

        login_user(user)
        flash(f'Account created! Welcome, {first_name}! Your Frequent Flyer ID is {ffid}.', 'success')
        return redirect(url_for('customer.home'))

    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
