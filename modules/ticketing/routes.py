import random, io, os
from flask import Blueprint, render_template, redirect, url_for, flash, send_file, current_app
from flask_login import login_required
from database.models import db, Ticket, Booking
from datetime import datetime

ticketing_bp = Blueprint('ticketing', __name__)

@ticketing_bp.route('/')
@login_required
def index():
    tickets = Ticket.query.order_by(Ticket.issued_at.desc()).limit(50).all()
    return render_template('ticketing/index.html', tickets=tickets)

@ticketing_bp.route('/issue/<int:booking_id>', methods=['POST'])
@login_required
def issue(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.ticket:
        flash('Ticket already issued for this booking.', 'info')
        return redirect(url_for('reservation.booking_detail', booking_id=booking_id))
    tn = f'TKT{random.randint(100000000,999999999)}'
    ticket = Ticket(ticket_number=tn, booking_id=booking_id)
    db.session.add(ticket)
    db.session.commit()
    flash(f'E-Ticket {tn} issued successfully.', 'success')
    return redirect(url_for('ticketing.view', ticket_id=ticket.id))

@ticketing_bp.route('/view/<int:ticket_id>')
@login_required
def view(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    return render_template('ticketing/view.html', ticket=ticket)

@ticketing_bp.route('/boarding-pass/<int:booking_id>')
@login_required
def boarding_pass(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status not in ('confirmed','checked_in'):
        flash('Boarding pass not available for this booking status.', 'warning')
        return redirect(url_for('reservation.booking_detail', booking_id=booking_id))
    if booking.ticket:
        booking.ticket.boarding_pass = True
        db.session.commit()
    return render_template('ticketing/boarding_pass.html', booking=booking)
