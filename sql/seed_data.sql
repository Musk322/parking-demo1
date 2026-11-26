-- =====================================================================
-- Capstone Assignment: Smart Parking Management & Allocation System
-- 300 Initial Seed Records matching Chapter 5.2 (Page 21 of report)
-- Breakdown:
--   parking_user: 30
--   vehicle:      30
--   parking_zone:  5
--   parking_slot: 85 (17 per zone)
--   reservation:  40
--   entry_log:    30
--   exit_log:     25
--   visitor:      10
--   visitor_pass: 10
--   violation:    20
--   payment:      15
--   Total:       300 records
-- =====================================================================

USE smart_parking;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE payment;
TRUNCATE TABLE violation;
TRUNCATE TABLE visitor_pass;
TRUNCATE TABLE visitor;
TRUNCATE TABLE exit_log;
TRUNCATE TABLE entry_log;
TRUNCATE TABLE reservation;
TRUNCATE TABLE parking_slot;
TRUNCATE TABLE parking_zone;
TRUNCATE TABLE vehicle;
TRUNCATE TABLE parking_user;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- 1. parking_zone (5 rows)
-- ---------------------------------------------------------------------
INSERT INTO parking_zone (zone_id, zone_name, location, description) VALUES
(1, 'Academic Block', 'North Campus', 'Faculty, staff, and student general parking'),
(2, 'Administration', 'Central Campus', 'Administrative block and visitor parking'),
(3, 'Residence', 'East Campus', 'Hostels and campus resident parking zone'),
(4, 'Sports Complex', 'West Campus', 'Sports complex, gym, and arena parking'),
(5, 'Library Block', 'South Campus', 'Central library and study center parking');

-- ---------------------------------------------------------------------
-- 2. parking_user (30 rows)
-- ---------------------------------------------------------------------
INSERT INTO parking_user (user_id, full_name, email, phone, user_type) VALUES
(1, 'Demo User 01', 'user01@example.com', '9800000001', 'student'),
(2, 'Demo User 02', 'user02@example.com', '9800000002', 'student'),
(3, 'Demo User 03', 'user03@example.com', '9800000003', 'student'),
(4, 'Demo User 04', 'user04@example.com', '9800000004', 'student'),
(5, 'Demo User 05', 'user05@example.com', '9800000005', 'student'),
(6, 'Demo User 06', 'user06@example.com', '9800000006', 'student'),
(7, 'Demo User 07', 'user07@example.com', '9800000007', 'student'),
(8, 'Demo User 08', 'user08@example.com', '9800000008', 'student'),
(9, 'Demo User 09', 'user09@example.com', '9800000009', 'student'),
(10, 'Demo User 10', 'user10@example.com', '9800000010', 'student'),
(11, 'Demo User 11', 'user11@example.com', '9800000011', 'employee'),
(12, 'Demo User 12', 'user12@example.com', '9800000012', 'employee'),
(13, 'Demo User 13', 'user13@example.com', '9800000013', 'employee'),
(14, 'Demo User 14', 'user14@example.com', '9800000014', 'employee'),
(15, 'Demo User 15', 'user15@example.com', '9800000015', 'employee'),
(16, 'Demo User 16', 'user16@example.com', '9800000016', 'employee'),
(17, 'Demo User 17', 'user17@example.com', '9800000017', 'employee'),
(18, 'Demo User 18', 'user18@example.com', '9800000018', 'employee'),
(19, 'Demo User 19', 'user19@example.com', '9800000019', 'resident'),
(20, 'Demo User 20', 'user20@example.com', '9800000020', 'resident'),
(21, 'Demo User 21', 'user21@example.com', '9800000021', 'resident'),
(22, 'Demo User 22', 'user22@example.com', '9800000022', 'resident'),
(23, 'Demo User 23', 'user23@example.com', '9800000023', 'resident'),
(24, 'Demo User 24', 'user24@example.com', '9800000024', 'resident'),
(25, 'Demo User 25', 'user25@example.com', '9800000025', 'security_staff'),
(26, 'Demo User 26', 'user26@example.com', '9800000026', 'security_staff'),
(27, 'Demo User 27', 'user27@example.com', '9800000027', 'security_staff'),
(28, 'Demo User 28', 'user28@example.com', '9800000028', 'admin'),
(29, 'Demo User 29', 'user29@example.com', '9800000029', 'admin'),
(30, 'Demo User 30', 'user30@example.com', '9800000030', 'admin');

