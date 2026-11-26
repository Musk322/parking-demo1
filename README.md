# Smart Parking Management & Allocation System
### Enterprise Full-Stack Web Application & DBMS Capstone Project

---

## 🏛️ Academic Information

| Item | Details |
| :--- | :--- |
| **Course** | Database Management System (ETCCMS304) |
| **Programme** | B.Tech Computer Science & Engineering (Core) |
| **Semester** | Semester III |
| **University** | **K.R. Mangalam University**, Sohna Road, Gurugram |
| **Faculty Supervisor** | **Deepika Garg** |
| **Section** | D |
| **Submission Date** | November 2026 |

### 👥 Project Group Members

| No. | Student Name | University Roll Number |
| :---: | :--- | :---: |
| **1** | **Suman Mishra** | `2501010308` |
| **2** | **Sukhvinder Kaur** | `2501010272` |
| **3** | **Muskan Kumari** | `2501010265` |

---

## 🌟 Executive Summary & Full-Stack Architecture

This repository hosts the **complete, end-to-end full-stack web implementation** of the **Smart Parking Management & Allocation System** as detailed in our 76-page Capstone Project Report.

### 🏗️ Architecture Stack
1. **Frontend:** Responsive, modern Glassmorphic Single-Page Application (HTML5, CSS3, JavaScript ES6+, FontAwesome, Chart.js) featuring a **real-time 2D interactive parking grid visualizer** across 5 zones (85 bays).
2. **Backend API:** High-performance **FastAPI (Python)** RESTful API with automated OpenAPI / Swagger documentation (`/docs`), Pydantic validation, CORS middleware, and modular routers.
3. **Primary Database (Relational - MySQL 8.0 & SQLite Dual Engine):**
   - 11 normalized tables (3NF / BCNF compliant).
   - Foreign key constraints with cascading deletions, unique constraints, and check constraints (`chk_reservation_time`, `chk_fine_amount`).
   - Stored Procedures: `sp_allocate_slot`, `sp_record_entry`, `sp_record_exit`, `sp_zone_utilization`.
   - Function: `fn_duration_minutes`.
   - View: `current_availability`.
   - Triggers: `trg_validate_reservation_time`, `trg_prevent_negative_payment`.
   - **Initial 300 Seed Records** pre-loaded matching Chapter 5.2 of the project report.
4. **NoSQL Extension (MongoDB):**
   - Database: `smart_parking_nosql`
   - Collection: `entry_exit_events`
   - Implements flexible nested documents, tagging, and MongoDB Aggregation Pipelines (`$group` by zone, `$sort`).
5. **Alternative GUI:** Streamlit interactive application (`app.py`) for quick multi-page testing.

```
+-----------------------------------------------------------------------------------+
|                           SMART PARKING SYSTEM ARCHITECTURE                       |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|  [ Modern Web UI (Port 8000) ]     OR     [ Streamlit Dashboard (Port 8501) ]     |
|          |                                              |                         |
|          v                                              v                         |
|  +-----------------------------------------------------------------------------+  |
|  |                FastAPI RESTful Backend API (Python 3.14)                   |  |
|  |   - /api/zones & slots        - /api/reservations (Dynamic Allocation)     |  |
|  |   - /api/gates (Entry/Exit)   - /api/visitors & passes                     |  |
|  |   - /api/violations & fines   - /api/analytics (Queries 5.1 - 5.8)         |  |
|  |   - /api/nosql/events         - /api/security (SQL Injection Benchmark)    |  |
|  +-----------------------------------------------------------------------------+  |
|          |                                              |                         |
|          v                                              v                         |
|  [ MySQL 8.0 / SQLite Dual Engine ]           [ MongoDB (localhost:27017) ]       |
|  - 11 Normalized Tables (3NF/BCNF)            - Collection: entry_exit_events     |
|  - 300 Initial Seed Records                   - Flexible nested JSON documents    |
|  - Triggers, Procedures, Views                - Aggregation pipeline ($group)     |
+-----------------------------------------------------------------------------------+
```

---

## 🚀 Quick Start Guide (Run in 1 Step)

