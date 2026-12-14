#!/usr/bin/env python
"""Setup test data for Smart PPE system."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from app import app

with app.app_context():
    from utils.database import init_db
    init_db()

    # Check what's in the database
    import sqlite3
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Check workers table
    cursor.execute("SELECT COUNT(*) FROM workers")
    print(f"Workers in database: {cursor.fetchone()[0]}")

    # Check job_roles table
    cursor.execute("SELECT * FROM job_roles")
    roles = cursor.fetchall()
    print(f"\nJob roles ({len(roles)}):")
    for role in roles:
        print(f"  - {role[1]}: {role[2]}")

    # Check ppe_requirements table
    cursor.execute("SELECT role, COUNT(ppe_item) as count FROM ppe_requirements GROUP BY role")
    role_ppes = cursor.fetchall()
    print(f"\nPPE requirements per role:")
    for role in role_ppes:
        print(f"  - {role[0]}: {role[1]} required items")

    # Check detection_history table
    cursor.execute("SELECT COUNT(*) FROM detection_history")
    print(f"\nDetection history entries: {cursor.fetchone()[0]}")

    conn.close()

print("\n✅ Database setup complete!")