-- ---------------------------------------------------------------------
-- 3. vehicle (30 rows)
-- ---------------------------------------------------------------------
INSERT INTO vehicle (vehicle_id, user_id, registration_number, vehicle_type) VALUES
(1, 1, 'DEMO-0001', 'Bike'),
(2, 2, 'DEMO-0002', 'Car'),
(3, 3, 'DEMO-0003', 'Bike'),
(4, 4, 'DEMO-0004', 'Car'),
(5, 5, 'DEMO-0005', 'Bike'),
(6, 6, 'DEMO-0006', 'Car'),
(7, 7, 'DEMO-0007', 'Bike'),
(8, 8, 'DEMO-0008', 'Car'),
(9, 9, 'DEMO-0009', 'Bike'),
(10, 10, 'DEMO-0010', 'Car'),
(11, 11, 'DEMO-0011', 'Bike'),
(12, 12, 'DEMO-0012', 'Car'),
(13, 13, 'DEMO-0013', 'EV'),
(14, 14, 'DEMO-0014', 'Car'),
(15, 15, 'DEMO-0015', 'Bike'),
(16, 16, 'DEMO-0016', 'Car'),
(17, 17, 'DEMO-0017', 'EV'),
(18, 18, 'DEMO-0018', 'Car'),
(19, 19, 'DEMO-0019', 'Bike'),
(20, 20, 'DEMO-0020', 'Car'),
(21, 21, 'DEMO-0021', 'EV'),
(22, 22, 'DEMO-0022', 'Car'),
(23, 23, 'DEMO-0023', 'Bike'),
(24, 24, 'DEMO-0024', 'Car'),
(25, 25, 'DEMO-0025', 'Bike'),
(26, 26, 'DEMO-0026', 'Car'),
(27, 27, 'DEMO-0027', 'Bike'),
(28, 28, 'DEMO-0028', 'Car'),
(29, 29, 'DEMO-0029', 'EV'),
(30, 30, 'DEMO-0030', 'Car');