### Option A: 1-Click Launch (Recommended)
Simply double-click the Windows batch script:
```cmd
start.bat
```
*Or via terminal / command prompt:*
```bash
python run.py
```
> **What this does:**
> 1. Initializes the database with all **11 tables** and verifies all **300 seed records**.
> 2. Connects to local MongoDB `smart_parking_nosql` (or uses an embedded fallback if not installed).
> 3. Starts the backend server and automatically opens your browser at **`http://localhost:8000`**.
> 4. Interactive Swagger documentation is immediately available at **`http://localhost:8000/docs`**.

### Option B: Run in Visual Studio Code
1. Open the repository folder in **VS Code**:
   ```cmd
   code .
   ```
2. Open the built-in terminal (`Ctrl + ~`).
3. Run:
   ```bash
   python run.py
   ```

### Option C: Run Alternative Streamlit GUI
```bash
python -m streamlit run app.py
```

---

## 📊 Relational Database Inventory (300 Records Verified)

As specified in **Chapter 5.2 (Page 21) & Appendix A.2 (Page 74)** of the capstone report, the database contains an exact initial snapshot of **300 records**:

| # | Table Name | Target Rows | Verified Live Rows | Description |
| :-: | :--- | :---: | :---: | :--- |
| 1 | `parking_user` | 30 | **30** | Students, employees, residents, security staff, and administrators |
| 2 | `vehicle` | 30 | **30** | Linked vehicles (Cars, Bikes, EVs) with unique registration numbers |
| 3 | `parking_zone` | 5 | **5** | Academic Block, Administration, Residence, Sports Complex, Library |
| 4 | `parking_slot` | 85 | **85** | 17 slots per zone (`S01` to `S17`) |
| 5 | `reservation` | 40 | **40** | 30 completed reservations + 10 no-shows |
| 6 | `entry_log` | 30 | **30** | Vehicle gate check-ins with timestamps and gate names |
| 7 | `exit_log` | 25 | **25** | Vehicle check-outs linked to entry records |
| 8 | `visitor` | 10 | **10** | External guests, speakers, vendors, and inspectors |
| 9 | `visitor_pass` | 10 | **10** | Temporary passes with validity dates and zone permissions |
| 10 | `violation` | 20 | **20** | Overstay, improper parking, and repeat violations |
| 11 | `payment` | 15 | **15** | Settled penalty payments |
| **TOTAL** | **11 Tables** | **300** | **300** | **100% Target Matched** |

---

## 🎯 Functional Requirements Coverage (FR1 - FR10)

| Requirement | Implementation Detail | Web UI Section |
| :--- | :--- | :--- |
| **FR1: User Management** | Registered user tracking (`student`, `employee`, `resident`, `security_staff`, `admin`). | Tab 2 & Users API |
| **FR2: Vehicle Management** | Unique registration numbers, linked owners, vehicle types (`Car`, `Bike`, `EV`). | Tab 2 & Vehicles API |
| **FR3: Zone & Slot Management** | 5 distinct campus zones, unique slot numbers within zones (`S01` to `S17`). | Tab 1 (Live 2D Grid) |
| **FR4: Availability Search** | Filter slots by zone and vehicle type in real-time. | Tab 1 (Filter Controls) |
| **FR5: Reservation Management** | Check-in schedule booking with `CHECK(end_time > start_time)` and cancellation. | Tab 2 (Manual Reservation) |
| **FR6: Dynamic Allocation** | Stored procedure `sp_allocate_slot` auto-assigns matching slot with concurrency row-locking (`FOR UPDATE`). | Tab 2 (1-Click Dynamic Allocation) |
| **FR7: Entry & Exit Tracking** | Procedures `sp_record_entry` & `sp_record_exit`, function `fn_duration_minutes`, automated slot release. | Tab 3 (Gate Control Terminal) |
| **FR8: Visitor Pass Management** | Issues temporary parking passes, verifies date bounds (`valid_until > valid_from`), and checks status. | Tab 4 (Visitor Pass Portal) |
| **FR9: Violation & Fine Management** | Records violations, fine amounts, and instant payments within single ACID transactions. | Tab 5 (Enforcement Desk) |
| **FR10: Reports & Analytics** | Section 5.3 Queries (5.1 - 5.8) rendered with Chart.js charts, CTE demand, and repeat violators. | Tab 6 (Analytics Dashboard) |

