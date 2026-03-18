from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# ─────────────────────────────────────────────
#  USER / AUTH
# ─────────────────────────────────────────────
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    role          = db.Column(db.String(20), default='staff')   # admin / staff / customer
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


# ─────────────────────────────────────────────
#  AIRCRAFT
# ─────────────────────────────────────────────
class Aircraft(db.Model):
    __tablename__ = 'aircraft'
    id              = db.Column(db.Integer, primary_key=True)
    registration    = db.Column(db.String(20), unique=True, nullable=False)
    model           = db.Column(db.String(50), nullable=False)
    manufacturer    = db.Column(db.String(50))
    total_seats     = db.Column(db.Integer, nullable=False)
    economy_seats   = db.Column(db.Integer, default=0)
    business_seats  = db.Column(db.Integer, default=0)
    first_seats     = db.Column(db.Integer, default=0)
    status          = db.Column(db.String(20), default='active')   # active / maintenance / retired
    manufactured_yr = db.Column(db.Integer)
    flights         = db.relationship('Flight', backref='aircraft', lazy=True)

    def __repr__(self):
        return f'<Aircraft {self.registration}>'


# ─────────────────────────────────────────────
#  ROUTE
# ─────────────────────────────────────────────
class Route(db.Model):
    __tablename__ = 'routes'
    id              = db.Column(db.Integer, primary_key=True)
    origin          = db.Column(db.String(100), nullable=False)
    origin_code     = db.Column(db.String(5), nullable=False)
    destination     = db.Column(db.String(100), nullable=False)
    destination_code= db.Column(db.String(5), nullable=False)
    distance_km     = db.Column(db.Float)
    duration_min    = db.Column(db.Integer)
    base_fare       = db.Column(db.Float, nullable=False)
    flights         = db.relationship('Flight', backref='route', lazy=True)

    def __repr__(self):
        return f'<Route {self.origin_code}-{self.destination_code}>'


# ─────────────────────────────────────────────
#  FLIGHT
# ─────────────────────────────────────────────
class Flight(db.Model):
    __tablename__ = 'flights'
    id              = db.Column(db.Integer, primary_key=True)
    flight_number   = db.Column(db.String(10), nullable=False)
    route_id        = db.Column(db.Integer, db.ForeignKey('routes.id'), nullable=False)
    aircraft_id     = db.Column(db.Integer, db.ForeignKey('aircraft.id'), nullable=False)
    departure_time  = db.Column(db.DateTime, nullable=False)
    arrival_time    = db.Column(db.DateTime, nullable=False)
    gate            = db.Column(db.String(10))
    terminal        = db.Column(db.String(5))
    status          = db.Column(db.String(20), default='scheduled')  # scheduled/boarding/departed/arrived/delayed/cancelled
    delay_minutes   = db.Column(db.Integer, default=0)
    economy_fare    = db.Column(db.Float)
    business_fare   = db.Column(db.Float)
    first_fare      = db.Column(db.Float)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    bookings        = db.relationship('Booking', backref='flight', lazy=True)
    crew_assignments= db.relationship('CrewAssignment', backref='flight', lazy=True)

    def available_seats(self, cabin_class='economy'):
        booked = Booking.query.filter_by(
            flight_id=self.id, cabin_class=cabin_class, status='confirmed'
        ).count()
        if cabin_class == 'economy':
            return self.aircraft.economy_seats - booked
        elif cabin_class == 'business':
            return self.aircraft.business_seats - booked
        else:
            return self.aircraft.first_seats - booked

    def __repr__(self):
        return f'<Flight {self.flight_number}>'


# ─────────────────────────────────────────────
#  PASSENGER
# ─────────────────────────────────────────────
class Passenger(db.Model):
    __tablename__ = 'passengers'
    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    first_name      = db.Column(db.String(50), nullable=False)
    last_name       = db.Column(db.String(50), nullable=False)
    email           = db.Column(db.String(120), unique=True, nullable=False)
    phone           = db.Column(db.String(20))
    date_of_birth   = db.Column(db.Date)
    gender          = db.Column(db.String(10))
    nationality     = db.Column(db.String(50))
    passport_number = db.Column(db.String(30))
    passport_expiry = db.Column(db.Date)
    frequent_flyer_id   = db.Column(db.String(20), unique=True)
    frequent_flyer_tier = db.Column(db.String(20), default='bronze')  # bronze/silver/gold/platinum
    miles_earned    = db.Column(db.Integer, default=0)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    bookings        = db.relationship('Booking', backref='passenger', lazy=True)

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def __repr__(self):
        return f'<Passenger {self.full_name}>'


# ─────────────────────────────────────────────
#  BOOKING
# ─────────────────────────────────────────────
class Booking(db.Model):
    __tablename__ = 'bookings'
    id              = db.Column(db.Integer, primary_key=True)
    pnr             = db.Column(db.String(10), unique=True, nullable=False)
    passenger_id    = db.Column(db.Integer, db.ForeignKey('passengers.id'), nullable=False)
    flight_id       = db.Column(db.Integer, db.ForeignKey('flights.id'), nullable=False)
    cabin_class     = db.Column(db.String(20), default='economy')
    seat_number     = db.Column(db.String(5))
    fare_amount     = db.Column(db.Float, nullable=False)
    taxes           = db.Column(db.Float, default=0)
    total_amount    = db.Column(db.Float, nullable=False)
    status          = db.Column(db.String(20), default='confirmed')  # confirmed/cancelled/checked_in/boarded
    booking_date    = db.Column(db.DateTime, default=datetime.utcnow)
    check_in_time   = db.Column(db.DateTime)
    special_requests= db.Column(db.Text)
    ticket          = db.relationship('Ticket', backref='booking', uselist=False, lazy=True)
    baggage         = db.relationship('Baggage', backref='booking', lazy=True)
    payment         = db.relationship('Payment', backref='booking', uselist=False, lazy=True)

    def __repr__(self):
        return f'<Booking {self.pnr}>'


