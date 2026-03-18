from flask import Flask
from flask_login import LoginManager
from config import config
from database.models import db, User
from datetime import datetime
import os


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_globals():
        return dict(now=datetime.now)

    from modules.auth.routes        import auth_bp
    from modules.reservation.routes import reservation_bp
    from modules.passenger.routes   import passenger_bp
    from modules.flight.routes      import flight_bp
    from modules.ticketing.routes   import ticketing_bp
    from modules.payment.routes     import payment_bp
    from modules.crew.routes        import crew_bp
    from modules.baggage.routes     import baggage_bp
    from modules.airport.routes     import airport_bp
    from modules.reporting.routes   import reporting_bp
    from modules.admin.routes       import admin_bp
    from modules.dashboard.routes   import dashboard_bp
    from modules.customer.routes    import customer_bp

    app.register_blueprint(auth_bp,        url_prefix='/auth')
    app.register_blueprint(dashboard_bp,   url_prefix='/')
    app.register_blueprint(reservation_bp, url_prefix='/reservation')
    app.register_blueprint(passenger_bp,   url_prefix='/passenger')
    app.register_blueprint(flight_bp,      url_prefix='/flight')
    app.register_blueprint(ticketing_bp,   url_prefix='/ticketing')
    app.register_blueprint(payment_bp,     url_prefix='/payment')
    app.register_blueprint(crew_bp,        url_prefix='/crew')
    app.register_blueprint(baggage_bp,     url_prefix='/baggage')
    app.register_blueprint(airport_bp,     url_prefix='/airport')
    app.register_blueprint(reporting_bp,   url_prefix='/reporting')
    app.register_blueprint(admin_bp,       url_prefix='/admin')
    app.register_blueprint(customer_bp,    url_prefix='/portal')

    return app


if __name__ == '__main__':
    from database.init_db import init_db
    app = create_app('development')
    if not os.path.exists('airline.db'):
        print("First run — creating database...")
        init_db(app)
    app.run(debug=True, host='0.0.0.0', port=5000)
