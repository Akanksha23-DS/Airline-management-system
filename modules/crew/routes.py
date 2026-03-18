from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from database.models import db, CrewMember, CrewAssignment, Flight
from datetime import datetime, date

crew_bp = Blueprint('crew', __name__)

@crew_bp.route('/')
@login_required
def index():
    role_filter = request.args.get('role','')
    status_filter = request.args.get('status','')
    query = CrewMember.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if status_filter:
        query = query.filter_by(status=status_filter)
    crew = query.order_by(CrewMember.last_name).all()
    roles = db.session.query(CrewMember.role).distinct().all()
    return render_template('crew/index.html', crew=crew,
                           roles=[r[0] for r in roles],
                           role_filter=role_filter,
                           status_filter=status_filter)

@crew_bp.route('/add', methods=['GET','POST'])
@login_required
def add():
    if request.method == 'POST':
        exp_str = request.form.get('license_expiry','')
        try:
            exp = datetime.strptime(exp_str,'%Y-%m-%d').date() if exp_str else None
        except ValueError:
            exp = None
        c = CrewMember(
            employee_id   = request.form.get('employee_id'),
            first_name    = request.form.get('first_name'),
            last_name     = request.form.get('last_name'),
            role          = request.form.get('role'),
            license_number= request.form.get('license_number',''),
            license_expiry= exp,
            phone         = request.form.get('phone',''),
            email         = request.form.get('email',''),
            base_airport  = request.form.get('base_airport',''),
            status        = 'available',
        )
        db.session.add(c)
        db.session.commit()
        flash(f'Crew member {c.full_name} added.', 'success')
        return redirect(url_for('crew.index'))
    return render_template('crew/add.html')

@crew_bp.route('/<int:crew_id>')
@login_required
def detail(crew_id):
    member      = CrewMember.query.get_or_404(crew_id)
    assignments = CrewAssignment.query.filter_by(crew_member_id=crew_id)\
                     .order_by(CrewAssignment.assigned_at.desc()).all()
    return render_template('crew/detail.html', member=member, assignments=assignments)

@crew_bp.route('/assign', methods=['GET','POST'])
@login_required
def assign():
    crew    = CrewMember.query.filter_by(status='available').all()
    flights = Flight.query.filter(Flight.departure_time >= datetime.utcnow())\
                    .order_by(Flight.departure_time).limit(30).all()
    if request.method == 'POST':
        flight_id     = int(request.form.get('flight_id'))
        crew_ids      = request.form.getlist('crew_ids')
        for cid in crew_ids:
            existing = CrewAssignment.query.filter_by(
                flight_id=flight_id, crew_member_id=int(cid)
            ).first()
            if not existing:
                cm = CrewMember.query.get(int(cid))
                db.session.add(CrewAssignment(
                    flight_id=flight_id,
                    crew_member_id=int(cid),
                    duty_role=cm.role if cm else 'Cabin Crew'
                ))
                if cm:
                    cm.status = 'on_duty'
        db.session.commit()
        flash('Crew assigned to flight.', 'success')
        return redirect(url_for('crew.index'))
    return render_template('crew/assign.html', crew=crew, flights=flights)
