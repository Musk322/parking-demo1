# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Database Engine: SQLite Zero-Config + MySQL Support
# =====================================================================

import os
import sqlite3
import datetime as dt
from typing import List, Dict, Any, Optional

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_parking.db")
USE_MYSQL = os.environ.get("USE_MYSQL", "false").lower() == "true"
MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
MYSQL_USER = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "smart_parking")

def get_connection():
    if USE_MYSQL:
        try:
            import mysql.connector
            return mysql.connector.connect(
                host=MYSQL_HOST,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=MYSQL_DATABASE
            )
        except Exception as e:
            print(f"[Warning] MySQL connection failed ({e}), falling back to SQLite.")
    
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def query_all(sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if hasattr(cur, "description") and cur.description:
            columns = [col[0] for col in cur.description]
            rows = cur.fetchall()
            return [dict(zip(columns, row)) for row in rows]
        return []
    finally:
        conn.close()

def query_one(sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
    rows = query_all(sql, params)
    return rows[0] if rows else None

def execute_write(sql: str, params: tuple = ()) -> int:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def init_db():
    conn = get_connection()
    try:
        cur = conn.cursor()
        # 1. parking_user
        cur.execute("""
            CREATE TABLE IF NOT EXISTS parking_user (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                user_type TEXT CHECK(user_type IN ('student', 'employee', 'resident', 'security_staff', 'admin')) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # 2. vehicle
        cur.execute("""
            CREATE TABLE IF NOT EXISTS vehicle (
                vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                registration_number TEXT NOT NULL UNIQUE,
                vehicle_type TEXT CHECK(vehicle_type IN ('Car', 'Bike', 'EV')) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES parking_user(user_id) ON DELETE CASCADE
            )
        """)
        # 3. parking_zone
        cur.execute("""
            CREATE TABLE IF NOT EXISTS parking_zone (
                zone_id INTEGER PRIMARY KEY AUTOINCREMENT,
                zone_name TEXT NOT NULL UNIQUE,
                location TEXT NOT NULL,
                description TEXT
            )
        """)
        # 4. parking_slot
        cur.execute("""
            CREATE TABLE IF NOT EXISTS parking_slot (
                slot_id INTEGER PRIMARY KEY AUTOINCREMENT,
                zone_id INTEGER NOT NULL,
                slot_number TEXT NOT NULL,
                slot_type TEXT CHECK(slot_type IN ('Car', 'Bike', 'EV')) NOT NULL,
                slot_status TEXT CHECK(slot_status IN ('Available', 'Occupied', 'Reserved', 'Maintenance')) DEFAULT 'Available',
                FOREIGN KEY (zone_id) REFERENCES parking_zone(zone_id) ON DELETE CASCADE,
                UNIQUE(zone_id, slot_number)
            )
        """)
        # 5. reservation
        cur.execute("""
            CREATE TABLE IF NOT EXISTS reservation (
                reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                vehicle_id INTEGER NOT NULL,
                slot_id INTEGER NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME NOT NULL,
                reservation_status TEXT CHECK(reservation_status IN ('Booked', 'Cancelled', 'Completed', 'No Show')) DEFAULT 'Booked',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES parking_user(user_id) ON DELETE CASCADE,
                FOREIGN KEY (vehicle_id) REFERENCES vehicle(vehicle_id) ON DELETE CASCADE,
                FOREIGN KEY (slot_id) REFERENCES parking_slot(slot_id) ON DELETE CASCADE,
                CHECK (end_time > start_time)
            )
        """)
        # 6. entry_log
        cur.execute("""
            CREATE TABLE IF NOT EXISTS entry_log (
                entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                reservation_id INTEGER NULL,
                vehicle_id INTEGER NOT NULL,
                entry_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                gate_name TEXT NOT NULL DEFAULT 'Main Gate',
                FOREIGN KEY (reservation_id) REFERENCES reservation(reservation_id) ON DELETE SET NULL,
                FOREIGN KEY (vehicle_id) REFERENCES vehicle(vehicle_id) ON DELETE CASCADE
            )
        """)
        # 7. exit_log
        cur.execute("""
            CREATE TABLE IF NOT EXISTS exit_log (
                exit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_id INTEGER NOT NULL UNIQUE,
                exit_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (entry_id) REFERENCES entry_log(entry_id) ON DELETE CASCADE
            )
        """)
        # 8. visitor
        cur.execute("""
            CREATE TABLE IF NOT EXISTS visitor (
                visitor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                organization TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # 9. visitor_pass
        cur.execute("""
            CREATE TABLE IF NOT EXISTS visitor_pass (
                pass_id INTEGER PRIMARY KEY AUTOINCREMENT,
                visitor_id INTEGER NOT NULL,
                zone_id INTEGER NOT NULL,
                valid_from DATETIME NOT NULL,
                valid_until DATETIME NOT NULL,
                pass_status TEXT CHECK(pass_status IN ('Issued', 'Used', 'Expired', 'Cancelled')) DEFAULT 'Issued',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (visitor_id) REFERENCES visitor(visitor_id) ON DELETE CASCADE,
                FOREIGN KEY (zone_id) REFERENCES parking_zone(zone_id) ON DELETE CASCADE,
                CHECK (valid_until > valid_from)
            )
        """)
        # 10. violation
        cur.execute("""
            CREATE TABLE IF NOT EXISTS violation (
                violation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                violation_type TEXT NOT NULL,
                details TEXT,
                violation_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                fine_amount REAL NOT NULL DEFAULT 0.0,
                violation_status TEXT CHECK(violation_status IN ('Open', 'Resolved', 'Waived')) DEFAULT 'Open',
                FOREIGN KEY (vehicle_id) REFERENCES vehicle(vehicle_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES parking_user(user_id) ON DELETE CASCADE,
                CHECK (fine_amount >= 0)
            )
        """)
        # 11. payment
        cur.execute("""
            CREATE TABLE IF NOT EXISTS payment (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                violation_id INTEGER NULL,
                reservation_id INTEGER NULL,
                amount REAL NOT NULL,
                paid_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                payment_status TEXT CHECK(payment_status IN ('Paid', 'Pending', 'Failed')) DEFAULT 'Paid',
                FOREIGN KEY (violation_id) REFERENCES violation(violation_id) ON DELETE SET NULL,
                FOREIGN KEY (reservation_id) REFERENCES reservation(reservation_id) ON DELETE SET NULL,
                CHECK (amount >= 0)
            )
        """)

        # Create Views
        cur.execute("""
            CREATE VIEW IF NOT EXISTS v_current_availability AS
            SELECT 
                z.zone_id,
                z.zone_name,
                COUNT(s.slot_id) AS total_slots,
                SUM(CASE WHEN s.slot_status = 'Available' THEN 1 ELSE 0 END) AS available_slots,
                SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
                SUM(CASE WHEN s.slot_status = 'Reserved' THEN 1 ELSE 0 END) AS reserved_slots,
                SUM(CASE WHEN s.slot_status = 'Maintenance' THEN 1 ELSE 0 END) AS maintenance_slots
            FROM parking_zone z
            LEFT JOIN parking_slot s ON z.zone_id = s.zone_id
            GROUP BY z.zone_id, z.zone_name
        """)
        cur.execute("CREATE VIEW IF NOT EXISTS current_availability AS SELECT * FROM v_current_availability")

        # Check if seed data is needed
        cur.execute("SELECT COUNT(*) FROM parking_zone")
        count = cur.fetchone()[0]
        if count == 0:
            seed_initial_300_records(conn)

        conn.commit()
    finally:
        conn.close()

def seed_initial_300_records(conn):
    cur = conn.cursor()
    # 5 Zones
    zones = [
        (1, 'Academic Block', 'North Campus', 'Faculty, staff, and student general parking'),
        (2, 'Administration', 'Central Campus', 'Administrative block and visitor parking'),
        (3, 'Residence', 'East Campus', 'Hostels and campus resident parking zone'),
        (4, 'Sports Complex', 'West Campus', 'Sports complex, gym, and arena parking'),
        (5, 'Library Block', 'South Campus', 'Central library and study center parking')
    ]
    cur.executemany("INSERT INTO parking_zone (zone_id, zone_name, location, description) VALUES (?, ?, ?, ?)", zones)

    # 30 Users
    users = []
    user_types = ['student']*10 + ['employee']*8 + ['resident']*6 + ['security_staff']*3 + ['admin']*3
    for i in range(1, 31):
        users.append((i, f"Demo User {i:02d}", f"user{i:02d}@example.com", f"980000{i:04d}", user_types[i-1]))
    cur.executemany("INSERT INTO parking_user (user_id, full_name, email, phone, user_type) VALUES (?, ?, ?, ?, ?)", users)

    # 30 Vehicles
    vehicles = []
    vtypes = ['Bike', 'Car', 'Bike', 'Car', 'Bike', 'Car', 'Bike', 'Car', 'Bike', 'Car',
              'Bike', 'Car', 'EV',   'Car', 'Bike', 'Car', 'EV',   'Car', 'Bike', 'Car',
              'EV',   'Car', 'Bike', 'Car', 'Bike', 'Car', 'Bike', 'Car', 'EV',   'Car']
    for i in range(1, 31):
        vehicles.append((i, i, f"DEMO-{i:04d}", vtypes[i-1]))
    cur.executemany("INSERT INTO vehicle (vehicle_id, user_id, registration_number, vehicle_type) VALUES (?, ?, ?, ?)", vehicles)

    # 85 Slots (17 slots per zone: S01 to S17)
    slots = []
    slot_id = 1
    slot_type_pattern = ['Bike', 'Car', 'Bike', 'Car', 'EV', 'Car', 'Bike', 'Car', 'Bike', 'Car', 'Bike', 'Car', 'EV', 'Car', 'Bike', 'Car', 'Car']
    for z in range(1, 6):
        for s in range(1, 18):
            stype = slot_type_pattern[s-1]
            status = 'Available'
            slots.append((slot_id, z, f"S{s:02d}", stype, status))
            slot_id += 1
    cur.executemany("INSERT INTO parking_slot (slot_id, zone_id, slot_number, slot_type, slot_status) VALUES (?, ?, ?, ?, ?)", slots)

    # 40 Reservations (30 Completed, 10 No Show)
    reservations = []
    for i in range(1, 31):
        start = f"2026-11-14 {8 + (i//3):02d}:{(i%3)*20:02d}:00"
        end = f"2026-11-14 {10 + (i//3):02d}:{(i%3)*20:02d}:00"
        slot = i if i <= 30 else 30
        reservations.append((i, i, i, slot, start, end, 'Completed'))
    # 10 No Show
    for j in range(31, 41):
        u = j - 30
        start = f"2026-11-15 {9 + ((j-31)//3):02d}:{((j-31)%3)*20:02d}:00"
        end = f"2026-11-15 {11 + ((j-31)//3):02d}:{((j-31)%3)*20:02d}:00"
        slot = 10 + j
        reservations.append((j, u, u, slot, start, end, 'No Show'))
    cur.executemany("INSERT INTO reservation (reservation_id, user_id, vehicle_id, slot_id, start_time, end_time, reservation_status) VALUES (?, ?, ?, ?, ?, ?, ?)", reservations)

    # 30 Entry logs
    entries = []
    gates = ['Main Gate', 'North Gate', 'East Gate', 'West Gate']
    for i in range(1, 31):
        entry_time = f"2026-11-14 {8 + (i//3):02d}:{(i%3)*20 + 2:02d}:00"
        entries.append((i, i, i, entry_time, gates[i % 4]))
    cur.executemany("INSERT INTO entry_log (entry_id, reservation_id, vehicle_id, entry_time, gate_name) VALUES (?, ?, ?, ?, ?)", entries)

    # 25 Exit logs
    exits = []
    for i in range(1, 26):
        exit_time = f"2026-11-14 {10 + (i//3):02d}:{(i%3)*20 - 1:02d}:00"
        exits.append((i, i, exit_time))
    cur.executemany("INSERT INTO exit_log (exit_id, entry_id, exit_time) VALUES (?, ?, ?)", exits)

    # 10 Visitors
    visitors = []
    orgs = ['Guest - Deloitte', 'Guest - Microsoft', 'Guest - TCS', 'Guest - KPMG', 'Guest - EY',
            'Parent - Academic Meet', 'Vendor - Tech Supply', 'Auditor - ISO Quality', 'Guest Speaker - Seminar', 'Inspector - UGC Board']
    for i in range(1, 11):
        visitors.append((i, f"Visitor {i:02d}", f"988800{i:04d}", orgs[i-1]))
    cur.executemany("INSERT INTO visitor (visitor_id, full_name, phone, organization) VALUES (?, ?, ?, ?)", visitors)

    # 10 Visitor passes
    passes = []
    pass_statuses = ['Used', 'Used', 'Used', 'Used', 'Used', 'Issued', 'Issued', 'Issued', 'Expired', 'Cancelled']
    for i in range(1, 11):
        zone_id = (i % 5) + 1
        valid_from = f"2026-11-14 {8 + (i//2):02d}:00:00"
        valid_until = f"2026-11-14 {17 + (i//2):02d}:00:00"
        passes.append((i, i, zone_id, valid_from, valid_until, pass_statuses[i-1]))
    cur.executemany("INSERT INTO visitor_pass (pass_id, visitor_id, zone_id, valid_from, valid_until, pass_status) VALUES (?, ?, ?, ?, ?, ?)", passes)

    # 20 Violations (10 initial + 10 repeats for Query 5.5)
    violations = []
    vio_types = ['Overstay', 'Improper Parking', 'Overstay', 'Improper Parking', 'Overstay',
                 'Overstay', 'Improper Parking', 'Overstay', 'Improper Parking', 'Overstay',
                 'Improper Parking', 'Overstay', 'Improper Parking', 'Overstay', 'Improper Parking',
                 'Unauthorized', 'Overstay', 'Blocking Exit', 'Overstay', 'Improper Parking']
    fines = [300.0, 200.0, 300.0, 200.0, 300.0, 300.0, 200.0, 300.0, 200.0, 300.0,
             200.0, 300.0, 200.0, 300.0, 200.0, 500.0, 300.0, 500.0, 300.0, 200.0]
    statuses = ['Resolved']*15 + ['Open']*5
    for i in range(1, 21):
        u_v = ((i - 1) % 10) + 1  # vehicles 1-10 have 2 violations each!
        v_time = f"2026-11-{12 + (i//8):02d} {10 + (i%8):02d}:00:00"
        violations.append((i, u_v, u_v, vio_types[i-1], f"Observed parking violation code {i:02d}", v_time, fines[i-1], statuses[i-1]))
    cur.executemany("INSERT INTO violation (violation_id, vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", violations)

    # 15 Payments (linked to first 15 violations)
    payments = []
    for i in range(1, 16):
        pay_time = f"2026-11-{12 + (i//8):02d} {11 + (i%8):02d}:30:00"
        payments.append((i, i, None, fines[i-1], pay_time, 'Paid'))
    cur.executemany("INSERT INTO payment (payment_id, violation_id, reservation_id, amount, paid_at, payment_status) VALUES (?, ?, ?, ?, ?, ?)", payments)

    print("[Database] Seeded 300 records successfully across all 11 tables.")

def reset_database():
    """Wipes and re-seeds the pristine initial 300 records."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        tables = [
            "payment", "violation", "visitor_pass", "visitor",
            "exit_log", "entry_log", "reservation", "parking_slot",
            "parking_zone", "vehicle", "parking_user"
        ]
        for t in tables:
            cur.execute(f"DELETE FROM {t}")
        seed_initial_300_records(conn)
        conn.commit()
        print("[Database] Database reset to pristine 300 initial records.")
    finally:
        conn.close()
