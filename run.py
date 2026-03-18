#!/usr/bin/env python3
"""
SkyWays Airline Management System
==================================
Run with:
    python run.py

First-time setup (creates DB + seed data):
    python run.py --init

Access at: http://localhost:5000
Login:  admin / admin123   (Admin)
        staff1 / staff123  (Staff)
"""

import sys
from app import create_app
from database.init_db import init_db

app = create_app('development')

if '--init' in sys.argv or True:   # Always init if DB is missing
    import os
    if not os.path.exists('airline.db'):
        print("🚀 First run — initialising database...")
        init_db(app)

if __name__ == '__main__':
    print("=" * 50)
    print("  ✈  SkyWays Airline Management System")
    print("=" * 50)
    print("  URL:   http://localhost:5000")
    print("  Admin: admin / admin123")
    print("  Staff: staff1 / staff123")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
