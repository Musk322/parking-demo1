# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: System Overview & Table Verification
# =====================================================================

from fastapi import APIRouter
from backend.database import query_all, query_one

router = APIRouter(prefix="/api/overview", tags=["System Overview"])

@router.get("/stats")
def get_system_stats():
    total_slots = query_one("SELECT COUNT(*) AS count FROM parking_slot")["count"]
    available_slots = query_one("SELECT COUNT(*) AS count FROM parking_slot WHERE slot_status = 'Available'")["count"]
    occupied_slots = query_one("SELECT COUNT(*) AS count FROM parking_slot WHERE slot_status = 'Occupied'")["count"]
    reserved_slots = query_one("SELECT COUNT(*) AS count FROM parking_slot WHERE slot_status = 'Reserved'")["count"]
    
    total_users = query_one("SELECT COUNT(*) AS count FROM parking_user")["count"]
    total_vehicles = query_one("SELECT COUNT(*) AS count FROM vehicle")["count"]
    
    active_parked = query_one("""
        SELECT COUNT(*) AS count 
        FROM entry_log e 
        LEFT JOIN exit_log x ON x.entry_id = e.entry_id 
        WHERE x.exit_id IS NULL
    """)["count"]
    
    active_passes = query_one("SELECT COUNT(*) AS count FROM visitor_pass WHERE pass_status = 'Issued'")["count"]
    open_violations = query_one("SELECT COUNT(*) AS count FROM violation WHERE violation_status = 'Open'")["count"]
    total_revenue = query_one("SELECT IFNULL(SUM(amount), 0) AS total FROM payment WHERE payment_status = 'Paid'")["total"]

    return {
        "slots": {
            "total": total_slots,
            "available": available_slots,
            "occupied": occupied_slots,
            "reserved": reserved_slots,
            "maintenance": total_slots - (available_slots + occupied_slots + reserved_slots)
        },
        "users": total_users,
        "vehicles": total_vehicles,
        "active_parked": active_parked,
        "active_passes": active_passes,
        "open_violations": open_violations,
        "total_revenue": round(float(total_revenue), 2)
    }

@router.get("/table-counts")
def get_initial_table_counts():
    """Matches Section 5.2 & Appendix A.2 (Table Verification Query - 300 records)"""
    counts = []
    tables = [
        "parking_user", "vehicle", "parking_zone", "parking_slot",
        "reservation", "entry_log", "exit_log", "visitor",
        "visitor_pass", "violation", "payment"
    ]
    total = 0
    for t in tables:
        cnt = query_one(f"SELECT COUNT(*) AS c FROM {t}")["c"]
        total += cnt
        counts.append({"table_name": t, "row_count": cnt})
    return {"tables": counts, "total_records": total}

@router.post("/reset")
def reset_db_endpoint():
    from backend.database import reset_database
    reset_database()
    return {"message": "Database reset to pristine 300 records successfully.", "total_records": 300}
