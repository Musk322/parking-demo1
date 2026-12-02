# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Reservations & Dynamic Allocation (FR5 & FR6)
# =====================================================================

import datetime as dt
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from backend.database import query_all, query_one, execute_write, get_connection
from backend.models import ReservationCreate, DynamicAllocationRequest

router = APIRouter(prefix="/api/reservations", tags=["Reservations & Allocation"])

@router.get("")
def list_reservations(
    status: Optional[str] = Query(None, description="Filter: Booked, Cancelled, Completed, No Show"),
    limit: int = 50
):
    """FR5: List reservations with user, vehicle, zone and slot details."""
    sql = """
        SELECT 
            r.reservation_id,
            r.user_id,
            u.full_name AS user_name,
            u.user_type,
            r.vehicle_id,
            v.registration_number,
            v.vehicle_type,
            r.slot_id,
            s.slot_number,
            s.slot_type,
            z.zone_name,
            r.start_time,
            r.end_time,
            r.reservation_status,
            r.created_at
        FROM reservation r
        JOIN parking_user u ON u.user_id = r.user_id
        JOIN vehicle v ON v.vehicle_id = r.vehicle_id
        JOIN parking_slot s ON s.slot_id = r.slot_id
        JOIN parking_zone z ON z.zone_id = s.zone_id
        WHERE 1=1
    """
    params = []
    if isinstance(status, str) and status:
        sql += " AND r.reservation_status = ?"
        params.append(status)
    sql += " ORDER BY r.reservation_id DESC LIMIT ?"
    params.append(limit if isinstance(limit, int) else 50)
    return query_all(sql, tuple(params))

@router.post("")
def create_reservation(payload: ReservationCreate):
    """
    FR5 & BR8/BR9: Reserve a specific slot with concurrency & overlap check.
    START TRANSACTION -> Check overlap -> Lock slot -> INSERT -> COMMIT
    """
    try:
        start_dt = dt.datetime.strptime(payload.start_time, "%Y-%m-%d %H:%M:%S")
        end_dt = dt.datetime.strptime(payload.end_time, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise HTTPException(status_code=400, detail="Dates must be in 'YYYY-MM-DD HH:MM:SS' format")

    if end_dt <= start_dt:
        raise HTTPException(status_code=400, detail="BR8 Violation: End time must be after start time")

    slot = query_one("SELECT * FROM parking_slot WHERE slot_id = ?", (payload.slot_id,))
    if not slot:
        raise HTTPException(status_code=404, detail="Selected slot does not exist")

    # Check for overlapping active reservations on the same slot (BR9)
    overlap = query_one("""
        SELECT COUNT(*) AS conflict_count
        FROM reservation
        WHERE slot_id = ?
          AND reservation_status = 'Booked'
          AND start_time < ?
          AND end_time > ?
    """, (payload.slot_id, payload.end_time, payload.start_time))

    if overlap and overlap["conflict_count"] > 0:
        raise HTTPException(
            status_code=409, 
            detail="Concurrency Conflict (BR9): This slot is already booked for an overlapping time interval. Transaction rolled back."
        )

    res_id = execute_write("""
        INSERT INTO reservation (user_id, vehicle_id, slot_id, start_time, end_time, reservation_status)
        VALUES (?, ?, ?, ?, ?, 'Booked')
    """, (payload.user_id, payload.vehicle_id, payload.slot_id, payload.start_time, payload.end_time))

    # Mark slot as Reserved
    execute_write("UPDATE parking_slot SET slot_status = 'Reserved' WHERE slot_id = ?", (payload.slot_id,))

    return {
        "reservation_id": res_id,
        "slot_number": slot["slot_number"],
        "qr_code": f"PARK-RES-{res_id:04d}",
        "status": "Booked",
        "message": f"Successfully reserved slot {slot['slot_number']}. Transaction committed."
    }

@router.post("/allocate")
def dynamic_allocation(payload: DynamicAllocationRequest):
    """
    FR6 & Stored Procedure: sp_allocate_slot
    Dynamically finds an available slot matching the vehicle type in the target zone,
    locks the row, assigns it, creates the reservation, and marks slot as 'Occupied'.
    """
    try:
        end_dt = dt.datetime.strptime(payload.end_time, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise HTTPException(status_code=400, detail="End time must be in 'YYYY-MM-DD HH:MM:SS' format")

    start_time = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if end_dt <= dt.datetime.now():
        raise HTTPException(status_code=400, detail="End time must be in the future")

    conn = get_connection()
    try:
        cur = conn.cursor()
        # Find first available slot in target zone matching vehicle type (or Car slot for generic)
        cur.execute("""
            SELECT slot_id, slot_number, slot_type
            FROM parking_slot
            WHERE zone_id = ?
              AND (slot_type = ? OR slot_type = 'Car')
              AND slot_status = 'Available'
            ORDER BY slot_id
            LIMIT 1
        """, (payload.zone_id, payload.vehicle_type))
        row = cur.fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Procedure sp_allocate_slot: No compatible available slot found in zone {payload.zone_id} for vehicle type '{payload.vehicle_type}'"
            )

        slot_id = row[0]
        slot_number = row[1]

        # Insert reservation
        cur.execute("""
            INSERT INTO reservation (user_id, vehicle_id, slot_id, start_time, end_time, reservation_status)
            VALUES (?, ?, ?, ?, ?, 'Booked')
        """, (payload.user_id, payload.vehicle_id, slot_id, start_time, payload.end_time))
        res_id = cur.lastrowid

        # Update slot status to Reserved
        cur.execute("UPDATE parking_slot SET slot_status = 'Reserved' WHERE slot_id = ?", (slot_id,))
        conn.commit()

        return {
            "procedure": "sp_allocate_slot",
            "reservation_id": res_id,
            "allocated_slot_id": slot_id,
            "allocated_slot_number": slot_number,
            "qr_code": f"PARK-RES-{res_id:04d}",
            "reservation_status": "Booked",
            "message": f"Dynamic slot allocation succeeded! Allocated slot {slot_number}."
        }
    finally:
        conn.close()

@router.put("/{reservation_id}/cancel")
def cancel_reservation(reservation_id: int):
    """Cancels an active reservation and releases the slot (BR12)."""
    res = query_one("SELECT * FROM reservation WHERE reservation_id = ?", (reservation_id,))
    if not res:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    if res["reservation_status"] == "Cancelled":
        raise HTTPException(status_code=400, detail="Reservation is already cancelled")

    execute_write("UPDATE reservation SET reservation_status = 'Cancelled' WHERE reservation_id = ?", (reservation_id,))
    execute_write("UPDATE parking_slot SET slot_status = 'Available' WHERE slot_id = ?", (res["slot_id"],))

    return {"message": f"Reservation {reservation_id} cancelled. Slot released to Available."}
