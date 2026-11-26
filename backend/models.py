# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Pydantic Request & Response Data Models
# =====================================================================

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# --- User & Vehicle Models ---
class UserCreate(BaseModel):
    full_name: str = Field(..., example="Aarav Sharma")
    email: str = Field(..., example="aarav@example.com")
    phone: str = Field(..., example="9876543210")
    user_type: str = Field(..., example="student")  # 'student', 'employee', 'resident', 'security_staff', 'admin'

class VehicleCreate(BaseModel):
    user_id: int = Field(..., example=1)
    registration_number: str = Field(..., example="DL01AB9999")
    vehicle_type: str = Field(..., example="Car")  # 'Car', 'Bike', 'EV'

# --- Zone & Slot Models ---
class SlotStatusUpdate(BaseModel):
    slot_status: str = Field(..., example="Occupied")  # 'Available', 'Occupied', 'Reserved', 'Maintenance'

# --- Reservation Models ---
class ReservationCreate(BaseModel):
    user_id: int
    vehicle_id: int
    slot_id: int
    start_time: str = Field(..., example="2026-12-01 10:00:00")
    end_time: str = Field(..., example="2026-12-01 12:00:00")

class DynamicAllocationRequest(BaseModel):
    user_id: int
    vehicle_id: int
    zone_id: int
    vehicle_type: str = Field(..., example="Car")
    end_time: str = Field(..., example="2026-12-01 14:00:00")

# --- Gate Entry & Exit Models ---
class EntryCreate(BaseModel):
    reservation_id: Optional[int] = None
    vehicle_id: int
    gate_name: str = Field(default="Main Gate", example="Main Gate")

class ExitCreate(BaseModel):
    entry_id: int
    reservation_id: Optional[int] = None

# --- Visitor & Pass Models ---
class VisitorCreate(BaseModel):
    full_name: str = Field(..., example="Rajesh Gupta")
    phone: str = Field(..., example="9811223344")
    organization: str = Field(..., example="Google Guest")

class VisitorPassCreate(BaseModel):
    visitor_id: int
    zone_id: int
    valid_from: str = Field(..., example="2026-12-01 09:00:00")
    valid_until: str = Field(..., example="2026-12-01 18:00:00")

# --- Violation & Payment Models ---
class ViolationCreate(BaseModel):
    vehicle_id: int
    user_id: int
    violation_type: str = Field(..., example="Overstay")
    details: str = Field(default="", example="Exceeded slot time limit by 45 mins")
    fine_amount: float = Field(..., example=300.0)
    pay_now: bool = False

class PaymentCreate(BaseModel):
    violation_id: Optional[int] = None
    reservation_id: Optional[int] = None
    amount: float = Field(..., example=300.0)

# --- NoSQL Event Model ---
class NoSQLEventCreate(BaseModel):
    vehicle_reg: str
    zone: str
    event_type: str = Field(..., example="entry")
    gate: str = Field(..., example="Gate 1")
    tags: List[str] = Field(default_factory=list, example=["student", "bike"])
    verified: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict, example={"passId": "P-1001"})

# --- SQL Injection Benchmark Model ---
class SQLInjectionTest(BaseModel):
    input_text: str = Field(..., example="' OR '1'='1")
