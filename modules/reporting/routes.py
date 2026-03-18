from flask import Blueprint, render_template, request
from flask_login import login_required
from database.models import db, Flight, Booking, Passenger, Payment, Baggage
from datetime import datetime, timedelta
from sqlalchemy import func

reporting_bp = Blueprint('reporting', __name__)

@reporting_bp.route('/')
@login_required
def index():
    total_revenue = db.session.query(func.sum(Payment.amount))\
        .filter_by(status='completed').scalar() or 0
    month_revenue = db.session.query(func.sum(Payment.amount))\
        .filter(Payment.status=='completed',
                Payment.paid_at >= datetime.utcnow() - timedelta(days=30))\
        .scalar() or 0

    total_bookings     = Booking.query.count()
    confirmed_bookings = Booking.query.filter_by(status='confirmed').count()
    cancelled_bookings = Booking.query.filter_by(status='cancelled').count()

    total_flights     = Flight.query.count()
    delayed_flights   = Flight.query.filter_by(status='delayed').count()
    cancelled_flights = Flight.query.filter_by(status='cancelled').count()
    on_time_pct = round(
        (total_flights - delayed_flights - cancelled_flights) / max(total_flights, 1) * 100, 1
    )

    top_routes_raw = (
        db.session.query(
            Flight.flight_number,
            func.count(Booking.id).label('cnt'),
            func.sum(Booking.total_amount).label('rev')
        )
        .join(Booking, Booking.flight_id == Flight.id)
        .filter(Booking.status == 'confirmed')
        .group_by(Flight.id)
        .order_by(func.count(Booking.id).desc())
        .limit(10).all()
    )
    top_routes = [(r[0], r[1], r[2]) for r in top_routes_raw]

    tier_data_raw = (
        db.session.query(Passenger.frequent_flyer_tier, func.count(Passenger.id))
        .group_by(Passenger.frequent_flyer_tier).all()
    )
    tier_data = [[r[0], r[1]] for r in tier_data_raw]

    monthly = []
    for i in range(5, -1, -1):
        ms = (datetime.utcnow() - timedelta(days=30 * i)).replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        me = (ms + timedelta(days=31)).replace(day=1)
        r = db.session.query(func.sum(Payment.amount)).filter(
            Payment.status == 'completed',
            Payment.paid_at >= ms,
            Payment.paid_at < me
        ).scalar() or 0
        monthly.append({'month': ms.strftime('%b %y'), 'revenue': round(r, 2)})

    cabin_data_raw = (
        db.session.query(Booking.cabin_class, func.count(Booking.id))
        .filter_by(status='confirmed')
        .group_by(Booking.cabin_class).all()
    )
    cabin_data = [[r[0], r[1]] for r in cabin_data_raw]

    return render_template('reporting/index.html',
                           total_revenue=total_revenue,
                           month_revenue=month_revenue,
                           total_bookings=total_bookings,
                           confirmed_bookings=confirmed_bookings,
                           cancelled_bookings=cancelled_bookings,
                           total_flights=total_flights,
                           delayed_flights=delayed_flights,
                           cancelled_flights=cancelled_flights,
                           on_time_pct=on_time_pct,
                           top_routes=top_routes,
                           tier_data=tier_data,
                           monthly=monthly,
                           cabin_data=cabin_data)