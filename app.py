import datetime as dt
import pandas as pd
import streamlit as st
import mysql.connector

st.set_page_config(page_title="Smart Parking System", page_icon="🅿️", layout="wide")

st.sidebar.title("🅿️ Smart Parking")
st.sidebar.caption("DBMS Capstone - MySQL + MongoDB")
db_user = st.sidebar.text_input("MySQL user", value="root")
db_pass = st.sidebar.text_input("MySQL password", type="password")
page = st.sidebar.radio("Go to", [
    "1. Availability Dashboard",
    "2. Reserve a Slot",
    "3. Vehicle Entry",
    "4. Vehicle Exit & Fee",
    "5. Record Violation",
    "6. Reports",
    "7. SQL Injection Demo",
])


def get_conn():
    return mysql.connector.connect(host="localhost", user=db_user,
                                   password=db_pass, database="smart_parking")


def run_query(sql, params=None):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        return pd.DataFrame(cur.fetchall())
    finally:
        conn.close()


def run_write(sql, params=None):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


if not db_pass:
    st.title("Smart Parking Management & Allocation System")
    st.info("Enter your MySQL password in the sidebar to connect.")
    st.stop()

try:
    get_conn().close()
except Exception as e:
    st.error(f"Could not connect to MySQL: {e}")
    st.stop()

# ---------------- 1. Dashboard ----------------
if page.startswith("1"):
    st.title("Availability Dashboard")
    st.caption("Data comes from the view current_availability.")
    df = run_query("SELECT * FROM current_availability")
    for c in ["available_slots", "occupied_slots", "reserved_slots"]:
        df[c] = df[c].astype(int)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total slots", int(df["total_slots"].sum()))
    c2.metric("Available", int(df["available_slots"].sum()))
    c3.metric("Occupied", int(df["occupied_slots"].sum()))
    st.dataframe(df, use_container_width=True)
    st.bar_chart(df.set_index("zone_name")[["available_slots", "occupied_slots"]])
    st.subheader("Slot list")
    zones = run_query("SELECT zone_name FROM parking_zone")["zone_name"].tolist()
    z = st.selectbox("Zone", zones)
    st.dataframe(run_query(
        "SELECT s.slot_id, s.slot_number, s.slot_type, s.status FROM parking_slot s "
        "JOIN parking_zone z ON z.zone_id = s.zone_id WHERE z.zone_name = %s", (z,)),
        use_container_width=True)

# ---------------- 2. Reserve ----------------
elif page.startswith("2"):
    st.title("Reserve a Slot")
    st.caption("ONE transaction: START TRANSACTION -> lock slot (FOR UPDATE) -> "
               "check overlap -> INSERT -> COMMIT, otherwise ROLLBACK.")
    vehicles = run_query("SELECT v.vehicle_id, v.reg_number, v.user_id, u.name "
                         "FROM vehicle v JOIN users u ON u.user_id = v.user_id ORDER BY v.vehicle_id")
    slots = run_query("SELECT slot_id FROM parking_slot ORDER BY slot_id")
    labels = [f"{r['reg_number']} - {r['name']}" for _, r in vehicles.iterrows()]
    col1, col2 = st.columns(2)
    with col1:
        vlabel = st.selectbox("Vehicle", labels)
        slot_id = st.selectbox("Slot ID", slots["slot_id"].tolist(), index=69)
    with col2:
        d = st.date_input("Date", value=dt.date(2026, 12, 1))
        t1 = st.time_input("Start time", value=dt.time(10, 0))
        t2 = st.time_input("End time", value=dt.time(12, 0))
    start, end = dt.datetime.combine(d, t1), dt.datetime.combine(d, t2)
    if st.button("Reserve", type="primary"):
        if end <= start:
            st.error("End time must be after start time (CHECK constraint).")
        else:
            row = vehicles.iloc[labels.index(vlabel)]
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute("START TRANSACTION")
                cur.execute("SELECT slot_id FROM parking_slot WHERE slot_id=%s FOR UPDATE", (int(slot_id),))
                cur.fetchall()
                cur.execute("SELECT COUNT(*) FROM reservation WHERE slot_id=%s AND status='booked' "
                            "AND start_time < %s AND end_time > %s", (int(slot_id), end, start))
                conflicts = cur.fetchone()[0]
                if conflicts:
                    conn.rollback()
                    st.error("REJECTED: slot already booked for an overlapping time. Transaction rolled back.")
                else:
                    cur.execute("INSERT INTO reservation (user_id, vehicle_id, slot_id, start_time, end_time, status) "
                                "VALUES (%s,%s,%s,%s,%s,'booked')",
                                (int(row["user_id"]), int(row["vehicle_id"]), int(slot_id), start, end))
                    conn.commit()
                    st.success("SUCCESS: slot reserved. Transaction committed.")
            except Exception as e:
                conn.rollback()
                st.error(f"Error, rolled back: {e}")
            finally:
                conn.close()
    st.subheader("Bookings for this slot")
    st.dataframe(run_query("SELECT reservation_id, slot_id, start_time, end_time, status "
                           "FROM reservation WHERE slot_id=%s ORDER BY start_time", (int(slot_id),)),
                 use_container_width=True)

