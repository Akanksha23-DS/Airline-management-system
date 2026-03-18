from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from database.models import db, Flight, Route, Aircraft, Booking
from datetime import datetime

flight_bp = Blueprint('flight', __name__)

@flight_bp.route('/')
@login_required
def index():
    page   = request.args.get('page', 1, type=int)
    status = request.args.get('status','')
    query  = Flight.query
    if status:
        query = query.filter_by(status=status)
    pagination = query.order_by(Flight.departure_time.asc()).paginate(page=page, per_page=15)
    return render_template('flight/index.html',
                           flights=pagination.items,
                           pagination=pagination,
                           status_filter=status)

@flight_bp.route('/add', methods=['GET','POST'])
@login_required
def add():
    routes   = Route.query.all()
    aircraft = Aircraft.query.filter_by(status='active').all()
    if request.method == 'POST':
        dep_str = request.form.get('departure_time','')
        arr_str = request.form.get('arrival_time','')
        try:
            dep = datetime.strptime(dep_str, '%Y-%m-%dT%H:%M')
            arr = datetime.strptime(arr_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date/time format.', 'danger')
            return redirect(request.url)

        f = Flight(
            flight_number  = request.form.get('flight_number'),
            route_id       = int(request.form.get('route_id')),
            aircraft_id    = int(request.form.get('aircraft_id')),
            departure_time = dep,
            arrival_time   = arr,
            gate           = request.form.get('gate',''),
            terminal       = request.form.get('terminal',''),
            status         = 'scheduled',
            economy_fare   = float(request.form.get('economy_fare', 0) or 0),
            business_fare  = float(request.form.get('business_fare', 0) or 0),
            first_fare     = float(request.form.get('first_fare', 0) or 0),
        )
        db.session.add(f)
        db.session.commit()
        flash(f'Flight {f.flight_number} scheduled.', 'success')
        return redirect(url_for('flight.index'))
    return render_template('flight/add.html', routes=routes, aircraft=aircraft,
                           now=datetime.now().strftime('%Y-%m-%dT%H:%M'))

@flight_bp.route('/<int:flight_id>')
@login_required
def detail(flight_id):
    flight   = Flight.query.get_or_404(flight_id)
    bookings = Booking.query.filter_by(flight_id=flight_id).all()
    return render_template('flight/detail.html', flight=flight, bookings=bookings)

@flight_bp.route('/status/<int:flight_id>', methods=['POST'])
@login_required
def update_status(flight_id):
    flight = Flight.query.get_or_404(flight_id)
    new_status    = request.form.get('status', flight.status)
    delay_minutes = int(request.form.get('delay_minutes', 0) or 0)
    flight.status        = new_status
    flight.delay_minutes = delay_minutes
    db.session.commit()
    flash(f'Flight {flight.flight_number} status updated to {new_status}.', 'success')
    return redirect(url_for('flight.detail', flight_id=flight_id))

@flight_bp.route('/api/live')
@login_required
def api_live():
    """Returns JSON for real-time flight board."""
    flights = Flight.query.order_by(Flight.departure_time).limit(20).all()
    data = [{
        'id': f.id,
        'flight_number': f.flight_number,
        'origin': f.route.origin_code,
        'destination': f.route.destination_code,
        'departure': f.departure_time.strftime('%H:%M'),
        'arrival': f.arrival_time.strftime('%H:%M'),
        'status': f.status,
        'gate': f.gate,
        'delay': f.delay_minutes,
    } for f in flights]
    return jsonify(data)
