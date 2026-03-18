# ✈️ SkyWays — Airline Management System

A full-featured **Flask-based Airline Management System** with 11 modules, dark-themed UI, and SQLite/MySQL support.

---

## 🗂️ Project Structure

```
airline_management_system/
├── app.py                     ← Application factory & entry point
├── config.py                  ← Configuration (dev/prod)
├── requirements.txt           ← Python dependencies
│
├── database/
│   ├── models.py              ← All SQLAlchemy ORM models
│   └── init_db.py             ← DB creation + seed demo data
│
├── modules/                   ← 11 Blueprint modules
│   ├── auth/                  ← Login / logout
│   ├── dashboard/             ← KPI overview + charts
│   ├── reservation/           ← Flight search, booking, cancellation
│   ├── passenger/             ← Passenger CRUD + frequent flyer
│   ├── flight/                ← Scheduling, status updates, live API
│   ├── ticketing/             ← E-ticket & boarding pass generation
│   ├── payment/               ← Payments, invoices, refunds
│   ├── crew/                  ← Crew management & assignment
│   ├── baggage/               ← Baggage check-in & tracking
│   ├── airport/               ← Gate & counter operations
│   ├── reporting/             ← Charts & analytics
│   └── admin/                 ← Users, aircraft, routes
│
├── templates/                 ← Jinja2 HTML templates (per module)
│   ├── base.html              ← Shared sidebar + topbar layout
│   ├── auth/
│   ├── dashboard/
│   ├── reservation/
│   ├── passenger/
│   ├── flight/
│   ├── ticketing/
│   ├── payment/
│   ├── crew/
│   ├── baggage/
│   ├── airport/
│   ├── reporting/
│   └── admin/
│
└── static/
    ├── css/main.css           ← Full dark-theme stylesheet
    └── js/main.js             ← Clock, sidebar toggle, utilities
```

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone <repo-url>
cd airline_management_system
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run (auto-seeds demo data on first launch)
```bash
python app.py
```
Open **http://localhost:5000**

### 3. Default Login
| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | `admin`  | `admin123`|
| Staff | `staff1` | `staff123`|

---

## 🧩 Modules

| Module          | URL Prefix      | Description                                  |
|-----------------|-----------------|----------------------------------------------|
| Dashboard       | `/`             | KPIs, revenue chart, upcoming flights        |
| Reservation     | `/reservation/` | Flight search, booking, cancellation         |
| Passenger       | `/passenger/`   | CRUD, frequent flyer, booking history        |
| Flight          | `/flight/`      | Scheduling, status updates, live JSON API    |
| Ticketing       | `/ticketing/`   | E-ticket issuance, boarding pass             |
| Payment         | `/payment/`     | UPI/Card/Net banking, invoices, refunds      |
| Crew            | `/crew/`        | Crew CRUD, flight assignment                 |
| Baggage         | `/baggage/`     | Check-in, tracking, lost & found             |
| Airport Ops     | `/airport/`     | Gates, check-in counters, passenger check-in |
| Reporting       | `/reporting/`   | Revenue, cabin mix, tier, on-time charts     |
| Admin           | `/admin/`       | Users, aircraft fleet, routes                |

---

## 🗄️ Database Models

| Model            | Description                              |
|------------------|------------------------------------------|
| `User`           | System users (admin/staff)               |
| `Aircraft`       | Fleet — registration, model, seats       |
| `Route`          | Origin/destination pairs + base fare     |
| `Flight`         | Scheduled flights + status               |
| `Passenger`      | Profile, passport, frequent flyer        |
| `Booking`        | PNR, class, seat, fare breakdown         |
| `Ticket`         | E-ticket linked to booking               |
| `Payment`        | Transaction, method, invoice, refund     |
| `CrewMember`     | Pilots & cabin crew                      |
| `CrewAssignment` | Crew→Flight many-to-many                 |
| `Baggage`        | Tag, weight, status tracking             |
| `Gate`           | Airport gates                            |
| `CheckInCounter` | Check-in counters                        |

---

## 🛠️ Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | Python 3.10+ · Flask 3.0            |
| Database    | SQLite (dev) · MySQL (prod ready)   |
| ORM         | SQLAlchemy 2.0 + Flask-SQLAlchemy   |
| Auth        | Flask-Login                         |
| Frontend    | Jinja2 · Vanilla CSS/JS             |
| Charts      | Chart.js 4.4                        |
| Icons       | Font Awesome 6.5                    |
| Fonts       | Syne (display) + DM Sans (body)     |

---

## 🔧 Switching to MySQL

In `config.py`, change:
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost/airline_db'
```
Install: `pip install PyMySQL`

---

## 📊 Optional Enhancements (roadmap)

- [ ] Dynamic AI pricing (scikit-learn / price regression)
- [ ] Email/SMS notifications (Flask-Mail / Twilio)
- [ ] PDF ticket download (ReportLab)
- [ ] GDS integration (Amadeus API)
- [ ] Real-time flight tracking (WebSocket)
- [ ] Chatbot support (OpenAI API)
- [ ] Power BI export endpoint

---

## 🎨 Design

- **Theme**: Midnight aviation dark (navy + electric teal)
- **Fonts**: Syne (headings) · DM Sans (body)
- **Fully responsive** — sidebar collapses on mobile
- **No external CSS framework** — pure custom CSS with CSS variables

---

*Built with ❤️ — SkyWays Airline Management System*
