import random
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from database.models import db, Payment, Booking
from datetime import datetime

payment_bp = Blueprint('payment', __name__)

@payment_bp.route('/')
@login_required
def index():
    page       = request.args.get('page', 1, type=int)
    status     = request.args.get('status','')
    query      = Payment.query
    if status:
        query = query.filter_by(status=status)
    pagination = query.order_by(Payment.paid_at.desc()).paginate(page=page, per_page=15)
    return render_template('payment/index.html',
                           payments=pagination.items,
                           pagination=pagination,
                           status_filter=status)

@payment_bp.route('/pay/<int:booking_id>', methods=['GET','POST'])
@login_required
def pay(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.payment and booking.payment.status == 'completed':
        flash('Payment already completed for this booking.', 'info')
        return redirect(url_for('payment.receipt', payment_id=booking.payment.id))

    if request.method == 'POST':
        method = request.form.get('payment_method','card')
        # Simulate payment processing
        txn_id = f'TXN{random.randint(1000000000,9999999999)}'
        inv_no = f'INV-{random.randint(10000,99999)}'
        payment = Payment(
            booking_id     = booking.id,
            amount         = booking.total_amount,
            method         = method,
            transaction_id = txn_id,
            status         = 'completed',
            paid_at        = datetime.utcnow(),
            invoice_number = inv_no,
        )
        db.session.add(payment)
        db.session.commit()
        flash(f'Payment of ₹{booking.total_amount:,.2f} completed. TXN: {txn_id}', 'success')
        return redirect(url_for('payment.receipt', payment_id=payment.id))

    return render_template('payment/pay.html', booking=booking)

@payment_bp.route('/receipt/<int:payment_id>')
@login_required
def receipt(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    return render_template('payment/receipt.html', payment=payment)

@payment_bp.route('/refund/<int:payment_id>', methods=['POST'])
@login_required
def refund(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    if payment.status == 'completed':
        payment.status        = 'refunded'
        payment.refund_amount = payment.amount
        payment.refund_at     = datetime.utcnow()
        # Also cancel the booking
        if payment.booking:
            payment.booking.status = 'cancelled'
        db.session.commit()
        flash(f'Refund of ₹{payment.amount:,.2f} processed.', 'success')
    else:
        flash('Cannot refund this payment.', 'warning')
    return redirect(url_for('payment.index'))