-- ---------------------------------------------------------------------
-- 4. parking_slot (85 rows: 17 slots per zone for 5 zones)
-- ---------------------------------------------------------------------
INSERT INTO parking_slot (slot_id, zone_id, slot_number, slot_type, slot_status) VALUES
-- Zone 1: Academic Block
(1, 1, 'S01', 'Bike', 'Available'),
(2, 1, 'S02', 'Car', 'Available'),
(3, 1, 'S03', 'Bike', 'Available'),
(4, 1, 'S04', 'Car', 'Available'),
(5, 1, 'S05', 'EV', 'Available'),
(6, 1, 'S06', 'Car', 'Available'),
(7, 1, 'S07', 'Bike', 'Available'),
(8, 1, 'S08', 'Car', 'Available'),
(9, 1, 'S09', 'Bike', 'Available'),
(10, 1, 'S10', 'Car', 'Available'),
(11, 1, 'S11', 'Bike', 'Available'),
(12, 1, 'S12', 'Car', 'Available'),
(13, 1, 'S13', 'EV', 'Available'),
(14, 1, 'S14', 'Car', 'Available'),
(15, 1, 'S15', 'Bike', 'Available'),
(16, 1, 'S16', 'Car', 'Available'),
(17, 1, 'S17', 'Car', 'Available'),
-- Zone 2: Administration
(18, 2, 'S01', 'Bike', 'Available'),
(19, 2, 'S02', 'Car', 'Available'),
(20, 2, 'S03', 'Bike', 'Available'),
(21, 2, 'S04', 'Car', 'Available'),
(22, 2, 'S05', 'EV', 'Available'),
(23, 2, 'S06', 'Car', 'Available'),
(24, 2, 'S07', 'Bike', 'Available'),
(25, 2, 'S08', 'Car', 'Available'),
(26, 2, 'S09', 'Bike', 'Available'),
(27, 2, 'S10', 'Car', 'Available'),
(28, 2, 'S11', 'Bike', 'Available'),
(29, 2, 'S12', 'Car', 'Available'),
(30, 2, 'S13', 'EV', 'Available'),
(31, 2, 'S14', 'Car', 'Available'),
(32, 2, 'S15', 'Bike', 'Available'),
(33, 2, 'S16', 'Car', 'Available'),
(34, 2, 'S17', 'Car', 'Available'),
-- Zone 3: Residence
(35, 3, 'S01', 'Bike', 'Available'),
(36, 3, 'S02', 'Car', 'Available'),
(37, 3, 'S03', 'Bike', 'Available'),
(38, 3, 'S04', 'Car', 'Available'),
(39, 3, 'S05', 'EV', 'Available'),
(40, 3, 'S06', 'Car', 'Available'),
(41, 3, 'S07', 'Bike', 'Available'),
(42, 3, 'S08', 'Car', 'Available'),
(43, 3, 'S09', 'Bike', 'Available'),
(44, 3, 'S10', 'Car', 'Available'),
(45, 3, 'S11', 'Bike', 'Available'),
(46, 3, 'S12', 'Car', 'Available'),
(47, 3, 'S13', 'EV', 'Available'),
(48, 3, 'S14', 'Car', 'Available'),
(49, 3, 'S15', 'Bike', 'Available'),
(50, 3, 'S16', 'Car', 'Available'),
(51, 3, 'S17', 'Car', 'Available'),
-- Zone 4: Sports Complex
(52, 4, 'S01', 'Bike', 'Available'),
(53, 4, 'S02', 'Car', 'Available'),
(54, 4, 'S03', 'Bike', 'Available'),
(55, 4, 'S04', 'Car', 'Available'),
(56, 4, 'S05', 'EV', 'Available'),
(57, 4, 'S06', 'Car', 'Available'),
(58, 4, 'S07', 'Bike', 'Available'),
(59, 4, 'S08', 'Car', 'Available'),
(60, 4, 'S09', 'Bike', 'Available'),
(61, 4, 'S10', 'Car', 'Available'),
(62, 4, 'S11', 'Bike', 'Available'),
(63, 4, 'S12', 'Car', 'Available'),
(64, 4, 'S13', 'EV', 'Available'),
(65, 4, 'S14', 'Car', 'Available'),
(66, 4, 'S15', 'Bike', 'Available'),
(67, 4, 'S16', 'Car', 'Available'),
(68, 4, 'S17', 'Car', 'Available'),
-- Zone 5: Library Block
(69, 5, 'S01', 'Bike', 'Available'),
(70, 5, 'S02', 'Car', 'Available'),
(71, 5, 'S03', 'Bike', 'Available'),
(72, 5, 'S04', 'Car', 'Available'),
(73, 5, 'S05', 'EV', 'Available'),
(74, 5, 'S06', 'Car', 'Available'),
(75, 5, 'S07', 'Bike', 'Available'),
(76, 5, 'S08', 'Car', 'Available'),
(77, 5, 'S09', 'Bike', 'Available'),
(78, 5, 'S10', 'Car', 'Available'),
(79, 5, 'S11', 'Bike', 'Available'),
(80, 5, 'S12', 'Car', 'Available'),
(81, 5, 'S13', 'EV', 'Available'),
(82, 5, 'S14', 'Car', 'Available'),
(83, 5, 'S15', 'Bike', 'Available'),
(84, 5, 'S16', 'Car', 'Available'),
(85, 5, 'S17', 'Car', 'Available');

