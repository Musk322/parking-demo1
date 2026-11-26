# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Parking Zones & Slots (FR3 & FR4)
# =====================================================================

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from backend.database import query_all, query_one, execute_write
from backend.models import SlotStatusUpdate

router = APIRouter(prefix="/api/zones", tags=["Zones & Slots"])

@router.get("")
def get_all_zones():
    """Lists all 5 parking zones with availability breakdown from current_availability view."""
    return query_all("""
        SELECT 
            z.zone_id,
            z.zone_name,
            z.location,
            z.description,
            COUNT(s.slot_id) AS total_slots,
            SUM(CASE WHEN s.slot_status = 'Available' THEN 1 ELSE 0 END) AS available_slots,
            SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
            SUM(CASE WHEN s.slot_status = 'Reserved' THEN 1 ELSE 0 END) AS reserved_slots,
            SUM(CASE WHEN s.slot_status = 'Maintenance' THEN 1 ELSE 0 END) AS maintenance_slots
        FROM parking_zone z
        LEFT JOIN parking_slot s ON z.zone_id = s.zone_id
        GROUP BY z.zone_id, z.zone_name, z.location, z.description
        ORDER BY z.zone_id
    """)

@router.get("/{zone_id}/slots")
def get_slots_by_zone(
    zone_id: int, 
    slot_type: Optional[str] = Query(None, description="Filter by 'Car', 'Bike', or 'EV'"),
    slot_status: Optional[str] = Query(None, description="Filter by 'Available', 'Occupied', 'Reserved'")
):
    """FR4: Slot Availability Search by Zone and Vehicle Type."""
    sql = """
        SELECT s.slot_id, s.zone_id, z.zone_name, s.slot_number, s.slot_type, s.slot_status
        FROM parking_slot s
        JOIN parking_zone z ON z.zone_id = s.zone_id
        WHERE s.zone_id = ?
    """
    params = [zone_id]
    if isinstance(slot_type, str) and slot_type:
        sql += " AND s.slot_type = ?"
        params.append(slot_type)
    if isinstance(slot_status, str) and slot_status:
        sql += " AND s.slot_status = ?"
        params.append(slot_status)
    sql += " ORDER BY s.slot_id"
    return query_all(sql, tuple(params))

@router.get("/slots/all")
def get_all_slots(
    zone_id: Optional[int] = None,
    slot_type: Optional[str] = None,
    slot_status: Optional[str] = None
):
    sql = """
        SELECT s.slot_id, s.zone_id, z.zone_name, s.slot_number, s.slot_type, s.slot_status
        FROM parking_slot s
        JOIN parking_zone z ON z.zone_id = s.zone_id
        WHERE 1=1
    """
    params = []
    if zone_id:
        sql += " AND s.zone_id = ?"
        params.append(zone_id)
    if slot_type:
        sql += " AND s.slot_type = ?"
        params.append(slot_type)
    if slot_status:
        sql += " AND s.slot_status = ?"
        params.append(slot_status)
    sql += " ORDER BY s.zone_id, s.slot_id"
    return query_all(sql, tuple(params))

@router.put("/slots/{slot_id}/status")
def update_slot_status(slot_id: int, payload: SlotStatusUpdate):
    valid_statuses = ['Available', 'Occupied', 'Reserved', 'Maintenance']
    if payload.slot_status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {valid_statuses}")
    
    slot = query_one("SELECT * FROM parking_slot WHERE slot_id = ?", (slot_id,))
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    
    execute_write("UPDATE parking_slot SET slot_status = ? WHERE slot_id = ?", (payload.slot_status, slot_id))
    return {"message": f"Slot {slot_id} ({slot['slot_number']}) status updated to {payload.slot_status}"}
