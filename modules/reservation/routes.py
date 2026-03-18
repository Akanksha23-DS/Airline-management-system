import random, string
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from database.models import db, Flight, Passenger, Booking, Route, Ticket, Payment
from datetime import datetime

reservation_bp = Blueprint('reservation', __name__)

def _gen_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

# ── Flight Search ────────────────────────────────────────────────────────
@reservation_bp.route('/search', methods=['GET','POST'])
@login_required
def search():
    flights = []
    if request.method == 'POST':
        origin  = request.form.get('origin','').strip().upper()
        dest    = request.form.get('destination','').strip().upper()
        date_str= request.form.get('date','')
        cabin   = request.form.get('cabin','economy')
        try:
            travel_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format.', 'warning')
            return redirect(url_for('reservation.search'))

        q = (Flight.query
             .join(Route)
             .filter(
                 (Route.origin_code == origin) | (Route.origin.ilike(f'%{origin}%')),
             )
             .filter(
                 (Route.destination_code == dest) | (Route.destination.ilike(f'%{dest}%')),
             )
             .filter(db.func.date(Flight.departure_time) == travel_date)
             .filter(Flight.status != 'cancelled'))
        flights = q.all()
        if not flights:
            flash('No flights found for that route/date.', 'info')

    routes = Route.query.all()
    return render_template('reservation/search.html',
                           flights=flights, routes=routes,
                           today=datetime.now().strftime('%Y-%m-%d'))

# ── Book a seat ───────────────────────────────────────────────────────────
@reservation_bp.route('/book/<int:flight_id>', methods=['GET','POST'])
@login_required
def book(flight_id):
    flight  = Flight.query.get_or_404(flight_id)
    cabin   = request.args.get('cabin','economy')
    passengers = Passenger.query.order_by(Passenger.last_name).all()

    if request.method == 'POST':
        passenger_id = request.form.get('passenger_id')
        cabin_class  = request.form.get('cabin_class','economy')
        seat_number  = request.form.get('seat_number','')
        special_req  = request.form.get('special_requests','')

        if not passenger_id:
            flash('Please select or add a passenger.', 'warning')
            return redirect(request.url)

        pax = Passenger.query.get(passenger_id)
        if not pax:
            flash('Passenger not found.', 'danger')
            return redirect(request.url)

        # Determine fare
        fare_map = {
            'economy': flight.economy_fare,
            'business': flight.business_fare,
            'first': flight.first_fare,
        }
        fare  = fare_map.get(cabin_class, flight.economy_fare) or 0
        taxes = round(fare * 0.18, 2)
        total = fare + taxes

        booking = Booking(
            pnr=_gen_pnr(),
            passenger_id=int(passenger_id),
            flight_id=flight.id,
            cabin_class=cabin_class,
            seat_number=seat_number,
            fare_amount=fare,
            taxes=taxes,
            total_amount=total,
            status='confirmed',
            special_requests=special_req,
        )
        db.session.add(booking)
        db.session.flush()

        # Auto-create ticket
        tn = f'TKT{random.randint(100000000,999999999)}'
        db.session.add(Ticket(ticket_number=tn, booking_id=booking.id))
        db.session.commit()

        flash(f'Booking confirmed! PNR: {booking.pnr}', 'success')
        return redirect(url_for('reservation.booking_detail', booking_id=booking.id))

    fare_map = {'economy': flight.economy_fare, 'business': flight.business_fare, 'first': flight.first_fare}
    fare = fare_map.get(cabin, 0) or 0
    return render_template('reservation/book.html',
                           flight=flight, cabin=cabin,
                           fare=fare, passengers=passengers)

# ── All bookings ──────────────────────────────────────────────────────────
@reservation_bp.route('/bookings')
@login_required
def bookings():
    page = request.args.get('page', 1, type=int)
    query = Booking.query.order_by(Booking.booking_date.desc())
    status_filter = request.args.get('status','')
    if status_filter:
        query = query.filter_by(status=status_filter)
    pagination = query.paginate(page=page, per_page=15)
    return render_template('reservation/bookings.html',
                           bookings=pagination.items,
                           pagination=pagination,
                           status_filter=status_filter)

# ── Booking detail ────────────────────────────────────────────────────────
@reservation_bp.route('/booking/<int:booking_id>')
@login_required
def booking_detail(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    return render_template('reservation/booking_detail.html', booking=booking)

# ── Cancel booking ────────────────────────────────────────────────────────
@reservation_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status == 'confirmed':
        booking.status = 'cancelled'
        db.session.commit()
        flash(f'Booking {booking.pnr} has been cancelled.', 'info')
    else:
        flash('This booking cannot be cancelled.', 'warning')
    return redirect(url_for('reservation.bookings'))