# ---------------- 3. Entry ----------------
elif page.startswith("3"):
    st.title("Vehicle Entry")
    st.caption("Inserting into entry_log fires trigger trg_entry_occupy_slot (slot becomes occupied).")
    vehicles = run_query("SELECT vehicle_id, reg_number FROM vehicle ORDER BY vehicle_id")
    free = run_query("SELECT slot_id FROM parking_slot WHERE status='available' ORDER BY slot_id")
    reg = st.selectbox("Vehicle", vehicles["reg_number"].tolist())
    slot = st.selectbox("Available slot", free["slot_id"].tolist())
    if st.button("Log Entry", type="primary"):
        vid = int(vehicles.loc[vehicles["reg_number"] == reg, "vehicle_id"].iloc[0])
        run_write("INSERT INTO entry_log (vehicle_id, slot_id, entry_time) VALUES (%s,%s,%s)",
                  (vid, int(slot), dt.datetime.now()))
        st.success(f"Entry logged for {reg} in slot {slot}.")
        st.dataframe(run_query("SELECT slot_id, status FROM parking_slot WHERE slot_id=%s", (int(slot),)))
        st.caption("Status changed to 'occupied' automatically by the trigger.")

# ---------------- 4. Exit ----------------
elif page.startswith("4"):
    st.title("Vehicle Exit & Parking Fee")
    st.caption("Logs exit, releases slot with sp_release_slot, computes fee with fn_parking_fee.")
    open_e = run_query("SELECT e.entry_id, v.reg_number, e.slot_id, e.entry_time FROM entry_log e "
                       "JOIN vehicle v ON v.vehicle_id=e.vehicle_id "
                       "WHERE e.entry_id NOT IN (SELECT entry_id FROM exit_log) ORDER BY e.entry_id")
    if open_e.empty:
        st.info("No vehicles are currently parked.")
    else:
        st.dataframe(open_e, use_container_width=True)
        eid = st.selectbox("Entry ID to exit", open_e["entry_id"].tolist())
        if st.button("Log Exit", type="primary"):
            row = open_e[open_e["entry_id"] == eid].iloc[0]
            now = dt.datetime.now()
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute("START TRANSACTION")
                cur.execute("INSERT INTO exit_log (entry_id, exit_time) VALUES (%s,%s)", (int(eid), now))
                cur.callproc("sp_release_slot", (int(row["slot_id"]),))
                cur.execute("SELECT fn_parking_fee(%s,%s)", (row["entry_time"].to_pydatetime(), now))
                fee = cur.fetchone()[0]
                conn.commit()
                st.success(f"Exit logged. Slot {row['slot_id']} released. Parking fee: Rs. {fee}")
            except Exception as e:
                conn.rollback()
                st.error(f"Error, rolled back: {e}")
            finally:
                conn.close()