-- ---------------------------------------------------------------------
-- 5. reservation (40 rows: 30 Completed, 10 No Show)
-- ---------------------------------------------------------------------
INSERT INTO reservation (reservation_id, user_id, vehicle_id, slot_id, start_time, end_time, reservation_status) VALUES
(1, 1, 1, 1, '2026-11-14 08:00:00', '2026-11-14 10:00:00', 'Completed'),
(2, 2, 2, 2, '2026-11-14 08:30:00', '2026-11-14 10:30:00', 'Completed'),
(3, 3, 3, 3, '2026-11-14 09:00:00', '2026-11-14 11:00:00', 'Completed'),
(4, 4, 4, 4, '2026-11-14 09:15:00', '2026-11-14 11:15:00', 'Completed'),
(5, 5, 5, 5, '2026-11-14 09:30:00', '2026-11-14 11:30:00', 'Completed'),
(6, 6, 6, 6, '2026-11-14 10:00:00', '2026-11-14 12:00:00', 'Completed'),
(7, 7, 7, 7, '2026-11-14 10:15:00', '2026-11-14 12:15:00', 'Completed'),
(8, 8, 8, 8, '2026-11-14 10:30:00', '2026-11-14 12:30:00', 'Completed'),
(9, 9, 9, 9, '2026-11-14 11:00:00', '2026-11-14 13:00:00', 'Completed'),
(10, 10, 10, 10, '2026-11-14 11:30:00', '2026-11-14 13:30:00', 'Completed'),
(11, 11, 11, 18, '2026-11-14 12:00:00', '2026-11-14 14:00:00', 'Completed'),
(12, 12, 12, 19, '2026-11-14 12:30:00', '2026-11-14 14:30:00', 'Completed'),
(13, 13, 13, 20, '2026-11-14 13:00:00', '2026-11-14 15:00:00', 'Completed'),
(14, 14, 14, 21, '2026-11-14 13:30:00', '2026-11-14 15:30:00', 'Completed'),
(15, 15, 15, 22, '2026-11-14 14:00:00', '2026-11-14 16:00:00', 'Completed'),
(16, 16, 16, 35, '2026-11-14 14:30:00', '2026-11-14 16:30:00', 'Completed'),
(17, 17, 17, 36, '2026-11-14 15:00:00', '2026-11-14 17:00:00', 'Completed'),
(18, 18, 18, 37, '2026-11-14 15:30:00', '2026-11-14 17:30:00', 'Completed'),
(19, 19, 19, 38, '2026-11-14 16:00:00', '2026-11-14 18:00:00', 'Completed'),
(20, 20, 20, 39, '2026-11-14 16:30:00', '2026-11-14 18:30:00', 'Completed'),
(21, 21, 21, 52, '2026-11-14 17:00:00', '2026-11-14 19:00:00', 'Completed'),
(22, 22, 22, 53, '2026-11-14 17:30:00', '2026-11-14 19:30:00', 'Completed'),
(23, 23, 23, 54, '2026-11-14 18:00:00', '2026-11-14 20:00:00', 'Completed'),
(24, 24, 24, 55, '2026-11-14 18:30:00', '2026-11-14 20:30:00', 'Completed'),
(25, 25, 25, 56, '2026-11-14 19:00:00', '2026-11-14 21:00:00', 'Completed'),
(26, 26, 26, 69, '2026-11-14 19:30:00', '2026-11-14 21:30:00', 'Completed'),
(27, 27, 27, 70, '2026-11-14 20:00:00', '2026-11-14 22:00:00', 'Completed'),
(28, 28, 28, 71, '2026-11-14 20:30:00', '2026-11-14 22:30:00', 'Completed'),
(29, 29, 29, 72, '2026-11-14 21:00:00', '2026-11-14 23:00:00', 'Completed'),
(30, 30, 30, 73, '2026-11-14 21:30:00', '2026-11-14 23:30:00', 'Completed'),
-- 10 No Show reservations (Query 5.6 & Report page 25/37)
(31, 1, 1, 11, '2026-11-15 09:00:00', '2026-11-15 11:00:00', 'No Show'),
(32, 2, 2, 12, '2026-11-15 09:30:00', '2026-11-15 11:30:00', 'No Show'),
(33, 3, 3, 13, '2026-11-15 10:00:00', '2026-11-15 12:00:00', 'No Show'),
(34, 4, 4, 14, '2026-11-15 10:30:00', '2026-11-15 12:30:00', 'No Show'),
(35, 5, 5, 15, '2026-11-15 11:00:00', '2026-11-15 13:00:00', 'No Show'),
(36, 6, 6, 25, '2026-11-15 11:30:00', '2026-11-15 13:30:00', 'No Show'),
(37, 7, 7, 26, '2026-11-15 12:00:00', '2026-11-15 14:00:00', 'No Show'),
(38, 8, 8, 27, '2026-11-15 12:30:00', '2026-11-15 14:30:00', 'No Show'),
(39, 9, 9, 41, '2026-11-15 13:00:00', '2026-11-15 15:00:00', 'No Show'),
(40, 10, 10, 42, '2026-11-15 13:30:00', '2026-11-15 15:30:00', 'No Show');

