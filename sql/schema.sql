-- =====================================================================
-- Capstone Assignment: Smart Parking Management & Allocation System
-- Course: Database Management System (ETCCMS304)
-- University: K.R. Mangalam University
-- Students: Suman Mishra (2501010308), Sukhvinder Kaur (2501010272), Muskan Kumari (2501010265)
-- Supervisor: Deepika Garg
-- =====================================================================

CREATE DATABASE IF NOT EXISTS smart_parking;
USE smart_parking;

-- Drop existing tables in reverse dependency order
DROP TABLE IF EXISTS payment;
DROP TABLE IF EXISTS violation;
DROP TABLE IF EXISTS visitor_pass;
DROP TABLE IF EXISTS visitor;
DROP TABLE IF EXISTS exit_log;
DROP TABLE IF EXISTS entry_log;
DROP TABLE IF EXISTS reservation;
DROP TABLE IF EXISTS parking_slot;
DROP TABLE IF EXISTS parking_zone;
DROP TABLE IF EXISTS vehicle;
DROP TABLE IF EXISTS parking_user;

-- ---------------------------------------------------------------------
-- 1. parking_user Table (FR1: User Management)
-- ---------------------------------------------------------------------
CREATE TABLE parking_user (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    user_type ENUM('student', 'employee', 'resident', 'security_staff', 'admin') NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. vehicle Table (FR2: Vehicle Management)
-- ---------------------------------------------------------------------
CREATE TABLE vehicle (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    registration_number VARCHAR(20) NOT NULL UNIQUE,
    vehicle_type ENUM('Car', 'Bike', 'EV') NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_vehicle_user FOREIGN KEY (user_id) 
        REFERENCES parking_user(user_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. parking_zone Table (FR3: Zone & Slot Management)
-- ---------------------------------------------------------------------
CREATE TABLE parking_zone (
    zone_id INT AUTO_INCREMENT PRIMARY KEY,
    zone_name VARCHAR(50) NOT NULL UNIQUE,
    location VARCHAR(100) NOT NULL,
    description VARCHAR(255)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. parking_slot Table (FR3 & FR4: Slot Availability)
-- ---------------------------------------------------------------------
CREATE TABLE parking_slot (
    slot_id INT AUTO_INCREMENT PRIMARY KEY,
    zone_id INT NOT NULL,
    slot_number VARCHAR(10) NOT NULL,
    slot_type ENUM('Car', 'Bike', 'EV') NOT NULL,
    slot_status ENUM('Available', 'Occupied', 'Reserved', 'Maintenance') DEFAULT 'Available',
    CONSTRAINT fk_slot_zone FOREIGN KEY (zone_id) 
        REFERENCES parking_zone(zone_id) ON DELETE CASCADE,
    CONSTRAINT uq_zone_slot UNIQUE (zone_id, slot_number)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 5. reservation Table (FR5 & FR6: Reservation & Dynamic Allocation)
-- ---------------------------------------------------------------------
CREATE TABLE reservation (
    reservation_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    slot_id INT NOT NULL,
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,
    reservation_status ENUM('Booked', 'Cancelled', 'Completed', 'No Show') DEFAULT 'Booked',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_res_user FOREIGN KEY (user_id) 
        REFERENCES parking_user(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_res_vehicle FOREIGN KEY (vehicle_id) 
        REFERENCES vehicle(vehicle_id) ON DELETE CASCADE,
    CONSTRAINT fk_res_slot FOREIGN KEY (slot_id) 
        REFERENCES parking_slot(slot_id) ON DELETE CASCADE,
    CONSTRAINT chk_reservation_time CHECK (end_time > start_time)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 6. entry_log Table (FR7: Vehicle Entry Tracking)
-- ---------------------------------------------------------------------
CREATE TABLE entry_log (
    entry_id INT AUTO_INCREMENT PRIMARY KEY,
    reservation_id INT NULL,
    vehicle_id INT NOT NULL,
    entry_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    gate_name VARCHAR(50) NOT NULL DEFAULT 'Main Gate',
    CONSTRAINT fk_entry_res FOREIGN KEY (reservation_id) 
        REFERENCES reservation(reservation_id) ON DELETE SET NULL,
    CONSTRAINT fk_entry_vehicle FOREIGN KEY (vehicle_id) 
        REFERENCES vehicle(vehicle_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 7. exit_log Table (FR7: Vehicle Exit Tracking)
-- ---------------------------------------------------------------------
CREATE TABLE exit_log (
    exit_id INT AUTO_INCREMENT PRIMARY KEY,
    entry_id INT NOT NULL UNIQUE,
    exit_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_exit_entry FOREIGN KEY (entry_id) 
        REFERENCES entry_log(entry_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 8. visitor Table (FR8: Visitor Pass Management)
-- ---------------------------------------------------------------------
CREATE TABLE visitor (
    visitor_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    organization VARCHAR(100) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 9. visitor_pass Table (FR8: Visitor Pass Management)
-- ---------------------------------------------------------------------
CREATE TABLE visitor_pass (
    pass_id INT AUTO_INCREMENT PRIMARY KEY,
    visitor_id INT NOT NULL,
    zone_id INT NOT NULL,
    valid_from DATETIME NOT NULL,
    valid_until DATETIME NOT NULL,
    pass_status ENUM('Issued', 'Used', 'Expired', 'Cancelled') DEFAULT 'Issued',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pass_visitor FOREIGN KEY (visitor_id) 
        REFERENCES visitor(visitor_id) ON DELETE CASCADE,
    CONSTRAINT fk_pass_zone FOREIGN KEY (zone_id) 
        REFERENCES parking_zone(zone_id) ON DELETE CASCADE,
    CONSTRAINT chk_pass_dates CHECK (valid_until > valid_from)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 10. violation Table (FR9: Violation Management)
-- ---------------------------------------------------------------------
CREATE TABLE violation (
    violation_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    user_id INT NOT NULL,
    violation_type VARCHAR(100) NOT NULL,
    details VARCHAR(255),
    violation_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fine_amount DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    violation_status ENUM('Open', 'Resolved', 'Waived') DEFAULT 'Open',
    CONSTRAINT fk_vio_vehicle FOREIGN KEY (vehicle_id) 
        REFERENCES vehicle(vehicle_id) ON DELETE CASCADE,
    CONSTRAINT fk_vio_user FOREIGN KEY (user_id) 
        REFERENCES parking_user(user_id) ON DELETE CASCADE,
    CONSTRAINT chk_fine_amount CHECK (fine_amount >= 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 11. payment Table (FR9: Payment Management)
-- ---------------------------------------------------------------------
CREATE TABLE payment (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    violation_id INT NULL,
    reservation_id INT NULL,
    amount DECIMAL(8,2) NOT NULL,
    paid_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    payment_status ENUM('Paid', 'Pending', 'Failed') DEFAULT 'Paid',
    CONSTRAINT fk_pay_violation FOREIGN KEY (violation_id) 
        REFERENCES violation(violation_id) ON DELETE SET NULL,
    CONSTRAINT fk_pay_reservation FOREIGN KEY (reservation_id) 
        REFERENCES reservation(reservation_id) ON DELETE SET NULL,
    CONSTRAINT chk_payment_amount CHECK (amount >= 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Indexes for Performance (Section 5.5)
-- ---------------------------------------------------------------------
CREATE INDEX idx_slot_zone_status ON parking_slot(zone_id, slot_status);
CREATE INDEX idx_res_slot_time ON reservation(slot_id, start_time, end_time);
CREATE INDEX idx_entry_time ON entry_log(entry_time);

-- ---------------------------------------------------------------------
-- Views (Section 5.4: Current Availability View)
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW v_current_availability AS
SELECT 
    z.zone_id,
    z.zone_name,
    COUNT(s.slot_id) AS total_slots,
    SUM(CASE WHEN s.slot_status = 'Available' THEN 1 ELSE 0 END) AS available_slots,
    SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
    SUM(CASE WHEN s.slot_status = 'Reserved' THEN 1 ELSE 0 END) AS reserved_slots,
    SUM(CASE WHEN s.slot_status = 'Maintenance' THEN 1 ELSE 0 END) AS maintenance_slots
FROM parking_zone z
LEFT JOIN parking_slot s ON z.zone_id = s.zone_id
GROUP BY z.zone_id, z.zone_name;

CREATE OR REPLACE VIEW current_availability AS 
SELECT * FROM v_current_availability;

-- ---------------------------------------------------------------------
-- Function (Section 6.2: Duration Calculation in Minutes)
-- ---------------------------------------------------------------------
DELIMITER //
CREATE FUNCTION fn_duration_minutes(p_entry DATETIME, p_exit DATETIME)
RETURNS INT
DETERMINISTIC
NO SQL
BEGIN
    RETURN TIMESTAMPDIFF(MINUTE, p_entry, p_exit);
END//
DELIMITER ;

-- ---------------------------------------------------------------------
-- Triggers (Section 6.1: Validation & Status Sync Triggers)
-- ---------------------------------------------------------------------
DELIMITER //

-- Trigger 1: Reject invalid reservation time (BR8)
CREATE TRIGGER trg_validate_reservation_time
BEFORE INSERT ON reservation
FOR EACH ROW
BEGIN
    IF NEW.end_time <= NEW.start_time THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Reservation end time must be after start time';
    END IF;
END//

-- Trigger 2: Prevent negative payment amounts
CREATE TRIGGER trg_prevent_negative_payment
BEFORE INSERT ON payment
FOR EACH ROW
BEGIN
    IF NEW.amount < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Payment amount cannot be negative';
    END IF;
END//

-- ---------------------------------------------------------------------
-- Stored Procedures (Section 6.3)
-- ---------------------------------------------------------------------

-- Procedure 1: sp_allocate_slot
-- Finds an available slot of the requested type in a zone, locks it,
-- creates the reservation, and sets slot status to 'Occupied' / 'Reserved'.
CREATE PROCEDURE sp_allocate_slot(
    IN p_user_id INT,
    IN p_vehicle_id INT,
    IN p_zone_id INT,
    IN p_vehicle_type VARCHAR(20),
    IN p_end_time DATETIME
)
BEGIN
    DECLARE v_slot_id INT DEFAULT NULL;

    START TRANSACTION;

    -- Find first available slot matching type with row-lock
    SELECT slot_id INTO v_slot_id
    FROM parking_slot
    WHERE zone_id = p_zone_id
      AND (slot_type = p_vehicle_type OR slot_type = 'Car')
      AND slot_status = 'Available'
    ORDER BY slot_id
    LIMIT 1
    FOR UPDATE;

    IF v_slot_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'No compatible slot is available in this zone';
        ROLLBACK;
    ELSE
        INSERT INTO reservation (user_id, vehicle_id, slot_id, start_time, end_time, reservation_status)
        VALUES (p_user_id, p_vehicle_id, v_slot_id, NOW(), p_end_time, 'Booked');

        UPDATE parking_slot
        SET slot_status = 'Occupied'
        WHERE slot_id = v_slot_id;

        COMMIT;

        SELECT r.reservation_id, r.user_id, r.vehicle_id, s.slot_number, r.reservation_status, s.slot_status
        FROM reservation r
        JOIN parking_slot s ON s.slot_id = r.slot_id
        WHERE r.reservation_id = LAST_INSERT_ID();
    END IF;
END//

-- Procedure 2: sp_record_entry
CREATE PROCEDURE sp_record_entry(
    IN p_reservation_id INT,
    IN p_gate_name VARCHAR(50)
)
BEGIN
    DECLARE v_vehicle_id INT;

    SELECT vehicle_id INTO v_vehicle_id
    FROM reservation
    WHERE reservation_id = p_reservation_id
      AND reservation_status = 'Booked';

    IF v_vehicle_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Valid booked reservation not found for entry';
    ELSE
        INSERT INTO entry_log (reservation_id, vehicle_id, entry_time, gate_name)
        VALUES (p_reservation_id, v_vehicle_id, NOW(), IFNULL(p_gate_name, 'Main Gate'));

        SELECT LAST_INSERT_ID() AS entry_id, p_reservation_id AS reservation_id, NOW() AS entry_time;
    END IF;
END//

-- Procedure 3: sp_record_exit
CREATE PROCEDURE sp_record_exit(
    IN p_entry_id INT,
    IN p_reservation_id INT
)
BEGIN
    DECLARE v_slot_id INT;

    START TRANSACTION;

    INSERT INTO exit_log (entry_id, exit_time)
    VALUES (p_entry_id, NOW());

    IF p_reservation_id IS NOT NULL THEN
        UPDATE reservation
        SET reservation_status = 'Completed'
        WHERE reservation_id = p_reservation_id;

        SELECT slot_id INTO v_slot_id
        FROM reservation
        WHERE reservation_id = p_reservation_id;

        IF v_slot_id IS NOT NULL THEN
            UPDATE parking_slot
            SET slot_status = 'Available'
            WHERE slot_id = v_slot_id;
        END IF;
    END IF;

    COMMIT;
    SELECT p_entry_id AS entry_id, NOW() AS exit_time, 'Visit completed, slot released' AS status_message;
END//

-- Procedure 4: sp_zone_utilization
CREATE PROCEDURE sp_zone_utilization()
BEGIN
    SELECT 
        z.zone_name,
        COUNT(s.slot_id) AS total_slots,
        SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_slots,
        ROUND(IFNULL(SUM(CASE WHEN s.slot_status = 'Occupied' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(s.slot_id), 0), 0), 2) AS utilization_percent
    FROM parking_zone z
    LEFT JOIN parking_slot s ON s.zone_id = z.zone_id
    GROUP BY z.zone_id, z.zone_name
    ORDER BY utilization_percent DESC;
END//

DELIMITER ;
