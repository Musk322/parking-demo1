# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Visitor Pass Management (FR8)
# =====================================================================

import datetime as dt
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from backend.database import query_all, query_one, execute_write
from backend.models import VisitorCreate, VisitorPassCreate
from backend.mongo_service import mongo_service

router = APIRouter(prefix="/api/visitors", tags=["Visitor Management"])

@router.get("")
def list_visitors():
    """FR8: List all registered visitors."""
    return query_all("SELECT * FROM visitor ORDER BY visitor_id DESC")

@router.post("")
def register_visitor(payload: VisitorCreate):
    """FR8: Register a visitor."""
    vid = execute_write("""
        INSERT INTO visitor (full_name, phone, organization)
        VALUES (?, ?, ?)
    """, (payload.full_name, payload.phone, payload.organization))
    return {"visitor_id": vid, "message": f"Visitor {payload.full_name} registered successfully."}

@router.get("/passes")
def list_visitor_passes(status: Optional[str] = Query(None)):
    """FR8: List temporary visitor passes."""
    sql = """
        SELECT 
            p.pass_id,
            p.visitor_id,
            v.full_name AS visitor_name,
            v.phone AS visitor_phone,
            v.organization,
            p.zone_id,
            z.zone_name,
            p.valid_from,
            p.valid_until,
            p.pass_status,
            p.created_at
        FROM visitor_pass p
        JOIN visitor v ON v.visitor_id = p.visitor_id
        JOIN parking_zone z ON z.zone_id = p.zone_id
        WHERE 1=1
    """
    params = []
    if isinstance(status, str) and status:
        sql += " AND p.pass_status = ?"
        params.append(status)
    sql += " ORDER BY p.pass_id DESC"
    return query_all(sql, tuple(params))

@router.post("/passes")
def issue_visitor_pass(payload: VisitorPassCreate):
    """
    FR8 & Business Rule BR10: Issue a temporary parking pass for a visitor.
    Validates date range (valid_until > valid_from).
    """
    try:
        from_dt = dt.datetime.strptime(payload.valid_from, "%Y-%m-%d %H:%M:%S")
        until_dt = dt.datetime.strptime(payload.valid_until, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise HTTPException(status_code=400, detail="Dates must be in 'YYYY-MM-DD HH:MM:SS' format")

    if until_dt <= from_dt:
        raise HTTPException(status_code=400, detail="Validity check failed: valid_until must be after valid_from")

    visitor = query_one("SELECT * FROM visitor WHERE visitor_id = ?", (payload.visitor_id,))
    if not visitor:
        raise HTTPException(status_code=404, detail="Visitor not found")

    zone = query_one("SELECT * FROM parking_zone WHERE zone_id = ?", (payload.zone_id,))
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")

    pass_id = execute_write("""
        INSERT INTO visitor_pass (visitor_id, zone_id, valid_from, valid_until, pass_status)
        VALUES (?, ?, ?, ?, 'Issued')
    """, (payload.visitor_id, payload.zone_id, payload.valid_from, payload.valid_until))

    return {
        "pass_id": pass_id,
        "visitor_name": visitor["full_name"],
        "zone_name": zone["zone_name"],
        "status": "Issued",
        "message": f"Visitor Pass #{pass_id:04d} issued for {visitor['full_name']} in {zone['zone_name']}."
    }

@router.put("/passes/{pass_id}/status")
def update_pass_status(pass_id: int, status: str = Query(..., pattern="^(Used|Expired|Cancelled|Issued)$")):
    p = query_one("""
        SELECT p.*, v.full_name AS visitor_name, z.zone_name
        FROM visitor_pass p
        JOIN visitor v ON v.visitor_id = p.visitor_id
        JOIN parking_zone z ON z.zone_id = p.zone_id
        WHERE p.pass_id = ?
    """, (pass_id,))
    if not p:
        raise HTTPException(status_code=404, detail="Pass not found")

    execute_write("UPDATE visitor_pass SET pass_status = ? WHERE pass_id = ?", (status, pass_id))

    try:
        ev_type = "exit" if status == "Expired" else ("entry" if status == "Used" else "visitor_update")
        mongo_service.insert_event({
            "vehicle_reg": f"VIS-PASS-{pass_id:04d}",
            "zone": p["zone_name"],
            "event_type": ev_type,
            "gate": "Visitor Gate",
            "timestamp": dt.datetime.utcnow().isoformat() + "Z",
            "tags": ["visitor", status.lower(), "qr_verified"],
            "verified": True,
            "metadata": {"pass_id": pass_id, "visitor": p["visitor_name"], "status": status}
        })
    except Exception:
        pass

    return {"pass_id": pass_id, "status": status, "message": f"Pass #{pass_id:04d} ({p['visitor_name']}) updated to {status}."}
