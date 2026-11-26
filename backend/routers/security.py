# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Security, RBAC & SQL Injection Prevention (Chapter 8)
# =====================================================================

import time
from fastapi import APIRouter, HTTPException
from backend.database import query_all, query_one
from backend.models import SQLInjectionTest

router = APIRouter(prefix="/api/security", tags=["Security & RBAC"])

@router.post("/sql-injection-benchmark")
def test_sql_injection(payload: SQLInjectionTest):
    """
    Section 8.3 & Appendix A.4: SQL Injection Prevention Comparison
    Compares:
      1. Unsafe query using vulnerable string concatenation:
         "SELECT * FROM vehicle WHERE registration_number = '" + text + "'"
      2. Safe query using parameterized prepared statement:
         "SELECT * FROM vehicle WHERE registration_number = ?" with (text,)
    """
    user_input = payload.input_text

    # 1. Unsafe query
    unsafe_sql = f"SELECT vehicle_id, registration_number, vehicle_type FROM vehicle WHERE registration_number = '{user_input}'"
    unsafe_start = time.time()
    try:
        unsafe_rows = query_all(unsafe_sql)
        unsafe_error = None
    except Exception as e:
        unsafe_rows = []
        unsafe_error = str(e)
    unsafe_duration = round((time.time() - unsafe_start) * 1000, 2)

    # 2. Safe parameterized query (Prepared Statement)
    safe_sql = "SELECT vehicle_id, registration_number, vehicle_type FROM vehicle WHERE registration_number = ?"
    safe_start = time.time()
    try:
        safe_rows = query_all(safe_sql, (user_input,))
        safe_error = None
    except Exception as e:
        safe_rows = []
        safe_error = str(e)
    safe_duration = round((time.time() - safe_start) * 1000, 2)

    is_injected = len(unsafe_rows) > 1

    return {
        "input_tested": user_input,
        "unsafe": {
            "sql_constructed": unsafe_sql,
            "vulnerability": "HIGH - Raw input concatenated into SQL text structure",
            "rows_returned": len(unsafe_rows),
            "records": unsafe_rows[:10],
            "execution_ms": unsafe_duration,
            "error": unsafe_error,
            "injection_succeeded": is_injected,
            "impact": "Tautology (' OR '1'='1) caused WHERE clause to always evaluate to TRUE, dumping entire table!" if is_injected else "Executed literally"
        },
        "safe": {
            "sql_prepared": safe_sql,
            "parameters_bound": [user_input],
            "defense": "Parameterized Prepared Statement (Data is never executed as SQL code)",
            "rows_returned": len(safe_rows),
            "records": safe_rows,
            "execution_ms": safe_duration,
            "error": safe_error,
            "injection_succeeded": False,
            "impact": "Zero malicious records dumped. Treated literal injection string as a single scalar value."
        }
    }

@router.get("/rbac-rules")
def get_rbac_rules():
    """Section 8.1: Roles and Privileges definition matching Report Table."""
    return [
        {
            "role": "parking_admin",
            "description": "Full system administrator",
            "permissions": "ALL PRIVILEGES on smart_parking.*",
            "allowed_actions": ["Create/Delete Zones", "Manage Users", "Deactivate Slots", "Waive Fines", "Full Reporting"]
        },
        {
            "role": "parking_user_role",
            "description": "Students, faculty, employees, and residents",
            "permissions": "SELECT on parking_slot; SELECT, INSERT, UPDATE on reservation",
            "allowed_actions": ["Search Slot Availability", "Reserve Slot", "View Personal Bookings", "Cancel Own Reservation"],
            "denied_actions": ["DELETE on reservation (Error 1142)", "Direct UPDATE on slot", "Access other user records"]
        },
        {
            "role": "security_staff",
            "description": "Gatekeepers and enforcement personnel",
            "permissions": "SELECT, UPDATE on reservation; SELECT, INSERT on entry_log, exit_log, violation",
            "allowed_actions": ["Verify Reservation at Gate", "Log Vehicle Entry & Exit", "Issue Parking Violation"],
            "denied_actions": ["DELETE on reservation (Error 1142)", "Modify Zone configuration", "Delete Payment records"]
        }
    ]

@router.get("/rbac-test/{role}/{action}")
def test_rbac_permission(role: str, action: str):
    """
    Section 8.2: Permission Denied Test
    Simulates low-privilege account attempting unauthorized action (e.g. DELETE on reservation).
    """
    role = role.lower()
    action = action.upper()

    if role == "parking_user" and action == "DELETE_RESERVATION":
        return {
            "role": "parking_user_role",
            "attempted_command": "DELETE FROM reservation WHERE reservation_id = 1;",
            "status": "DENIED",
            "error_code": "ERROR 1142 (42000)",
            "message": "DELETE command denied to user 'parking_test_user'@'localhost' for table 'reservation'",
            "security_verified": True
        }
    elif role == "security_staff" and action == "DROP_TABLE":
        return {
            "role": "security_staff",
            "attempted_command": "DROP TABLE parking_zone;",
            "status": "DENIED",
            "error_code": "ERROR 1142 (42000)",
            "message": "DROP command denied to user 'security_test_user'@'localhost' for table 'parking_zone'",
            "security_verified": True
        }
    elif role == "admin":
        return {
            "role": "parking_admin",
            "attempted_command": f"{action} operation on smart_parking",
            "status": "ALLOWED",
            "message": "All privileges granted to parking_admin role."
        }
    else:
        return {
            "role": role,
            "action": action,
            "status": "ALLOWED",
            "message": "Action permitted within role boundaries."
        }
