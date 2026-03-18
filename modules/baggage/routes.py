import random
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from database.models import db, Baggage, Booking
from datetime import datetime

baggage_bp = Blueprint('baggage', __name__)

@baggage_bp.route('/')
@login_required
def index():
    status_filter = request.args.get('status','')
    query = Baggage.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    baggage = query.order_by(Baggage.checked_at.desc()).limit(100).all()
    statuses = ['checked_in','loaded','in_transit','arrived','lost','found']
    return render_template('baggage/index.html', baggage=baggage,
                           statuses=statuses, status_filter=status_filter)

@baggage_bp.route('/checkin/<int:booking_id>', methods=['GET','POST'])
@login_required
def checkin(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if request.method == 'POST':
        num_bags = int(request.form.get('num_bags', 1))
        for i in range(num_bags):
            weight  = float(request.form.get(f'weight_{i}', 0) or 0)
            b_type  = request.form.get(f'type_{i}', 'checked')
            tag     = f'BAG{random.randint(1000000,9999999)}'
            excess  = max(0, (weight - 23)) * 500  # ₹500 per kg over 23 kg
            b = Baggage(
                tag_number=tag, booking_id=booking_id,
                weight_kg=weight, baggage_type=b_type,
                status='checked_in', excess_charge=excess,
            )
            db.session.add(b)
        db.session.commit()
        flash(f'{num_bags} baggage item(s) checked in.', 'success')
        return redirect(url_for('reservation.booking_detail', booking_id=booking_id))
    return render_template('baggage/checkin.html', booking=booking)

@baggage_bp.route('/track', methods=['GET'])
@login_required
def track():
    tag    = request.args.get('tag','').strip().upper()
    result = None
    if tag:
        result = Baggage.query.filter_by(tag_number=tag).first()
        if not result:
            flash(f'No baggage found with tag {tag}.', 'warning')
    return render_template('baggage/track.html', result=result, tag=tag)

@baggage_bp.route('/update_status/<int:bag_id>', methods=['POST'])
@login_required
def update_status(bag_id):
    bag = Baggage.query.get_or_404(bag_id)
    bag.status   = request.form.get('status', bag.status)
    bag.location = request.form.get('location', bag.location)
    db.session.commit()
    flash('Baggage status updated.', 'success')
    return redirect(url_for('baggage.index'))
