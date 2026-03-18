from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database.models import db, User, Aircraft, Route, Flight, Passenger, Booking
from functools import wraps

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/')
@login_required
@admin_required
def index():
    users    = User.query.all()
    aircraft = Aircraft.query.all()
    routes   = Route.query.all()
    return render_template('admin/index.html',
                           users=users, aircraft=aircraft, routes=routes)

# ── User Management ──────────────────────────────────────────────────────
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)

@admin_bp.route('/users/add', methods=['GET','POST'])
@login_required
@admin_required
def add_user():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form.get('username')).first():
            flash('Username already exists.', 'warning')
            return redirect(request.url)
        u = User(
            username = request.form.get('username'),
            email    = request.form.get('email'),
            role     = request.form.get('role','staff'),
        )
        u.set_password(request.form.get('password'))
        db.session.add(u)
        db.session.commit()
        flash(f'User {u.username} created.', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/add_user.html')

@admin_bp.route('/users/toggle/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    u = User.query.get_or_404(user_id)
    if u.id == current_user.id:
        flash("You can't deactivate yourself.", 'warning')
    else:
        u.is_active = not u.is_active
        db.session.commit()
        flash(f'User {u.username} {"activated" if u.is_active else "deactivated"}.', 'info')
    return redirect(url_for('admin.users'))

# ── Aircraft Management ──────────────────────────────────────────────────
@admin_bp.route('/aircraft')
@login_required
@admin_required
def aircraft():
    planes = Aircraft.query.order_by(Aircraft.registration).all()
    return render_template('admin/aircraft.html', aircraft=planes)

@admin_bp.route('/aircraft/add', methods=['GET','POST'])
@login_required
@admin_required
def add_aircraft():
    if request.method == 'POST':
        a = Aircraft(
            registration   = request.form.get('registration'),
            model          = request.form.get('model'),
            manufacturer   = request.form.get('manufacturer',''),
            total_seats    = int(request.form.get('total_seats',0) or 0),
            economy_seats  = int(request.form.get('economy_seats',0) or 0),
            business_seats = int(request.form.get('business_seats',0) or 0),
            first_seats    = int(request.form.get('first_seats',0) or 0),
            status         = request.form.get('status','active'),
            manufactured_yr= int(request.form.get('manufactured_yr', 2020) or 2020),
        )
        db.session.add(a)
        db.session.commit()
        flash(f'Aircraft {a.registration} added.', 'success')
        return redirect(url_for('admin.aircraft'))
    return render_template('admin/add_aircraft.html')

@admin_bp.route('/aircraft/status/<int:aircraft_id>', methods=['POST'])
@login_required
@admin_required
def aircraft_status(aircraft_id):
    a = Aircraft.query.get_or_404(aircraft_id)
    a.status = request.form.get('status', a.status)
    db.session.commit()
    flash(f'Aircraft {a.registration} status updated.', 'success')
    return redirect(url_for('admin.aircraft'))

# ── Route Management ─────────────────────────────────────────────────────
@admin_bp.route('/routes')
@login_required
@admin_required
def routes():
    all_routes = Route.query.order_by(Route.origin_code).all()
    return render_template('admin/routes.html', routes=all_routes)

@admin_bp.route('/routes/add', methods=['GET','POST'])
@login_required
@admin_required
def add_route():
    if request.method == 'POST':
        r = Route(
            origin           = request.form.get('origin'),
            origin_code      = request.form.get('origin_code','').upper(),
            destination      = request.form.get('destination'),
            destination_code = request.form.get('destination_code','').upper(),
            distance_km      = float(request.form.get('distance_km',0) or 0),
            duration_min     = int(request.form.get('duration_min',0) or 0),
            base_fare        = float(request.form.get('base_fare',0) or 0),
        )
        db.session.add(r)
        db.session.commit()
        flash(f'Route {r.origin_code}→{r.destination_code} added.', 'success')
        return redirect(url_for('admin.routes'))
    return render_template('admin/add_route.html')
