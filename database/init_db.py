"""
Run this once to create all tables and seed demo data.
  python -m database.init_db
"""
from datetime import datetime, timedelta, date
import random, string

def init_db(app):
    from database.models import (
        db, User, Aircraft, Route, Flight,
        Passenger, Booking, Ticket, Payment,
        CrewMember, CrewAssignment, Baggage, Gate, CheckInCounter
    )

    with app.app_context():
        db.create_all()

        # ── Migration: add user_id to passengers if missing ──────────
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)
        cols = [c['name'] for c in inspector.get_columns('passengers')]
        if 'user_id' not in cols:
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE passengers ADD COLUMN user_id INTEGER REFERENCES users(id)'))
                conn.commit()
            print("  ✅ Migrated: added user_id to passengers table")

        # ── Admin user ──────────────────────────────────────────
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@skyways.com', role='admin')
            admin.set_password('admin123')
            staff = User(username='staff1', email='staff1@skyways.com', role='staff')
            staff.set_password('staff123')
            db.session.add_all([admin, staff])

        # ── Aircraft ────────────────────────────────────────────
        if not Aircraft.query.first():
            planes = [
                Aircraft(registration='VT-SKY1', model='Boeing 737-800',
                         manufacturer='Boeing', total_seats=189,
                         economy_seats=162, business_seats=27, first_seats=0,
                         status='active', manufactured_yr=2018),
                Aircraft(registration='VT-SKY2', model='Airbus A320neo',
                         manufacturer='Airbus', total_seats=180,
                         economy_seats=150, business_seats=24, first_seats=6,
                         status='active', manufactured_yr=2020),
                Aircraft(registration='VT-SKY3', model='Boeing 777-300ER',
                         manufacturer='Boeing', total_seats=396,
                         economy_seats=310, business_seats=60, first_seats=26,
                         status='active', manufactured_yr=2016),
                Aircraft(registration='VT-SKY4', model='Airbus A380',
                         manufacturer='Airbus', total_seats=555,
                         economy_seats=420, business_seats=100, first_seats=35,
                         status='maintenance', manufactured_yr=2015),
            ]
            db.session.add_all(planes)

        # ── Routes ──────────────────────────────────────────────
        if not Route.query.first():
            routes = [
                Route(origin='Mumbai', origin_code='BOM',
                      destination='Delhi', destination_code='DEL',
                      distance_km=1148, duration_min=120, base_fare=3500),
                Route(origin='Delhi', destination='Bangalore', origin_code='DEL',
                      destination_code='BLR', distance_km=1750, duration_min=170, base_fare=4200),
                Route(origin='Mumbai', origin_code='BOM',
                      destination='Chennai', destination_code='MAA',
                      distance_km=1338, duration_min=140, base_fare=3800),
                Route(origin='Bangalore', origin_code='BLR',
                      destination='Kolkata', destination_code='CCU',
                      distance_km=1870, duration_min=175, base_fare=4500),
                Route(origin='Delhi', origin_code='DEL',
                      destination='Dubai', destination_code='DXB',
                      distance_km=2194, duration_min=215, base_fare=12000),
                Route(origin='Mumbai', origin_code='BOM',
                      destination='London', destination_code='LHR',
                      distance_km=7191, duration_min=565, base_fare=45000),
            ]
            db.session.add_all(routes)
            db.session.flush()

        # ── Flights ─────────────────────────────────────────────
        if not Flight.query.first():
            routes_db = Route.query.all()
            aircraft_db = Aircraft.query.all()
            statuses = ['scheduled','scheduled','scheduled','on_time','delayed','boarding']
            base = datetime.now().replace(minute=0, second=0, microsecond=0)
            flights = []
            for i, route in enumerate(routes_db):
                for day_offset in range(5):
                    dep = base + timedelta(days=day_offset, hours=(6 + i*2))
                    arr = dep + timedelta(minutes=route.duration_min)
                    ac  = aircraft_db[i % len(aircraft_db)]
                    flights.append(Flight(
                        flight_number = f'SW{100 + i*10 + day_offset}',
                        route_id      = route.id,
                        aircraft_id   = ac.id,
                        departure_time= dep,
                        arrival_time  = arr,
                        gate          = f'G{random.randint(1,20)}',
                        terminal      = str(random.randint(1,3)),
                        status        = random.choice(statuses),
                        economy_fare  = route.base_fare,
                        business_fare = route.base_fare * 2.8,
                        first_fare    = route.base_fare * 5.5,
                    ))
            db.session.add_all(flights)
            db.session.flush()

        # ── Passengers ──────────────────────────────────────────
        if not Passenger.query.first():
            names = [
                ('Aarav','Sharma'),('Priya','Patel'),('Vikram','Singh'),
                ('Ananya','Mehta'),('Rohan','Gupta'),('Deepika','Nair'),
                ('Arjun','Kumar'),('Sneha','Reddy'),('Rahul','Verma'),
                ('Kavya','Joshi'),('Aditya','Rao'),('Pooja','Shah')
            ]
            passengers = []
            for i,(fn,ln) in enumerate(names):
                p = Passenger(
                    first_name=fn, last_name=ln,
                    email=f'{fn.lower()}.{ln.lower()}{i}@email.com',
                    phone=f'9{random.randint(100000000,999999999)}',
                    date_of_birth=date(1985+i, (i%12)+1, 15),
                    gender='Male' if i%2==0 else 'Female',
                    nationality='Indian',
                    passport_number=f'P{random.randint(1000000,9999999)}',
                    passport_expiry=date(2028+(i%5), 6, 30),
                    frequent_flyer_id=f'FF{100000+i}',
                    frequent_flyer_tier=random.choice(['bronze','silver','gold','platinum']),
                    miles_earned=random.randint(0, 150000),
                )
                passengers.append(p)
            db.session.add_all(passengers)
            db.session.flush()

        # ── Bookings ─────────────────────────────────────────────
        if not Booking.query.first():
            passengers_db = Passenger.query.all()
            flights_db    = Flight.query.all()
            bookings = []
            for i, pax in enumerate(passengers_db[:10]):
                fl = flights_db[i % len(flights_db)]
                cabin = random.choice(['economy','business'])
                fare  = fl.economy_fare if cabin == 'economy' else fl.business_fare
                tax   = fare * 0.18
                total = fare + tax
                pnr   = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                b = Booking(
                    pnr=pnr, passenger_id=pax.id, flight_id=fl.id,
                    cabin_class=cabin, seat_number=f'{random.randint(1,30)}{random.choice(list("ABCDEF"))}',
                    fare_amount=fare, taxes=tax, total_amount=total,
                    status=random.choice(['confirmed','confirmed','confirmed','cancelled'])
                )
                bookings.append(b)
            db.session.add_all(bookings)
            db.session.flush()

            # Tickets + Payments
            for b in bookings:
                if b.status != 'cancelled':
                    tn = f'TKT{random.randint(100000000, 999999999)}'
                    db.session.add(Ticket(
                        ticket_number=tn, booking_id=b.id, boarding_pass=False
                    ))
                    tid = f'TXN{random.randint(1000000000, 9999999999)}'
                    db.session.add(Payment(
                        booking_id=b.id, amount=b.total_amount,
                        method=random.choice(['UPI','credit_card','debit_card','netbanking']),
                        transaction_id=tid,
                        status='completed',
                        paid_at=datetime.utcnow(),
                        invoice_number=f'INV-{random.randint(10000,99999)}'
                    ))

        # ── Crew ────────────────────────────────────────────────
        if not CrewMember.query.first():
            crew_data = [
                ('Capt. Rajesh','Kumar','Captain','PIL001'),
                ('FO Sneha','Iyer','First Officer','PIL002'),
                ('Priya','Nair','Purser','CAB001'),
                ('Anjali','Mishra','Cabin Crew','CAB002'),
                ('Ravi','Tiwari','Cabin Crew','CAB003'),
                ('Capt. Suresh','Menon','Captain','PIL003'),
                ('FO Meena','Pillai','First Officer','PIL004'),
                ('Arun','Das','Cabin Crew','CAB004'),
            ]
            crew_list = []
            for fn,ln,role,eid in crew_data:
                c = CrewMember(
                    employee_id=eid, first_name=fn, last_name=ln, role=role,
                    license_number=f'LIC-{eid}',
                    license_expiry=date(2026, 12, 31),
                    email=f'{fn.lower().replace(" ",".")}.{ln.lower()}@skyways.com',
                    phone=f'9{random.randint(100000000,999999999)}',
                    status=random.choice(['available','on_duty']),
                    base_airport='BOM'
                )
                crew_list.append(c)
            db.session.add_all(crew_list)
            db.session.flush()

            # Assign crew to first 5 flights
            flights_db = Flight.query.limit(5).all()
            crew_db    = CrewMember.query.all()
            for fl in flights_db:
                for cm in crew_db[:4]:
                    db.session.add(CrewAssignment(
                        flight_id=fl.id, crew_member_id=cm.id, duty_role=cm.role
                    ))

        # ── Baggage ─────────────────────────────────────────────
        if not Baggage.query.first():
            bookings_db = Booking.query.filter_by(status='confirmed').all()
            for b in bookings_db:
                tag = f'BAG{random.randint(1000000,9999999)}'
                db.session.add(Baggage(
                    tag_number=tag, booking_id=b.id,
                    weight_kg=round(random.uniform(5,32),1),
                    baggage_type=random.choice(['checked','carry_on']),
                    status=random.choice(['checked_in','loaded','arrived']),
                    excess_charge=0
                ))

        # ── Gates ───────────────────────────────────────────────
        if not Gate.query.first():
            for i in range(1,21):
                db.session.add(Gate(
                    gate_number=f'G{i}', terminal=str((i%3)+1),
                    status=random.choice(['available','occupied','available'])
                ))

        # ── Check-in counters ───────────────────────────────────
        if not CheckInCounter.query.first():
            for i in range(1,11):
                db.session.add(CheckInCounter(
                    counter_no=f'C{i:02d}', terminal='1',
                    status=random.choice(['open','open','closed']),
                    agent_name=f'Agent {i}'
                ))

        db.session.commit()
        print("✅ Database initialised with demo data.")


if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from app import create_app
    app = create_app()
    init_db(app)
