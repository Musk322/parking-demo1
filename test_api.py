# =====================================================================
# Automated Integration Test Suite for Smart Parking System
# =====================================================================

from backend.database import init_db, reset_database
from backend.routers import overview, zones_slots, users_vehicles, reservations, gates, visitors, violations, analytics, nosql, security
from backend.models import DynamicAllocationRequest, EntryCreate, ExitCreate, VisitorPassCreate, SQLInjectionTest

def run_all_tests():
    print("[INIT] Resetting database to pristine 300 seed records...")
    init_db()
    reset_database()

    print("\n--- [TEST 1] System Overview & 300 Row Verification ---")
    data = overview.get_initial_table_counts()
    print("Total records:", data["total_records"])
    assert data["total_records"] == 300, f"Expected 300, got {data['total_records']}"

    stats = overview.get_system_stats()
    print("Overview Stats:", stats)
    assert stats["slots"]["total"] == 85

    print("\n--- [TEST 2] Zones & Slots ---")
    zones = zones_slots.get_all_zones()
    assert len(zones) == 5, f"Expected 5 zones, got {len(zones)}"
    print(f"Verified 5 zones: {[z['zone_name'] for z in zones]}")

    slots = zones_slots.get_slots_by_zone(1)
    assert len(slots) == 17, f"Expected 17 slots in zone 1, got {len(slots)}"

    print("\n--- [TEST 3] Users & Vehicles ---")
    users = users_vehicles.list_users()
    assert len(users) == 30
    vehicles = users_vehicles.list_vehicles()
    assert len(vehicles) == 30

    print("\n--- [TEST 4] Dynamic Allocation (sp_allocate_slot) ---")
    alloc_data = reservations.dynamic_allocation(DynamicAllocationRequest(
        user_id=1,
        vehicle_id=1,
        zone_id=1,
        vehicle_type="Bike",
        end_time="2026-12-05 18:00:00"
    ))
    print("Allocated Slot:", alloc_data["allocated_slot_number"])
    assert alloc_data["procedure"] == "sp_allocate_slot"

    print("\n--- [TEST 5] Gate Entry & Exit (sp_record_entry, sp_record_exit) ---")
    entry_data = gates.record_vehicle_entry(EntryCreate(
        vehicle_id=1,
        gate_name="Main Gate",
        reservation_id=alloc_data["reservation_id"]
    ))
    print(f"Logged entry: {entry_data['entry_id']}")

    exit_data = gates.record_vehicle_exit(ExitCreate(
        entry_id=entry_data["entry_id"],
        reservation_id=alloc_data["reservation_id"]
    ))
    print(f"Logged exit: Fee Rs. {exit_data['parking_fee']}, Duration: {exit_data['duration_minutes']} min")

    print("\n--- [TEST 6] Visitor Pass Management (FR8) ---")
    pass_res = visitors.issue_visitor_pass(VisitorPassCreate(
        visitor_id=1,
        zone_id=2,
        valid_from="2026-12-01 09:00:00",
        valid_until="2026-12-01 17:00:00"
    ))
    print(f"Issued visitor pass: {pass_res['message']}")

    print("\n--- [TEST 7] Transaction Demos (COMMIT, ROLLBACK, SAVEPOINT) ---")
    c_res = violations.run_transaction_demo("commit")
    assert c_res["result"] == "SUCCESS"
    r_res = violations.run_transaction_demo("rollback")
    assert r_res["result"] == "DISCARDED"
    s_res = violations.run_transaction_demo("savepoint")
    assert s_res["result"] == "PARTIAL ROLLBACK APPLIED"
    print("Transaction demos verified.")

    print("\n--- [TEST 8] SQL Analytics (Queries 5.1 - 5.8) ---")
    q1 = analytics.query_5_1_available_slots_by_zone()
    q2 = analytics.query_5_2_average_parking_duration()
    q3 = analytics.query_5_3_zones_ranked_by_utilization()
    q4 = analytics.query_5_4_peak_parking_hours()
    q5 = analytics.query_5_5_repeated_violators()
    q6 = analytics.query_5_6_reservations_with_no_entry()
    q7 = analytics.query_5_7a_hourly_demand_cte()
    q8 = analytics.query_5_8_combined_activity_union()
    assert len(q1) == 5
    assert "average_duration_minutes" in q2
    assert len(q3) == 5
    assert len(q5) >= 1
    assert len(q6) == 10  # 10 No Shows
    assert len(q7) >= 1
    assert len(q8) >= 1
    print("All Analytics Queries 5.1 to 5.8 executed successfully!")

    print("\n--- [TEST 9] NoSQL MongoDB Event Stream & Aggregation ---")
    nosql_events = nosql.list_events()
    assert len(nosql_events) >= 1
    agg = nosql.aggregate_events_by_zone()
    assert len(agg) >= 1
    print(f"MongoDB NoSQL events and aggregation verified: {agg}")

    print("\n--- [TEST 10] Security & SQL Injection Benchmark ---")
    sec_res = security.test_sql_injection(SQLInjectionTest(input_text="' OR '1'='1"))
    assert sec_res["unsafe"]["injection_succeeded"] is True
    assert sec_res["safe"]["injection_succeeded"] is False
    print("SQL Injection benchmark successfully demonstrated vulnerable vs protected behaviors.")

    print("\n" + "=" * 55)
    print("🎉 ALL 10 TEST SUITES PASSED WITH 100% SUCCESS!")
    print("=" * 55)

    # Clean up and reset back to 300 records
    reset_database()
    print("[CLEANUP] Database restored to pristine 300 records.")

if __name__ == "__main__":
    run_all_tests()