---

## 🔒 Security, RBAC & SQL Injection Demonstration

Located in **Tab 8** of the web application and detailed in **Chapter 8**:
1. **SQL Injection Benchmark:**
   - **Unsafe String Concatenation:** `SELECT * FROM vehicle WHERE registration_number = '' OR '1'='1'` dumps the whole database table due to boolean tautology.
   - **Parameterized Prepared Statement:** `SELECT * FROM vehicle WHERE registration_number = ?` binds input as scalar data, preventing SQL execution and safely returning 0 malicious records.
2. **Role-Based Access Control (RBAC):**
   - `parking_admin`: Full privileges across all tables.
   - `parking_user_role`: Can query slots and manage own reservations. Attempting administrative `DELETE` returns **Error 1142: Permission Denied**.
   - `security_staff`: Authorized to log gate movements and violations, restricted from modifying zone structures.

---

## 🍃 MongoDB NoSQL Event Log Extension

Located in **Tab 7** and detailed in **Chapter 9 & Appendix B**:
- Database: `smart_parking_nosql`
- Collection: `entry_exit_events`
- Implements CRUD operations:
  - `insertMany()` for flexible metadata and nested tags (`['student', 'bike']`).
  - `find({ event_type: 'entry' })` for instant movement querying.
  - Aggregation pipeline:
    ```javascript
    db.entry_exit_events.aggregate([
      { $group: { _id: "$zone", total_events: { $sum: 1 } } },
      { $sort: { total_events: -1 } }
    ]);
    ```

---

## 📁 Repository Structure

```
parking-demo/
├── backend/
│   ├── app.py                # FastAPI main server & router mounter
│   ├── database.py           # Relational engine (MySQL + SQLite zero-config)
│   ├── mongo_service.py      # MongoDB client & in-memory fallback engine
│   ├── models.py             # Pydantic schemas
│   └── routers/
│       ├── overview.py       # Metrics & 300-row verification API
│       ├── zones_slots.py    # Zone & slot availability API
│       ├── users_vehicles.py # User & vehicle registration API
│       ├── reservations.py   # Reservation & dynamic allocation API
│       ├── gates.py          # Entry/exit movement & duration API
│       ├── visitors.py       # Visitor pass management API
│       ├── violations.py     # Violations, fines & transactions API
│       ├── analytics.py      # Queries 5.1 to 5.8 API
│       ├── nosql.py          # MongoDB event logs & aggregation API
│       └── security.py       # SQL injection & RBAC security API
├── frontend/
│   ├── index.html            # Modern Glassmorphic Dashboard SPA
│   ├── css/
│   │   └── styles.css        # Responsive styling & 2D slot styles
│   └── js/
│       └── app.js            # Frontend controller & Chart.js renderer
├── sql/
│   ├── schema.sql            # Full MySQL 8.0 schema (11 tables, triggers, sp, views)
│   ├── seed_data.sql         # 300 verified initial rows
│   ├── queries.sql           # Section 5.3 Queries 5.1 - 5.8
│   └── mongodb_scripts.js    # Chapter 9 NoSQL operations
├── app.py                    # Streamlit GUI runner (SQLite + MySQL)
├── run.py                    # 1-Click full-stack launcher
├── start.bat                 # Windows double-click runner
├── requirements.txt          # Python dependencies
└── README.md                 # Complete project documentation
```

---

## 🎓 Capstone Verification & Viva Defense

- **Schema Normalization:** 1NF (atomic columns), 2NF (no partial dependency), 3NF (transitive dependencies separated into `parking_zone`, `parking_user`, `vehicle`).
- **Concurrency Safety:** `SELECT ... FOR UPDATE` row-level locks prevent race conditions when two users reserve the same slot simultaneously.
- **ACID Transactions:** Full support for `START TRANSACTION`, `COMMIT`, `ROLLBACK`, and `SAVEPOINT`.

*Developed for the Department of Computer Science & Engineering, K.R. Mangalam University.*