# ─────────────────────────────────────────────
#  TICKET
# ─────────────────────────────────────────────
class Ticket(db.Model):
    __tablename__ = 'tickets'
    id              = db.Column(db.Integer, primary_key=True)
    ticket_number   = db.Column(db.String(20), unique=True, nullable=False)
    booking_id      = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    issued_at       = db.Column(db.DateTime, default=datetime.utcnow)
    ticket_type     = db.Column(db.String(20), default='e-ticket')
    boarding_pass   = db.Column(db.Boolean, default=False)
    qr_code_path    = db.Column(db.String(200))

    def __repr__(self):
        return f'<Ticket {self.ticket_number}>'


# ─────────────────────────────────────────────
#  PAYMENT
# ─────────────────────────────────────────────
class Payment(db.Model):
    __tablename__ = 'payments'
    id              = db.Column(db.Integer, primary_key=True)
    booking_id      = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    amount          = db.Column(db.Float, nullable=False)
    method          = db.Column(db.String(30))   # UPI / card / netbanking / wallet
    transaction_id  = db.Column(db.String(50), unique=True)
    status          = db.Column(db.String(20), default='pending')   # pending/completed/failed/refunded
    paid_at         = db.Column(db.DateTime)
    refund_amount   = db.Column(db.Float, default=0)
    refund_at       = db.Column(db.DateTime)
    invoice_number  = db.Column(db.String(30))

    def __repr__(self):
        return f'<Payment {self.transaction_id}>'


# ─────────────────────────────────────────────
#  CREW
# ─────────────────────────────────────────────
class CrewMember(db.Model):
    __tablename__ = 'crew_members'
    id              = db.Column(db.Integer, primary_key=True)
    employee_id     = db.Column(db.String(20), unique=True, nullable=False)
    first_name      = db.Column(db.String(50), nullable=False)
    last_name       = db.Column(db.String(50), nullable=False)
    role            = db.Column(db.String(30))  # Captain / First Officer / Purser / Cabin Crew
    license_number  = db.Column(db.String(30))
    license_expiry  = db.Column(db.Date)
    phone           = db.Column(db.String(20))
    email           = db.Column(db.String(120))
    status          = db.Column(db.String(20), default='available')  # available/on_duty/on_leave
    base_airport    = db.Column(db.String(10))
    assignments     = db.relationship('CrewAssignment', backref='crew_member', lazy=True)

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def __repr__(self):
        return f'<CrewMember {self.full_name}>'


class CrewAssignment(db.Model):
    __tablename__ = 'crew_assignments'
    id              = db.Column(db.Integer, primary_key=True)
    flight_id       = db.Column(db.Integer, db.ForeignKey('flights.id'), nullable=False)
    crew_member_id  = db.Column(db.Integer, db.ForeignKey('crew_members.id'), nullable=False)
    duty_role       = db.Column(db.String(30))
    assigned_at     = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<CrewAssignment flight={self.flight_id} crew={self.crew_member_id}>'


# ─────────────────────────────────────────────
#  BAGGAGE
# ─────────────────────────────────────────────
class Baggage(db.Model):
    __tablename__ = 'baggage'
    id              = db.Column(db.Integer, primary_key=True)
    tag_number      = db.Column(db.String(20), unique=True, nullable=False)
    booking_id      = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    weight_kg       = db.Column(db.Float)
    baggage_type    = db.Column(db.String(20), default='checked')   # checked / carry_on / oversized
    status          = db.Column(db.String(30), default='checked_in')  # checked_in/loaded/in_transit/arrived/lost/found
    description     = db.Column(db.String(200))
    excess_charge   = db.Column(db.Float, default=0)
    checked_at      = db.Column(db.DateTime, default=datetime.utcnow)
    location        = db.Column(db.String(100))

    def __repr__(self):
        return f'<Baggage {self.tag_number}>'


# ─────────────────────────────────────────────
#  GATE / CHECK-IN COUNTER
# ─────────────────────────────────────────────
class Gate(db.Model):
    __tablename__ = 'gates'
    id          = db.Column(db.Integer, primary_key=True)
    gate_number = db.Column(db.String(10), unique=True, nullable=False)
    terminal    = db.Column(db.String(5))
    status      = db.Column(db.String(20), default='available')  # available/occupied/maintenance
    flight_id   = db.Column(db.Integer, db.ForeignKey('flights.id'), nullable=True)


class CheckInCounter(db.Model):
    __tablename__ = 'checkin_counters'
    id          = db.Column(db.Integer, primary_key=True)
    counter_no  = db.Column(db.String(10), unique=True, nullable=False)
    terminal    = db.Column(db.String(5))
    status      = db.Column(db.String(20), default='closed')  # open/closed/maintenance
    agent_name  = db.Column(db.String(80))
    flight_id   = db.Column(db.Integer, db.ForeignKey('flights.id'), nullable=True)