-- ---------------------------------------------------------------------
-- 6. entry_log (30 rows linked to reservations 1-30)
-- ---------------------------------------------------------------------
INSERT INTO entry_log (entry_id, reservation_id, vehicle_id, entry_time, gate_name) VALUES
(1, 1, 1, '2026-11-14 08:02:00', 'Main Gate'),
(2, 2, 2, '2026-11-14 08:31:00', 'North Gate'),
(3, 3, 3, '2026-11-14 09:05:00', 'Main Gate'),
(4, 4, 4, '2026-11-14 09:18:00', 'East Gate'),
(5, 5, 5, '2026-11-14 09:32:00', 'Main Gate'),
(6, 6, 6, '2026-11-14 10:04:00', 'North Gate'),
(7, 7, 7, '2026-11-14 10:16:00', 'Main Gate'),
(8, 8, 8, '2026-11-14 10:33:00', 'West Gate'),
(9, 9, 9, '2026-11-14 11:02:00', 'Main Gate'),
(10, 10, 10, '2026-11-14 11:35:00', 'North Gate'),
(11, 11, 11, '2026-11-14 12:01:00', 'Main Gate'),
(12, 12, 12, '2026-11-14 12:34:00', 'East Gate'),
(13, 13, 13, '2026-11-14 13:03:00', 'Main Gate'),
(14, 14, 14, '2026-11-14 13:31:00', 'North Gate'),
(15, 15, 15, '2026-11-14 14:02:00', 'Main Gate'),
(16, 16, 16, '2026-11-14 14:35:00', 'West Gate'),
(17, 17, 17, '2026-11-14 15:01:00', 'Main Gate'),
(18, 18, 18, '2026-11-14 15:33:00', 'North Gate'),
(19, 19, 19, '2026-11-14 16:04:00', 'Main Gate'),
(20, 20, 20, '2026-11-14 16:32:00', 'East Gate'),
(21, 21, 21, '2026-11-14 17:05:00', 'Main Gate'),
(22, 22, 22, '2026-11-14 17:31:00', 'North Gate'),
(23, 23, 23, '2026-11-14 18:02:00', 'Main Gate'),
(24, 24, 24, '2026-11-14 18:34:00', 'West Gate'),
(25, 25, 25, '2026-11-14 19:01:00', 'Main Gate'),
(26, 26, 26, '2026-11-14 19:35:00', 'North Gate'),
(27, 27, 27, '2026-11-14 20:02:00', 'Main Gate'),
(28, 28, 28, '2026-11-14 20:33:00', 'East Gate'),
(29, 29, 29, '2026-11-14 21:05:00', 'Main Gate'),
(30, 30, 30, '2026-11-14 21:32:00', 'North Gate');

-- ---------------------------------------------------------------------
-- 7. exit_log (25 rows linked to entry_id 1-25)
-- ---------------------------------------------------------------------
INSERT INTO exit_log (exit_id, entry_id, exit_time) VALUES
(1, 1, '2026-11-14 09:58:00'),
(2, 2, '2026-11-14 10:28:00'),
(3, 3, '2026-11-14 11:02:00'),
(4, 4, '2026-11-14 11:14:00'),
(5, 5, '2026-11-14 11:29:00'),
(6, 6, '2026-11-14 12:02:00'),
(7, 7, '2026-11-14 12:12:00'),
(8, 8, '2026-11-14 12:28:00'),
(9, 9, '2026-11-14 13:01:00'),
(10, 10, '2026-11-14 13:30:00'),
(11, 11, '2026-11-14 13:59:00'),
(12, 12, '2026-11-14 14:28:00'),
(13, 13, '2026-11-14 15:02:00'),
(14, 14, '2026-11-14 15:29:00'),
(15, 15, '2026-11-14 16:01:00'),
(16, 16, '2026-11-14 16:31:00'),
(17, 17, '2026-11-14 17:02:00'),
(18, 18, '2026-11-14 17:28:00'),
(19, 19, '2026-11-14 17:59:00'),
(20, 20, '2026-11-14 18:31:00'),
(21, 21, '2026-11-14 18:58:00'),
(22, 22, '2026-11-14 19:29:00'),
(23, 23, '2026-11-14 20:01:00'),
(24, 24, '2026-11-14 20:28:00'),
(25, 25, '2026-11-14 20:59:00');