# ---------------- 5. Violation ----------------
elif page.startswith("5"):
    st.title("Record Violation")
    st.caption("Trigger trg_violation_audit fires on insert. Violation + payment saved in ONE transaction.")
    vehicles = run_query("SELECT vehicle_id, reg_number FROM vehicle ORDER BY vehicle_id")
    reg = st.selectbox("Vehicle", vehicles["reg_number"].tolist())
    vtype = st.selectbox("Violation type", ["Wrong Parking", "Overstay", "No Reservation", "Blocking Exit"])
    fine = st.number_input("Fine amount (Rs.)", min_value=-1000.0, value=200.0, step=50.0)
    pay_now = st.checkbox("Payment received now")
    if st.button("Save", type="primary"):
        vid = int(vehicles.loc[vehicles["reg_number"] == reg, "vehicle_id"].iloc[0])
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute("START TRANSACTION")
            cur.execute("INSERT INTO violation (vehicle_id, violation_type, fine_amount, violation_date) "
                        "VALUES (%s,%s,%s,%s)", (vid, vtype, fine, dt.datetime.now()))
            vio_id = cur.lastrowid
            if pay_now:
                cur.execute("INSERT INTO payment (violation_id, amount, paid_on, status) "
                            "VALUES (%s,%s,%s,'paid')", (vio_id, fine, dt.datetime.now()))
            conn.commit()
            st.success(f"Violation {vio_id} saved" + (" with payment." if pay_now else "."))
        except Exception as e:
            conn.rollback()
            st.error(f"Rejected by database, transaction rolled back: {e}")
        finally:
            conn.close()
    st.subheader("Audit log (filled by trigger)")
    st.dataframe(run_query("SELECT * FROM audit_log ORDER BY audit_id DESC LIMIT 10"), use_container_width=True)

# ---------------- 6. Reports ----------------
elif page.startswith("6"):
    st.title("Reports")
    st.subheader("Repeated violators (2+ violations)")
    st.dataframe(run_query("SELECT v.reg_number, COUNT(*) AS total_violations, SUM(vl.fine_amount) AS total_fine "
                           "FROM violation vl JOIN vehicle v ON v.vehicle_id=vl.vehicle_id "
                           "GROUP BY v.reg_number HAVING COUNT(*) >= 2 ORDER BY total_violations DESC"),
                 use_container_width=True)
    st.subheader("Zones ranked by entries (RANK window function)")
    st.dataframe(run_query("SELECT z.zone_name, COUNT(e.entry_id) AS total_entries, "
                           "RANK() OVER (ORDER BY COUNT(e.entry_id) DESC) AS zone_rank "
                           "FROM parking_zone z LEFT JOIN parking_slot s ON s.zone_id=z.zone_id "
                           "LEFT JOIN entry_log e ON e.slot_id=s.slot_id GROUP BY z.zone_name"),
                 use_container_width=True)
    st.subheader("Hourly demand (CTE)")
    h = run_query("WITH hourly AS (SELECT HOUR(entry_time) AS hr, COUNT(*) AS entries FROM entry_log "
                  "GROUP BY HOUR(entry_time)) SELECT hr, entries FROM hourly ORDER BY hr")
    st.bar_chart(h.set_index("hr"))
    st.subheader("Reserved but did not enter")
    st.dataframe(run_query("SELECT u.name, v.reg_number, r.reservation_id, r.start_time, r.status "
                           "FROM reservation r JOIN users u ON u.user_id=r.user_id "
                           "JOIN vehicle v ON v.vehicle_id=r.vehicle_id "
                           "WHERE r.reservation_id NOT IN (SELECT reservation_id FROM entry_log "
                           "WHERE reservation_id IS NOT NULL) ORDER BY r.reservation_id"),
                 use_container_width=True)

# ---------------- 7. SQL injection ----------------
else:
    st.title("SQL Injection Demo")
    st.write("Search a vehicle by registration number. Try the input:  ' OR '1'='1")
    text = st.text_input("Registration number", value="' OR '1'='1")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Unsafe (string concatenation)")
        unsafe_sql = "SELECT * FROM vehicle WHERE reg_number = '" + text + "'"
        st.code(unsafe_sql, language="sql")
        if st.button("Run unsafe query"):
            try:
                df = run_query(unsafe_sql)
                st.warning(f"{len(df)} rows returned - injection worked!")
                st.dataframe(df)
            except Exception as e:
                st.error(e)
    with c2:
        st.subheader("Safe (prepared statement)")
        st.code("SELECT * FROM vehicle WHERE reg_number = %s", language="sql")
        if st.button("Run safe query"):
            df = run_query("SELECT * FROM vehicle WHERE reg_number = %s", (text,))
            st.success(f"{len(df)} rows returned - injection blocked.")
            st.dataframe(df)