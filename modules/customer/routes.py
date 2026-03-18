import random, string
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from database.models import db, Flight, Route, Passenger, Booking, Ticket, Payment
from datetime import datetime

customer_bp = Blueprint('customer', __name__)


def customer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.role not in ('customer',):
            # Staff/admin accidentally hit customer URL — send to staff dashboard
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated


def get_passenger():
    """Return the Passenger profile linked to the logged-in customer."""
    return Passenger.query.filter_by(user_id=current_user.id).first()


def _gen_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


# ── Home / Dashboard ─────────────────────────────────────────
@customer_bp.route('/')
@customer_required
def home():
    passenger = get_passenger()
    recent_bookings = []
    if passenger:
        recent_bookings = (
            Booking.query
            .filter_by(passenger_id=passenger.id)
            .order_by(Booking.booking_date.desc())
            .limit(5).all()
        )
    # Upcoming flights for inspiration
    popular_routes = Route.query.order_by(Route.base_fare).limit(6).all()
    return render_template('customer/home.html',
                           passenger=passenger,
                           recent_bookings=recent_bookings,
                           popular_routes=popular_routes)


# ── Flight Search ─────────────────────────────────────────────
@customer_bp.route('/search', methods=['GET', 'POST'])
@customer_required
def search():
    flights = []
    searched = False
    origin = destination = date_str = cabin = ''

    if request.method == 'POST':
        origin      = request.form.get('origin', '').strip().upper()
        destination = request.form.get('destination', '').strip().upper()
        date_str    = request.form.get('date', '')
        cabin       = request.form.get('cabin', 'economy')
        searched    = True

        try:
            travel_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Please select a valid travel date.', 'warning')
            return redirect(url_for('customer.search'))

        flights = (
            Flight.query
            .join(Route)
            .filter(
                (Route.origin_code == origin) | (Route.origin.ilike(f'%{origin}%'))
            )
            .filter(
                (Route.destination_code == destination) | (Route.destination.ilike(f'%{destination}%'))
            )
            .filter(db.func.date(Flight.departure_time) == travel_date)
            .filter(Flight.status != 'cancelled')
            .all()
        )
        if not flights:
            flash(f'No flights found from {origin} to {destination} on {date_str}.', 'info')

    routes = Route.query.all()
    return render_template('customer/search.html',
                           flights=flights,
                           routes=routes,
                           searched=searched,
                           origin=origin,
                           destination=destination,
                           date_str=date_str,
                           cabin=cabin,
                           today=datetime.now().strftime('%Y-%m-%d'))


# ── Book a Flight ─────────────────────────────────────────────
@customer_bp.route('/book/<int:flight_id>', methods=['GET', 'POST'])
@customer_required
def book(flight_id):
    flight    = Flight.query.get_or_404(flight_id)
    passenger = get_passenger()
    cabin     = request.args.get('cabin', 'economy')

    if not passenger:
        flash('Passenger profile not found. Please contact support.', 'danger')
        return redirect(url_for('customer.home'))

    if request.method == 'POST':
        cabin_class  = request.form.get('cabin_class', 'economy')
        seat_number  = request.form.get('seat_number', '').strip()
        special_req  = request.form.get('special_requests', '').strip()

        fare_map = {
            'economy' : flight.economy_fare  or 0,
            'business': flight.business_fare or 0,
            'first'   : flight.first_fare    or 0,
        }
        fare  = fare_map.get(cabin_class, flight.economy_fare or 0)
        taxes = round(fare * 0.18, 2)
        total = fare + taxes

        booking = Booking(
            pnr             = _gen_pnr(),
            passenger_id    = passenger.id,
            flight_id       = flight.id,
            cabin_class     = cabin_class,
            seat_number     = seat_number,
            fare_amount     = fare,
            taxes           = taxes,
            total_amount    = total,
            status          = 'confirmed',
            special_requests= special_req,
        )
        db.session.add(booking)
        db.session.flush()

        # Auto-issue ticket
        tn = f'TKT{random.randint(100000000, 999999999)}'
        db.session.add(Ticket(ticket_number=tn, booking_id=booking.id))
        db.session.commit()

        flash(f'🎉 Booking confirmed! Your PNR is {booking.pnr}', 'success')
        return redirect(url_for('customer.booking_detail', booking_id=booking.id))

    fare_map = {
        'economy' : flight.economy_fare  or 0,
        'business': flight.business_fare or 0,
        'first'   : flight.first_fare    or 0,
    }
    fare = fare_map.get(cabin, 0)
    return render_template('customer/book.html',
                           flight=flight,
                           passenger=passenger,
                           cabin=cabin,
                           fare=fare,
                           fare_map=fare_map)


