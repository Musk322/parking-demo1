# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Analytics & Section 5.3 SQL Demonstration Queries
# =====================================================================

from fastapi import APIRouter
from backend.database import query_all, query_one

router = APIRouter(prefix="/api/analytics", tags=["Reports & Analytics"])

@router.get("/query-5-1")
def query_5_1_available_slots_by_zone():
    """
    Query 5.1: Currently available slots by zone
    Lists available slots for each zone.
    """
    return query_all("""
        SELECT 
            z.zone_name, 
            COUNT(s.slot_id) AS available_slots
        FROM parking_zone z
        LEFT JOIN parking_slot s ON z.zone_id = s.zone_id AND s.slot_status = 'Available'
        GROUP BY z.zone_id, z.zone_name
        ORDER BY z.zone_id
    """)

@router.get("/query-5-2")
def query_5_2_average_parking_duration():
    """
    Query 5.2: Average parking duration
    Calculates duration in minutes from matched entry and exit records.
    """
    res = query_all("""
        SELECT 
            e.entry_id,
            e.entry_time,
            x.exit_time
        FROM entry_log e
        JOIN exit_log x ON x.entry_id = e.entry_id
    """)
    if not res:
        return {"average_duration_minutes": 0, "sample_size": 0}

    import datetime as dt
    durations = []
    for r in res:
        try:
            t1 = dt.datetime.strptime(str(r["entry_time"]).split(".")[0], "%Y-%m-%d %H:%M:%S")
            t2 = dt.datetime.strptime(str(r["exit_time"]).split(".")[0], "%Y-%m-%d %H:%M:%S")
            mins = (t2 - t1).total_seconds() / 60.0
            durations.append(mins)
        except Exception:
            pass

    avg_val = round(sum(durations) / len(durations), 2) if durations else 0
    return {
        "average_duration_minutes": avg_val,
        "sample_size": len(durations),
        "description": "Calculated from matched entry_log and exit_log records."
    }

@router.get("/query-5-3")
def query_5_3_zones_ranked_by_utilization():
    """
    Query 5.3: Zones ranked by utilization
    Ranks zones by occupied capacity using RANK() window function.
    """
    return query_all("""
        SELECT 
            z.zone_name,
            COUNT(s.slot_id) AS total_slots,
            SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
            ROUND(IFNULL(SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(s.slot_id), 0), 0), 2) AS utilization_percent,
            RANK() OVER (ORDER BY IFNULL(SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) * 1.0 / NULLIF(COUNT(s.slot_id), 0), 0) DESC) AS zone_rank
        FROM parking_zone z
        LEFT JOIN parking_slot s ON s.zone_id = z.zone_id
        GROUP BY z.zone_id, z.zone_name
        ORDER BY zone_rank, z.zone_name
    """)

@router.get("/query-5-4")
def query_5_4_peak_parking_hours():
    """
    Query 5.4: Peak parking hours
    Groups movement records by entry hour to identify highest demand period.
    """
    return query_all("""
        SELECT 
            strftime('%H', entry_time) AS entry_hour,
            COUNT(*) AS vehicle_entries
        FROM entry_log
        GROUP BY strftime('%H', entry_time)
        ORDER BY vehicle_entries DESC, entry_hour ASC
    """)

@router.get("/query-5-5")
def query_5_5_repeated_violators():
    """
    Query 5.5: Repeated violators
    Finds vehicles/users with 2 or more recorded violations (HAVING COUNT(*) >= 2).
    """
    return query_all("""
        SELECT 
            v.registration_number,
            u.full_name,
            u.user_type,
            COUNT(*) AS violation_count,
            SUM(vl.fine_amount) AS total_fines
        FROM violation vl
        JOIN vehicle v ON v.vehicle_id = vl.vehicle_id
        JOIN parking_user u ON u.user_id = vl.user_id
        GROUP BY v.vehicle_id, v.registration_number, u.full_name, u.user_type
        HAVING COUNT(*) >= 2
        ORDER BY violation_count DESC, total_fines DESC
    """)

@router.get("/query-5-6")
def query_5_6_reservations_with_no_entry():
    """
    Query 5.6: Reservations with no entry (No-shows)
    Identifies reservations that did not result in an arrival (LEFT JOIN entry_log WHERE entry_id IS NULL).
    """
    return query_all("""
        SELECT 
            r.reservation_id,
            u.full_name,
            v.registration_number,
            r.start_time,
            r.end_time,
            r.reservation_status
        FROM reservation r
        JOIN parking_user u ON u.user_id = r.user_id
        JOIN vehicle v ON v.vehicle_id = r.vehicle_id
        LEFT JOIN entry_log e ON e.reservation_id = r.reservation_id
        WHERE e.entry_id IS NULL AND r.reservation_status = 'No Show'
        ORDER BY r.reservation_id
    """)

@router.get("/query-5-7a")
def query_5_7a_hourly_demand_cte():
    """
    Query 5.7a: Hourly demand using Common Table Expression (CTE)
    Groups movement records using WITH hourly_demand AS (...) and ranks hours.
    """
    return query_all("""
        WITH hourly_demand AS (
            SELECT 
                strftime('%H', entry_time) AS hour_of_day,
                COUNT(*) AS entry_count
            FROM entry_log
            GROUP BY strftime('%H', entry_time)
        )
        SELECT 
            hour_of_day,
            entry_count,
            RANK() OVER (ORDER BY entry_count DESC) AS demand_rank
        FROM hourly_demand
        ORDER BY demand_rank, hour_of_day
    """)

@router.get("/query-5-8")
def query_5_8_combined_activity_union():
    """
    Query 5.8: Vehicle entry and violation records combined using UNION
    Demonstrates set operations combining movement and violation event streams.
    """
    return query_all("""
        SELECT 
            e.vehicle_id,
            v.registration_number,
            'Entry' AS activity_type,
            e.entry_time AS event_time,
            e.gate_name AS detail
        FROM entry_log e
        JOIN vehicle v ON v.vehicle_id = e.vehicle_id
        UNION ALL
        SELECT 
            vl.vehicle_id,
            v.registration_number,
            'Violation' AS activity_type,
            vl.violation_time AS event_time,
            vl.violation_type AS detail
        FROM violation vl
        JOIN vehicle v ON v.vehicle_id = vl.vehicle_id
        ORDER BY event_time DESC
        LIMIT 25
    """)
