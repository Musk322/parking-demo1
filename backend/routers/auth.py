# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Authentication & Role Management (User, Security, Admin)
# =====================================================================

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from backend.database import query_all, query_one

router = APIRouter(prefix="/api/auth", tags=["Authentication & Roles"])

class LoginRequest(BaseModel):
    email: str = Field(..., example="user01@example.com")
    role: Optional[str] = Field(None, example="user")  # 'user', 'security', 'admin'
    password: Optional[str] = "admin123"

@router.get("/demo-accounts")
def get_demo_accounts():
    """
    Returns pre-configured demo credentials for the 3 distinct roles
    (Student/Employee User, Security Staff, Administrator).
    """
    users = query_all("""
        SELECT user_id, full_name, email, phone, user_type 
        FROM parking_user 
        ORDER BY user_id
    """)

    users_list = []
    security_list = []
    admins_list = []

    for u in users:
        ut = u["user_type"]
        item = {
            "user_id": u["user_id"],
            "full_name": u["full_name"],
            "email": u["email"],
            "phone": u["phone"],
            "user_type": ut
        }
        if ut in ["student", "employee", "resident"]:
            item["role"] = "user"
            users_list.append(item)
        elif ut == "security_staff":
            item["role"] = "security"
            security_list.append(item)
        elif ut == "admin":
            item["role"] = "admin"
            admins_list.append(item)

    return {
        "user_role": users_list[:5],
        "security_role": security_list,
        "admin_role": admins_list
    }

@router.post("/login")
def login(payload: LoginRequest):
    """
    Role-based authentication supporting:
    - User (Student/Employee/Resident)
    - Security Staff
    - Administrator
    """
    email_clean = payload.email.strip().lower()
    user = query_one("SELECT * FROM parking_user WHERE LOWER(email) = ?", (email_clean,))
    
    if not user:
        raise HTTPException(status_code=401, detail=f"No account registered with email '{payload.email}'.")

    ut = user["user_type"]
    if ut in ["student", "employee", "resident"]:
        system_role = "user"
    elif ut == "security_staff":
        system_role = "security"
    elif ut == "admin":
        system_role = "admin"
    else:
        system_role = "user"

    # If user selected a specific role card, verify matching role
    if payload.role and payload.role != system_role:
        raise HTTPException(
            status_code=403, 
            detail=f"Access Denied: Account '{user['full_name']}' is registered as '{ut}' (System Role: {system_role}), but you tried logging into '{payload.role}' portal."
        )

    # Fetch user's registered vehicles if any
    vehicles = query_all("SELECT * FROM vehicle WHERE user_id = ?", (user["user_id"],))

    return {
        "success": True,
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "phone": user["phone"],
        "user_type": user["user_type"],
        "role": system_role,
        "vehicles": vehicles,
        "token": f"token_{system_role}_{user['user_id']}"
    }

@router.get("/quick-login/{user_id}")
def quick_login_by_id(user_id: int):
    """1-Click quick login by user ID for instant viva / demo switching."""
    user = query_one("SELECT * FROM parking_user WHERE user_id = ?", (user_id,))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    ut = user["user_type"]
    system_role = "security" if ut == "security_staff" else ("admin" if ut == "admin" else "user")
    vehicles = query_all("SELECT * FROM vehicle WHERE user_id = ?", (user["user_id"],))

    return {
        "success": True,
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "phone": user["phone"],
        "user_type": user["user_type"],
        "role": system_role,
        "vehicles": vehicles,
        "token": f"token_{system_role}_{user['user_id']}"
    }
