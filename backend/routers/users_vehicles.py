# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Users & Vehicles (FR1 & FR2)
# =====================================================================

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from backend.database import query_all, query_one, execute_write
from backend.models import UserCreate, VehicleCreate

router = APIRouter(prefix="/api/users", tags=["Users & Vehicles"])

@router.get("")
def list_users(user_type: Optional[str] = Query(None)):
    """FR1: List registered users with vehicle count."""
    sql = """
        SELECT 
            u.user_id,
            u.full_name,
            u.email,
            u.phone,
            u.user_type,
            u.created_at,
            COUNT(v.vehicle_id) AS vehicle_count
        FROM parking_user u
        LEFT JOIN vehicle v ON v.user_id = u.user_id
        WHERE 1=1
    """
    params = []
    if isinstance(user_type, str) and user_type:
        sql += " AND u.user_type = ?"
        params.append(user_type)
    sql += " GROUP BY u.user_id ORDER BY u.user_id"
    return query_all(sql, tuple(params))

@router.post("")
def create_user(payload: UserCreate):
    """FR1: Register a new user."""
    valid_types = ['student', 'employee', 'resident', 'security_staff', 'admin']
    if payload.user_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid user type. Allowed: {valid_types}")
    
    existing = query_one("SELECT * FROM parking_user WHERE email = ?", (payload.email,))
    if existing:
        raise HTTPException(status_code=400, detail="User with this email already exists")

    uid = execute_write("""
        INSERT INTO parking_user (full_name, email, phone, user_type)
        VALUES (?, ?, ?, ?)
    """, (payload.full_name, payload.email, payload.phone, payload.user_type))
    
    return {"user_id": uid, "message": "User registered successfully"}

@router.get("/vehicles/all")
def list_vehicles(vehicle_type: Optional[str] = None):
    """FR2: List all registered vehicles with their owners."""
    sql = """
        SELECT 
            v.vehicle_id,
            v.registration_number,
            v.vehicle_type,
            v.created_at,
            u.user_id,
            u.full_name AS owner_name,
            u.email AS owner_email,
            u.user_type AS owner_role
        FROM vehicle v
        JOIN parking_user u ON u.user_id = v.user_id
        WHERE 1=1
    """
    params = []
    if vehicle_type:
        sql += " AND v.vehicle_type = ?"
        params.append(vehicle_type)
    sql += " ORDER BY v.vehicle_id"
    return query_all(sql, tuple(params))

@router.post("/vehicles")
def register_vehicle(payload: VehicleCreate):
    """FR2: Register a new vehicle linked to an existing user."""
    valid_types = ['Car', 'Bike', 'EV']
    if payload.vehicle_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid vehicle type. Allowed: {valid_types}")
    
    user = query_one("SELECT * FROM parking_user WHERE user_id = ?", (payload.user_id,))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    existing_veh = query_one("SELECT * FROM vehicle WHERE registration_number = ?", (payload.registration_number.upper(),))
    if existing_veh:
        raise HTTPException(status_code=400, detail="Vehicle with this registration number already exists")

    vid = execute_write("""
        INSERT INTO vehicle (user_id, registration_number, vehicle_type)
        VALUES (?, ?, ?)
    """, (payload.user_id, payload.registration_number.upper(), payload.vehicle_type))

    return {"vehicle_id": vid, "message": f"Vehicle {payload.registration_number.upper()} registered successfully"}

@router.get("/vehicles/lookup/{reg_number}")
def lookup_vehicle(reg_number: str):
    """FR2: Lookup vehicle and owner by registration number."""
    veh = query_one("""
        SELECT 
            v.vehicle_id,
            v.registration_number,
            v.vehicle_type,
            u.user_id,
            u.full_name,
            u.email,
            u.phone,
            u.user_type
        FROM vehicle v
        JOIN parking_user u ON u.user_id = v.user_id
        WHERE v.registration_number = ?
    """, (reg_number.upper(),))
    if not veh:
        raise HTTPException(status_code=404, detail=f"Vehicle '{reg_number}' not found")
    return veh