-- ---------------------------------------------------------------------
-- 8. visitor (10 rows)
-- ---------------------------------------------------------------------
INSERT INTO visitor (visitor_id, full_name, phone, organization) VALUES
(1, 'Visitor 01', '9888000001', 'Guest - Deloitte'),
(2, 'Visitor 02', '9888000002', 'Guest - Microsoft'),
(3, 'Visitor 03', '9888000003', 'Guest - TCS'),
(4, 'Visitor 04', '9888000004', 'Guest - KPMG'),
(5, 'Visitor 05', '9888000005', 'Guest - EY'),
(6, 'Visitor 06', '9888000006', 'Parent - Academic Meet'),
(7, 'Visitor 07', '9888000007', 'Vendor - Tech Supply'),
(8, 'Visitor 08', '9888000008', 'Auditor - ISO Quality'),
(9, 'Visitor 09', '9888000009', 'Guest Speaker - Seminar'),
(10, 'Visitor 10', '9888000010', 'Inspector - UGC Board');

-- ---------------------------------------------------------------------
-- 9. visitor_pass (10 rows)
-- ---------------------------------------------------------------------
INSERT INTO visitor_pass (pass_id, visitor_id, zone_id, valid_from, valid_until, pass_status) VALUES
(1, 1, 1, '2026-11-14 08:00:00', '2026-11-14 18:00:00', 'Used'),
(2, 2, 2, '2026-11-14 09:00:00', '2026-11-14 17:00:00', 'Used'),
(3, 3, 2, '2026-11-14 09:30:00', '2026-11-14 16:30:00', 'Used'),
(4, 4, 3, '2026-11-14 10:00:00', '2026-11-14 18:00:00', 'Used'),
(5, 5, 1, '2026-11-14 10:30:00', '2026-11-14 17:30:00', 'Used'),
(6, 6, 4, '2026-11-15 08:00:00', '2026-11-15 18:00:00', 'Issued'),
(7, 7, 5, '2026-11-15 09:00:00', '2026-11-15 17:00:00', 'Issued'),
(8, 8, 2, '2026-11-15 10:00:00', '2026-11-15 18:00:00', 'Issued'),
(9, 9, 1, '2026-11-13 09:00:00', '2026-11-13 17:00:00', 'Expired'),
(10, 10, 2, '2026-11-13 10:00:00', '2026-11-13 16:00:00', 'Cancelled');

-- ---------------------------------------------------------------------
-- 10. violation (20 rows, including repeat violators from Query 5.5)
-- ---------------------------------------------------------------------
INSERT INTO violation (violation_id, vehicle_id, user_id, violation_type, details, violation_time, fine_amount, violation_status) VALUES
(1, 1, 1, 'Overstay', 'Exceeded reserved duration by 60 mins', '2026-11-12 14:00:00', 300.00, 'Resolved'),
(2, 2, 2, 'Improper Parking', 'Parked over line in S02', '2026-11-12 15:30:00', 200.00, 'Resolved'),
(3, 3, 3, 'Overstay', 'Exceeded reserved duration by 45 mins', '2026-11-12 16:00:00', 300.00, 'Resolved'),
(4, 4, 4, 'Improper Parking', 'Parked in EV spot with petrol car', '2026-11-12 17:00:00', 200.00, 'Resolved'),
(5, 5, 5, 'Overstay', 'Vehicle parked beyond allowed hours', '2026-11-12 18:15:00', 300.00, 'Resolved'),
(6, 6, 6, 'Overstay', 'Exceeded reservation limit', '2026-11-13 10:00:00', 300.00, 'Resolved'),
(7, 7, 7, 'Improper Parking', 'Double parked behind another car', '2026-11-13 11:30:00', 200.00, 'Resolved'),
(8, 8, 8, 'Overstay', 'Parked in visitor slot all afternoon', '2026-11-13 13:00:00', 300.00, 'Resolved'),
(9, 9, 9, 'Improper Parking', 'Bike parked in car slot', '2026-11-13 14:20:00', 200.00, 'Resolved'),
(10, 10, 10, 'Overstay', 'Overstayed by 2 hours in Academic zone', '2026-11-13 16:00:00', 300.00, 'Resolved'),
-- Repeat violations (vehicles 1 to 10 have 2 violations each -> Query 5.5)
(11, 1, 1, 'Improper Parking', 'Second violation: Blocking pedestrian way', '2026-11-14 09:00:00', 200.00, 'Resolved'),
(12, 2, 2, 'Overstay', 'Second violation: Overstayed by 30 mins', '2026-11-14 10:45:00', 300.00, 'Resolved'),
(13, 3, 3, 'Improper Parking', 'Second violation: Parked on curb', '2026-11-14 12:00:00', 200.00, 'Resolved'),
(14, 4, 4, 'Overstay', 'Second violation: Overstay in admin zone', '2026-11-14 13:30:00', 300.00, 'Resolved'),
(15, 5, 5, 'Improper Parking', 'Second violation: Bike without campus permit', '2026-11-14 15:00:00', 200.00, 'Resolved'),
(16, 6, 6, 'Unauthorized', 'Unregistered parking after hours', '2026-11-15 08:30:00', 500.00, 'Open'),
(17, 7, 7, 'Overstay', 'Overstayed in sports complex', '2026-11-15 10:15:00', 300.00, 'Open'),
(18, 8, 8, 'Blocking Exit', 'Parked in emergency exit lane', '2026-11-15 11:45:00', 500.00, 'Open'),
(19, 9, 9, 'Overstay', 'Overstay in library lot', '2026-11-15 14:00:00', 300.00, 'Open'),
(20, 10, 10, 'Improper Parking', 'Parked across two bays', '2026-11-15 16:30:00', 200.00, 'Open');

