from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from database.models import db, Gate, CheckInCounter, Flight, Booking
from datetime import datetime

airport_bp = Blueprint('airport', __name__)

@airport_bp.route('/')
@login_required
def index():
    gates    = Gate.query.order_by(Gate.gate_number).all()
    counters = CheckInCounter.query.order_by(CheckInCounter.counter_no).all()
    active_flights = Flight.query.filter(
        Flight.status.in_(['scheduled','boarding','on_time'])
    ).order_by(Flight.departure_time).limit(10).all()
    return render_template('airport/index.html',
                           gates=gates, counters=counters,
                           active_flights=active_flights)

@airport_bp.route('/gate/assign', methods=['POST'])
@login_required
def assign_gate():
    gate_id   = int(request.form.get('gate_id'))
    flight_id = int(request.form.get('flight_id'))
    gate      = Gate.query.get_or_404(gate_id)
    gate.flight_id = flight_id
    gate.status    = 'occupied'
    # Also update flight's gate
    flight = Flight.query.get(flight_id)
    if flight:
        flight.gate     = gate.gate_number
        flight.terminal = gate.terminal
    db.session.commit()
    flash(f'Gate {gate.gate_number} assigned to flight.', 'success')
    return redirect(url_for('airport.index'))

@airport_bp.route('/checkin/<int:booking_id>', methods=['POST'])
@login_required
def checkin_passenger(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status == 'confirmed':
        booking.status       = 'checked_in'
        booking.check_in_time = datetime.utcnow()
        db.session.commit()
        flash(f'Passenger {booking.passenger.full_name} checked in for flight {booking.flight.flight_number}.', 'success')
    else:
        flash('Check-in not available for this booking.', 'warning')
    return redirect(url_for('reservation.booking_detail', booking_id=booking_id))

@airport_bp.route('/counter/toggle/<int:counter_id>', methods=['POST'])
@login_required
def toggle_counter(counter_id):
    counter = CheckInCounter.query.get_or_404(counter_id)
    counter.status = 'open' if counter.status == 'closed' else 'closed'
    db.session.commit()
    flash(f'Counter {counter.counter_no} is now {counter.status}.', 'info')
    return redirect(url_for('airport.index'))
