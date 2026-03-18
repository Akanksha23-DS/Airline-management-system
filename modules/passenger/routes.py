from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from database.models import db, Passenger, Booking
from datetime import datetime

passenger_bp = Blueprint('passenger', __name__)

@passenger_bp.route('/')
@login_required
def index():
    page    = request.args.get('page', 1, type=int)
    search  = request.args.get('search','')
    query   = Passenger.query
    if search:
        query = query.filter(
            (Passenger.first_name.ilike(f'%{search}%')) |
            (Passenger.last_name.ilike(f'%{search}%'))  |
            (Passenger.email.ilike(f'%{search}%'))       |
            (Passenger.frequent_flyer_id.ilike(f'%{search}%'))
        )
    pagination = query.order_by(Passenger.last_name).paginate(page=page, per_page=15)
    return render_template('passenger/index.html',
                           passengers=pagination.items,
                           pagination=pagination, search=search)

@passenger_bp.route('/add', methods=['GET','POST'])
@login_required
def add():
    if request.method == 'POST':
        import random
        dob_str = request.form.get('date_of_birth','')
        exp_str = request.form.get('passport_expiry','')
        try:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None
            exp = datetime.strptime(exp_str, '%Y-%m-%d').date() if exp_str else None
        except ValueError:
            dob = exp = None

        ffid = f'FF{random.randint(100000,999999)}'
        p = Passenger(
            first_name      = request.form.get('first_name'),
            last_name       = request.form.get('last_name'),
            email           = request.form.get('email'),
            phone           = request.form.get('phone',''),
            date_of_birth   = dob,
            gender          = request.form.get('gender',''),
            nationality     = request.form.get('nationality',''),
            passport_number = request.form.get('passport_number',''),
            passport_expiry = exp,
            frequent_flyer_id   = ffid,
            frequent_flyer_tier = 'bronze',
        )
        db.session.add(p)
        db.session.commit()
        flash(f'Passenger {p.full_name} added. Frequent Flyer ID: {ffid}', 'success')
        return redirect(url_for('passenger.index'))
    return render_template('passenger/add.html')

@passenger_bp.route('/<int:passenger_id>')
@login_required
def detail(passenger_id):
    pax      = Passenger.query.get_or_404(passenger_id)
    bookings = Booking.query.filter_by(passenger_id=passenger_id)\
                     .order_by(Booking.booking_date.desc()).all()
    return render_template('passenger/detail.html', passenger=pax, bookings=bookings)

@passenger_bp.route('/edit/<int:passenger_id>', methods=['GET','POST'])
@login_required
def edit(passenger_id):
    pax = Passenger.query.get_or_404(passenger_id)
    if request.method == 'POST':
        pax.first_name      = request.form.get('first_name', pax.first_name)
        pax.last_name       = request.form.get('last_name',  pax.last_name)
        pax.email           = request.form.get('email',      pax.email)
        pax.phone           = request.form.get('phone',      pax.phone)
        pax.nationality     = request.form.get('nationality',pax.nationality)
        pax.passport_number = request.form.get('passport_number', pax.passport_number)
        db.session.commit()
        flash('Passenger details updated.', 'success')
        return redirect(url_for('passenger.detail', passenger_id=pax.id))
    return render_template('passenger/edit.html', passenger=pax)