# ── My Bookings ────────────────────────────────────────────────
@customer_bp.route('/my-bookings')
@customer_required
def my_bookings():
    passenger = get_passenger()
    if not passenger:
        flash('Passenger profile not found.', 'danger')
        return redirect(url_for('customer.home'))

    status_filter = request.args.get('status', '')
    query = Booking.query.filter_by(passenger_id=passenger.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    bookings = query.order_by(Booking.booking_date.desc()).all()

    return render_template('customer/my_bookings.html',
                           bookings=bookings,
                           passenger=passenger,
                           status_filter=status_filter)


# ── Booking Detail ─────────────────────────────────────────────
@customer_bp.route('/booking/<int:booking_id>')
@customer_required
def booking_detail(booking_id):
    booking   = Booking.query.get_or_404(booking_id)
    passenger = get_passenger()

    # Security: customers can only view their own bookings
    if not passenger or booking.passenger_id != passenger.id:
        flash('Booking not found.', 'danger')
        return redirect(url_for('customer.my_bookings'))

    return render_template('customer/booking_detail.html',
                           booking=booking,
                           passenger=passenger)


# ── Cancel Booking ─────────────────────────────────────────────
@customer_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@customer_required
def cancel(booking_id):
    booking   = Booking.query.get_or_404(booking_id)
    passenger = get_passenger()

    if not passenger or booking.passenger_id != passenger.id:
        flash('Booking not found.', 'danger')
        return redirect(url_for('customer.my_bookings'))

    if booking.status == 'confirmed':
        booking.status = 'cancelled'
        db.session.commit()
        flash(f'Booking {booking.pnr} cancelled. Refund will be processed in 5–7 business days.', 'info')
    else:
        flash('This booking cannot be cancelled.', 'warning')

    return redirect(url_for('customer.my_bookings'))


# ── Pay for Booking ────────────────────────────────────────────
@customer_bp.route('/pay/<int:booking_id>', methods=['GET', 'POST'])
@customer_required
def pay(booking_id):
    booking   = Booking.query.get_or_404(booking_id)
    passenger = get_passenger()

    if not passenger or booking.passenger_id != passenger.id:
        flash('Booking not found.', 'danger')
        return redirect(url_for('customer.my_bookings'))

    if booking.payment and booking.payment.status == 'completed':
        flash('Payment already completed.', 'info')
        return redirect(url_for('customer.booking_detail', booking_id=booking_id))

    if request.method == 'POST':
        method = request.form.get('payment_method', 'UPI')
        txn_id = f'TXN{random.randint(1000000000, 9999999999)}'
        inv_no = f'INV-{random.randint(10000, 99999)}'
        p = Payment(
            booking_id     = booking.id,
            amount         = booking.total_amount,
            method         = method,
            transaction_id = txn_id,
            status         = 'completed',
            paid_at        = datetime.utcnow(),
            invoice_number = inv_no,
        )
        db.session.add(p)
        db.session.commit()
        flash(f'✅ Payment of ₹{booking.total_amount:,.2f} successful! TXN: {txn_id}', 'success')
        return redirect(url_for('customer.booking_detail', booking_id=booking_id))

    return render_template('customer/pay.html', booking=booking)


# ── Profile ────────────────────────────────────────────────────
@customer_bp.route('/profile', methods=['GET', 'POST'])
@customer_required
def profile():
    passenger = get_passenger()
    if not passenger:
        flash('Profile not found.', 'danger')
        return redirect(url_for('customer.home'))

    if request.method == 'POST':
        passenger.phone           = request.form.get('phone', passenger.phone)
        passenger.nationality     = request.form.get('nationality', passenger.nationality)
        passenger.passport_number = request.form.get('passport_number', passenger.passport_number)
        from datetime import date
        exp_str = request.form.get('passport_expiry', '')
        if exp_str:
            try:
                passenger.passport_expiry = datetime.strptime(exp_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('customer.profile'))

    total_bookings    = Booking.query.filter_by(passenger_id=passenger.id).count()
    confirmed_bookings= Booking.query.filter_by(passenger_id=passenger.id, status='confirmed').count()
    return render_template('customer/profile.html',
                           passenger=passenger,
                           total_bookings=total_bookings,
                           confirmed_bookings=confirmed_bookings)
