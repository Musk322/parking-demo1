# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Gate Entry & Exit Tracking (FR7)
# Procedures: sp_record_entry, sp_record_exit
# Function: fn_duration_minutes
# =====================================================================

import datetime as dt
from fastapi import APIRouter, HTTPException
from backend.database import query_all, query_one, execute_write, get_connection
from backend.models import EntryCreate, ExitCreate
from backend.mongo_service import mongo_service

router = APIRouter(prefix="/api/gates", tags=["Gate Entry & Exit"])

@router.get("/active")
def get_currently_parked():
    """Returns vehicles currently inside parking (entered but not yet exited)."""
    return query_all("""
        SELECT 
            e.entry_id,
            e.entry_time,
            e.gate_name,
            e.reservation_id,
            v.vehicle_id,
            v.registration_number,
            v.vehicle_type,
            u.full_name AS owner_name,
            s.slot_number,
            z.zone_name
        FROM entry_log e
        LEFT JOIN exit_log x ON x.entry_id = e.entry_id
        JOIN vehicle v ON v.vehicle_id = e.vehicle_id
        JOIN parking_user u ON u.user_id = v.user_id
        LEFT JOIN reservation r ON r.reservation_id = e.reservation_id
        LEFT JOIN parking_slot s ON s.slot_id = r.slot_id
        LEFT JOIN parking_zone z ON z.zone_id = s.zone_id
        WHERE x.exit_id IS NULL
        ORDER BY e.entry_time DESC
    """)

