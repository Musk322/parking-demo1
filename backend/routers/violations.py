# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Violation & Fine Management (FR9) & Transaction Demos (Ch 7)
# =====================================================================

import datetime as dt
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from backend.database import query_all, query_one, execute_write, get_connection
from backend.models import ViolationCreate, PaymentCreate

router = APIRouter(prefix="/api/violations", tags=["Violations & Transactions"])

@router.get("")
def list_violations(status: Optional[str] = Query(None)):
    """FR9: List recorded violations with vehicle and user information."""
    sql = """
        SELECT 
            vl.violation_id,
            vl.vehicle_id,
            v.registration_number,
            v.vehicle_type,
            vl.user_id,
            u.full_name AS user_name,
            u.email AS user_email,
            vl.violation_type,
            vl.details,
            vl.violation_time,
            vl.fine_amount,
            vl.violation_status,
            p.payment_id,
            p.payment_status
        FROM violation vl
        JOIN vehicle v ON v.vehicle_id = vl.vehicle_id
        JOIN parking_user u ON u.user_id = vl.user_id
        LEFT JOIN payment p ON p.violation_id = vl.violation_id
        WHERE 1=1
    """
    params = []
    if isinstance(status, str) and status:
        sql += " AND vl.violation_status = ?"
        params.append(status)
    sql += " ORDER BY vl.violation_id DESC"
    return query_all(sql, tuple(params))

@router.post("")
def record_violation(payload: ViolationCreate):
    """
    FR9: Record a parking violation and optional fine payment in ONE transaction.
    Demonstrates ACID transactions (Section 7.1 COMMIT).
    """
    if payload.fine_amount < 0:
        raise HTTPException(status_code=400, detail="CHECK constraint failure: fine_amount cannot be negative")

    veh = query_one("SELECT * FROM vehicle WHERE vehicle_id = ?", (payload.vehicle_id,))
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    user = query_one("SELECT * FROM parking_user WHERE user_id = ?", (payload.user_id,))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    initial_status = "Resolved" if payload.pay_now else "Open"

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO violation (vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (payload.vehicle_id, payload.user_id, payload.violation_type, payload.details, now_str, payload.fine_amount, initial_status))
        vio_id = cur.lastrowid

        pay_id = None
        if payload.pay_now:
            cur.execute("""
                INSERT INTO payment (violation_id, amount, paid_at, payment_status)
                VALUES (?, ?, ?, 'Paid')
            """, (vio_id, payload.fine_amount, now_str))
            pay_id = cur.lastrowid

        conn.commit()
        return {
            "violation_id": vio_id,
            "payment_id": pay_id,
            "status": initial_status,
            "fine_amount": payload.fine_amount,
            "message": f"Violation #{vio_id} recorded ({'with settled payment #' + str(pay_id) if pay_id else 'status Open'}). Transaction committed."
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Transaction rolled back due to error: {e}")
    finally:
        conn.close()

@router.get("/payments/all")
def list_payments():
    """List all recorded fine or parking fee payments."""
    return query_all("""
        SELECT 
            p.payment_id,
            p.amount,
            p.paid_at,
            p.payment_status,
            vl.violation_id,
            vl.violation_type,
            v.registration_number,
            u.full_name AS paid_by
        FROM payment p
        LEFT JOIN violation vl ON vl.violation_id = p.violation_id
        LEFT JOIN vehicle v ON v.vehicle_id = vl.vehicle_id
        LEFT JOIN parking_user u ON u.user_id = vl.user_id
        ORDER BY p.payment_id DESC
    """)

@router.post("/pay")
def pay_violation(payload: PaymentCreate):
    """Processes payment for an open violation."""
    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Payment amount must be greater than zero.")

    if payload.violation_id:
        vio = query_one("SELECT * FROM violation WHERE violation_id = ?", (payload.violation_id,))
        if not vio:
            raise HTTPException(status_code=404, detail="Violation record not found")

    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO payment (violation_id, reservation_id, amount, paid_at, payment_status)
            VALUES (?, ?, ?, ?, 'Paid')
        """, (payload.violation_id, payload.reservation_id, payload.amount, now_str))
        pay_id = cur.lastrowid

        if payload.violation_id:
            cur.execute("UPDATE violation SET violation_status = 'Resolved' WHERE violation_id = ?", (payload.violation_id,))

        conn.commit()
        return {"payment_id": pay_id, "status": "Paid", "message": f"Payment #{pay_id} of ₹{payload.amount:.2f} processed. Violation marked Resolved."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Payment failed, transaction rolled back: {e}")
    finally:
        conn.close()

@router.post("/transaction-demo/{action}")
def run_transaction_demo(action: str):
    """
    Chapter 7 Transaction Demonstrations:
    - action='commit': Section 7.1 COMMIT demonstration
    - action='rollback': Section 7.2 ROLLBACK demonstration (controlled error)
    - action='savepoint': Section 7.3 SAVEPOINT demonstration
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if action == "commit":
            cur.execute("""
                INSERT INTO violation (vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status)
                VALUES (1, 1, 'Transaction Test', 'Chapter 7.1 COMMIT Demonstration', ?, 250.0, 'Open')
            """, (now_str,))
            vio_id = cur.lastrowid
            conn.commit()
            return {
                "action": "COMMIT",
                "result": "SUCCESS",
                "violation_id": vio_id,
                "message": f"Transaction executed and explicitly COMMITTED. Record {vio_id} is permanently saved in the database."
            }

        elif action == "rollback":
            # Simulate inserting a row and then rolling back
            cur.execute("""
                INSERT INTO violation (vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status)
                VALUES (1, 1, 'Rollback Test', 'Chapter 7.2 ROLLBACK Demonstration', ?, 150.0, 'Open')
            """, (now_str,))
            test_id = cur.lastrowid
            # Explicit rollback
            conn.rollback()
            # Verify row is absent
            check = query_one("SELECT COUNT(*) AS c FROM violation WHERE violation_id = ?", (test_id,))
            remaining = check["c"] if check else 0
            return {
                "action": "ROLLBACK",
                "result": "DISCARDED",
                "uncommitted_id": test_id,
                "remaining_records": remaining,
                "message": "Transaction rolled back! All uncommitted operations were completely discarded (Zero residual rows)."
            }

        elif action == "savepoint":
            # Demonstrates SAVEPOINT (Section 7.3)
            cur.execute("SAVEPOINT first_step")
            cur.execute("""
                INSERT INTO violation (vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status)
                VALUES (1, 1, 'Savepoint Valid', 'Valid operation before savepoint', ?, 100.0, 'Resolved')
            """, (now_str,))
            valid_id = cur.lastrowid

            cur.execute("SAVEPOINT second_step")
            cur.execute("""
                INSERT INTO violation (vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status)
                VALUES (1, 1, 'Savepoint Discard', 'Operation to be rolled back', ?, 500.0, 'Open')
            """, (now_str,))
            # Rollback only to second_step
            cur.execute("ROLLBACK TO SAVEPOINT second_step")
            conn.commit()

            return {
                "action": "SAVEPOINT",
                "result": "PARTIAL ROLLBACK APPLIED",
                "retained_id": valid_id,
                "message": f"Rolled back to 'second_step'. Retained valid record #{valid_id} while canceling subsequent uncommitted step."
            }
        else:
            raise HTTPException(status_code=400, detail="Invalid action. Use 'commit', 'rollback', or 'savepoint'.")
    finally:
        conn.close()