-- ---------------------------------------------------------------------
-- 11. payment (15 rows linked to violations 1-15)
-- ---------------------------------------------------------------------
INSERT INTO payment (payment_id, violation_id, reservation_id, amount, paid_at, payment_status) VALUES
(1, 1, NULL, 300.00, '2026-11-12 14:30:00', 'Paid'),
(2, 2, NULL, 200.00, '2026-11-12 16:00:00', 'Paid'),
(3, 3, NULL, 300.00, '2026-11-12 16:45:00', 'Paid'),
(4, 4, NULL, 200.00, '2026-11-12 17:30:00', 'Paid'),
(5, 5, NULL, 300.00, '2026-11-12 19:00:00', 'Paid'),
(6, 6, NULL, 300.00, '2026-11-13 10:45:00', 'Paid'),
(7, 7, NULL, 200.00, '2026-11-13 12:15:00', 'Paid'),
(8, 8, NULL, 300.00, '2026-11-13 13:45:00', 'Paid'),
(9, 9, NULL, 200.00, '2026-11-13 15:00:00', 'Paid'),
(10, 10, NULL, 300.00, '2026-11-13 16:30:00', 'Paid'),
(11, 11, NULL, 200.00, '2026-11-14 09:30:00', 'Paid'),
(12, 12, NULL, 300.00, '2026-11-14 11:15:00', 'Paid'),
(13, 13, NULL, 200.00, '2026-11-14 12:30:00', 'Paid'),
(14, 14, NULL, 300.00, '2026-11-14 14:00:00', 'Paid'),
(15, 15, NULL, 200.00, '2026-11-14 15:30:00', 'Paid');

-- ---------------------------------------------------------------------
-- Verification Query (Initial 300 Records Verification - Page 21/74)
-- ---------------------------------------------------------------------
SELECT 'parking_user' AS table_name, COUNT(*) AS total_rows FROM parking_user
UNION ALL SELECT 'vehicle', COUNT(*) FROM vehicle
UNION ALL SELECT 'parking_zone', COUNT(*) FROM parking_zone
UNION ALL SELECT 'parking_slot', COUNT(*) FROM parking_slot
UNION ALL SELECT 'reservation', COUNT(*) FROM reservation
UNION ALL SELECT 'entry_log', COUNT(*) FROM entry_log
UNION ALL SELECT 'exit_log', COUNT(*) FROM exit_log
UNION ALL SELECT 'visitor', COUNT(*) FROM visitor
UNION ALL SELECT 'visitor_pass', COUNT(*) FROM visitor_pass
UNION ALL SELECT 'violation', COUNT(*) FROM violation
UNION ALL SELECT 'payment', COUNT(*) FROM payment;