@router.get("/history")
def get_movement_history(limit: int = 50):
    """Returns past entry and exit movements with calculated duration."""
    rows = query_all("""
        SELECT 
            e.entry_id,
            e.entry_time,
            x.exit_time,
            e.gate_name,
            v.registration_number,
            v.vehicle_type,
            u.full_name AS user_name,
            s.slot_number,
            z.zone_name
        FROM entry_log e
        LEFT JOIN exit_log x ON x.entry_id = e.entry_id
        JOIN vehicle v ON v.vehicle_id = e.vehicle_id
        JOIN parking_user u ON u.user_id = v.user_id
        LEFT JOIN reservation r ON r.reservation_id = e.reservation_id
        LEFT JOIN parking_slot s ON s.slot_id = r.slot_id
        LEFT JOIN parking_zone z ON z.zone_id = s.zone_id
        ORDER BY e.entry_id DESC
        LIMIT ?
    """, (limit,))

    for r in rows:
        if r.get("entry_time") and r.get("exit_time"):
            try:
                t1 = dt.datetime.strptime(str(r["entry_time"]).split(".")[0], "%Y-%m-%d %H:%M:%S")
                t2 = dt.datetime.strptime(str(r["exit_time"]).split(".")[0], "%Y-%m-%d %H:%M:%S")
                diff = int((t2 - t1).total_seconds() // 60)
                r["duration_minutes"] = max(1, diff)
            except Exception:
                r["duration_minutes"] = None
        else:
            r["duration_minutes"] = None
    return rows

@router.post("/entry")
def record_vehicle_entry(payload: EntryCreate):
    """
    FR7 & Procedure: sp_record_entry
    Records vehicle entry at a designated gate, associates with reservation if provided,
    and publishes an event to MongoDB NoSQL store.
    """
    veh = query_one("SELECT * FROM vehicle WHERE vehicle_id = ?", (payload.vehicle_id,))
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # Verify vehicle is not already inside
    already_inside = query_one("""
        SELECT e.entry_id 
        FROM entry_log e 
        LEFT JOIN exit_log x ON x.entry_id = e.entry_id 
        WHERE e.vehicle_id = ? AND x.exit_id IS NULL
    """, (payload.vehicle_id,))
    if already_inside:
        raise HTTPException(status_code=400, detail=f"Vehicle {veh['registration_number']} is already marked as parked inside.")

    slot_info = None
    zone_name = "General"
    if payload.reservation_id:
        res = query_one("""
            SELECT r.*, s.slot_number, z.zone_name 
            FROM reservation r
            JOIN parking_slot s ON s.slot_id = r.slot_id
            JOIN parking_zone z ON z.zone_id = s.zone_id
            WHERE r.reservation_id = ?
        """, (payload.reservation_id,))
        if res:
            slot_info = res["slot_number"]
            zone_name = res["zone_name"]
            execute_write("UPDATE parking_slot SET slot_status = 'Occupied' WHERE slot_id = ?", (res["slot_id"],))

    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry_id = execute_write("""
        INSERT INTO entry_log (reservation_id, vehicle_id, entry_time, gate_name)
        VALUES (?, ?, ?, ?)
    """, (payload.reservation_id, payload.vehicle_id, now_str, payload.gate_name))

    # Also log to MongoDB NoSQL event stream (Chapter 9)
    try:
        mongo_service.insert_event({
            "vehicle_reg": veh["registration_number"],
            "zone": zone_name,
            "event_type": "entry",
            "gate": payload.gate_name,
            "timestamp": dt.datetime.utcnow().isoformat() + "Z",
            "tags": [veh["vehicle_type"].lower(), "campus_entry"],
            "verified": True,
            "metadata": {"entry_id": entry_id, "slot": slot_info}
        })
    except Exception as e:
        print(f"[Notice] MongoDB logging: {e}")

    return {
        "procedure": "sp_record_entry",
        "entry_id": entry_id,
        "vehicle_reg": veh["registration_number"],
        "gate": payload.gate_name,
        "entry_time": now_str,
        "slot_number": slot_info,
        "message": f"Entry verified for {veh['registration_number']} at {payload.gate_name}."
    }

@router.post("/exit")
def record_vehicle_exit(payload: ExitCreate):
    """
    FR7 & Procedure: sp_record_exit
    Function: fn_duration_minutes
    Logs vehicle exit, calculates duration, releases parking slot, and records MongoDB event.
    """
    entry = query_one("""
        SELECT e.*, v.registration_number, v.vehicle_type, r.slot_id, r.reservation_id, z.zone_name
        FROM entry_log e
        JOIN vehicle v ON v.vehicle_id = e.vehicle_id
        LEFT JOIN reservation r ON r.reservation_id = e.reservation_id
        LEFT JOIN parking_slot s ON s.slot_id = r.slot_id
        LEFT JOIN parking_zone z ON z.zone_id = s.zone_id
        WHERE e.entry_id = ?
    """, (payload.entry_id,))

    if not entry:
        raise HTTPException(status_code=404, detail="Entry log record not found")

    # Check if already exited
    already_exited = query_one("SELECT * FROM exit_log WHERE entry_id = ?", (payload.entry_id,))
    if already_exited:
        raise HTTPException(status_code=400, detail="Vehicle has already exited on record.")

    now_dt = dt.datetime.now()
    now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")

    # Calculate duration using simulated fn_duration_minutes
    entry_dt = dt.datetime.strptime(str(entry["entry_time"]).split(".")[0], "%Y-%m-%d %H:%M:%S")
    duration_mins = max(1, int((now_dt - entry_dt).total_seconds() // 60))
    # Standard parking fee: ₹30/hour or fraction
    hours = max(1, (duration_mins + 59) // 60)
    fee = hours * 30.0

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO exit_log (entry_id, exit_time) VALUES (?, ?)", (payload.entry_id, now_str))
        exit_id = cur.lastrowid

        res_id = payload.reservation_id or entry.get("reservation_id")
        slot_released = None
        if res_id:
            cur.execute("UPDATE reservation SET reservation_status = 'Completed' WHERE reservation_id = ?", (res_id,))
            if entry.get("slot_id"):
                cur.execute("UPDATE parking_slot SET slot_status = 'Available' WHERE slot_id = ?", (entry["slot_id"],))
                slot_released = entry["slot_id"]

        conn.commit()
    finally:
        conn.close()

    # Log exit event to MongoDB
    try:
        mongo_service.insert_event({
            "vehicle_reg": entry["registration_number"],
            "zone": entry.get("zone_name") or "General",
            "event_type": "exit",
            "gate": "Exit Gate",
            "timestamp": dt.datetime.utcnow().isoformat() + "Z",
            "tags": [entry["vehicle_type"].lower(), "campus_exit"],
            "verified": True,
            "metadata": {"entry_id": payload.entry_id, "duration_minutes": duration_mins, "fee": fee}
        })
    except Exception as e:
        print(f"[Notice] MongoDB logging: {e}")

    return {
        "procedure": "sp_record_exit",
        "function": "fn_duration_minutes",
        "exit_id": exit_id,
        "vehicle_reg": entry["registration_number"],
        "duration_minutes": duration_mins,
        "parking_fee": fee,
        "slot_released": slot_released,
        "message": f"Exit completed for {entry['registration_number']}. Duration: {duration_mins} mins. Fee: ₹{fee:.2f}."
    }
