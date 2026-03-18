from flask import Blueprint, render_template
from flask_login import login_required
from database.models import (
    db, Flight, Booking, Passenger, Payment,
    CrewMember, Baggage, Aircraft
)
from datetime import datetime, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    today = datetime.utcnow()
    # KPI cards
    total_flights    = Flight.query.count()
    today_flights    = Flight.query.filter(
        func.date(Flight.departure_time) == today.date()
    ).count()
    total_passengers = Passenger.query.count()
    total_bookings   = Booking.query.count()
    confirmed_bookings = Booking.query.filter_by(status='confirmed').count()
    revenue = db.session.query(func.sum(Payment.amount)).filter_by(status='completed').scalar() or 0
    active_crew      = CrewMember.query.filter_by(status='on_duty').count()
    delayed_flights  = Flight.query.filter_by(status='delayed').count()

    # Recent bookings
    recent_bookings = (
        Booking.query
        .order_by(Booking.booking_date.desc())
        .limit(8).all()
    )

    # Upcoming flights
    upcoming_flights = (
        Flight.query
        .filter(Flight.departure_time >= today)
        .filter(Flight.departure_time <= today + timedelta(days=1))
        .order_by(Flight.departure_time)
        .limit(10).all()
    )

    # Revenue by month (last 6 months) for chart
    monthly_revenue = []
    for i in range(5, -1, -1):
        month_start = (today - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0)
        month_end   = (month_start + timedelta(days=31)).replace(day=1)
        rev = db.session.query(func.sum(Payment.amount)).filter(
            Payment.status == 'completed',
            Payment.paid_at >= month_start,
            Payment.paid_at < month_end
        ).scalar() or 0
        monthly_revenue.append({
            'month': month_start.strftime('%b %Y'),
            'revenue': round(rev, 2)
        })

    stats = {
        'total_flights': total_flights,
        'today_flights': today_flights,
        'total_passengers': total_passengers,
        'total_bookings': total_bookings,
        'confirmed_bookings': confirmed_bookings,
        'revenue': round(revenue, 2),
        'active_crew': active_crew,
        'delayed_flights': delayed_flights,
    }

    return render_template('dashboard/index.html',
                           stats=stats,
                           recent_bookings=recent_bookings,
                           upcoming_flights=upcoming_flights,
                           monthly_revenue=monthly_revenue)
