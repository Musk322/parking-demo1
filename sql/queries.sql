-- =====================================================================
-- Capstone Assignment: Smart Parking Management & Allocation System
-- Section 5.3: Demonstration Queries (Queries 5.1 - 5.8)
-- =====================================================================

USE smart_parking;

-- ---------------------------------------------------------------------
-- Query 5.1: Currently available slots by zone
-- Purpose: Lists available slots for the selected time.
-- ---------------------------------------------------------------------
SELECT 
    z.zone_name, 
    COUNT(s.slot_id) AS available_slots
FROM parking_zone z
LEFT JOIN parking_slot s ON z.zone_id = s.zone_id AND s.slot_status = 'Available'
GROUP BY z.zone_id, z.zone_name
ORDER BY z.zone_id;

-- ---------------------------------------------------------------------
-- Query 5.2: Average parking duration
-- Purpose: Calculates duration from matched entry and exit.
-- ---------------------------------------------------------------------
SELECT 
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, e.entry_time, x.exit_time)), 2) AS average_duration_minutes
FROM entry_log e
JOIN exit_log x ON x.entry_id = e.entry_id;

-- ---------------------------------------------------------------------
-- Query 5.3: Zones ranked by utilization
-- Purpose: Ranks zones by used capacity using RANK() window function.
-- ---------------------------------------------------------------------
SELECT 
    z.zone_name,
    COUNT(s.slot_id) AS total_slots,
    SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
    ROUND(IFNULL(SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(s.slot_id), 0), 0), 2) AS utilization_percent,
    RANK() OVER (ORDER BY IFNULL(SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) * 1.0 / NULLIF(COUNT(s.slot_id), 0), 0) DESC) AS zone_rank
FROM parking_zone z
LEFT JOIN parking_slot s ON s.zone_id = z.zone_id
GROUP BY z.zone_id, z.zone_name
ORDER BY zone_rank;

-- ---------------------------------------------------------------------
-- Query 5.4: Peak parking hours
-- Purpose: Finds hours with highest entry demand.
-- ---------------------------------------------------------------------
SELECT 
    HOUR(entry_time) AS entry_hour,
    COUNT(*) AS vehicle_entries
FROM entry_log
GROUP BY HOUR(entry_time)
ORDER BY vehicle_entries DESC;

-- ---------------------------------------------------------------------
-- Query 5.5: Repeated violators
-- Purpose: Finds vehicles/users with repeated violations (>= 2).
-- ---------------------------------------------------------------------
SELECT 
    v.registration_number,
    u.full_name,
    COUNT(*) AS violation_count,
    SUM(vl.fine_amount) AS total_fines
FROM violation vl
JOIN vehicle v ON v.vehicle_id = vl.vehicle_id
JOIN parking_user u ON u.user_id = vl.user_id
GROUP BY v.vehicle_id, v.registration_number, u.full_name
HAVING COUNT(*) >= 2
ORDER BY violation_count DESC;

-- ---------------------------------------------------------------------
-- Query 5.6: Reservations with no entry
-- Purpose: Finds bookings without a matching entry log (No-shows).
-- ---------------------------------------------------------------------
SELECT 
    r.reservation_id,
    u.full_name,
    v.registration_number,
    r.start_time,
    r.reservation_status
FROM reservation r
JOIN parking_user u ON u.user_id = r.user_id
JOIN vehicle v ON v.vehicle_id = r.vehicle_id
LEFT JOIN entry_log e ON e.reservation_id = r.reservation_id
WHERE e.entry_id IS NULL AND r.reservation_status = 'No Show'
ORDER BY r.reservation_id;

-- ---------------------------------------------------------------------
-- Query 5.7a: Hourly demand using CTE
-- Purpose: Groups reservation/entry events into hourly totals using CTE.
-- ---------------------------------------------------------------------
WITH hourly_demand AS (
    SELECT 
        HOUR(entry_time) AS hour_of_day,
        COUNT(*) AS entry_count
    FROM entry_log
    GROUP BY HOUR(entry_time)
)
SELECT 
    hour_of_day,
    entry_count,
    RANK() OVER (ORDER BY entry_count DESC) AS demand_rank
FROM hourly_demand
ORDER BY demand_rank, hour_of_day;

-- ---------------------------------------------------------------------
-- Query 5.8: Vehicle entry and violation records combined using UNION
-- Purpose: Combines vehicle activity records using a set operation.
-- ---------------------------------------------------------------------
SELECT vehicle_id, 'Entry' AS activity_type, entry_time AS event_time
FROM entry_log
UNION ALL
SELECT vehicle_id, 'Violation' AS activity_type, violation_time AS event_time
FROM violation
ORDER BY event_time DESC
LIMIT 20;
