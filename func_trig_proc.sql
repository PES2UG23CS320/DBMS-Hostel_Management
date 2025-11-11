-- -------------------------
-- TRIGGERS
-- -------------------------

-- 1) BEFORE INSERT: prevent adding student to non-existent/full room
DROP TRIGGER IF EXISTS trg_student_before_insert;
DELIMITER $$
CREATE TRIGGER trg_student_before_insert
BEFORE INSERT ON Student
FOR EACH ROW
BEGIN
  DECLARE v_count INT DEFAULT 0;
  DECLARE v_capacity INT;

  IF NEW.room_id IS NOT NULL THEN
    SELECT COUNT(*) INTO v_count FROM Student WHERE room_id = NEW.room_id;
    SELECT capacity INTO v_capacity FROM Room WHERE room_id = NEW.room_id LIMIT 1;

    IF v_capacity IS NULL THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room does not exist.';
    END IF;

    IF v_count >= v_capacity THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room is full. Cannot add student.';
    END IF;
  END IF;
END$$
DELIMITER ;

-- ============================================================================================================
-- 2) BEFORE UPDATE: prevent moving student into non-existent/full room
DROP TRIGGER IF EXISTS trg_student_before_update;
DELIMITER $$
CREATE TRIGGER trg_student_before_update
BEFORE UPDATE ON Student
FOR EACH ROW
BEGIN
  DECLARE v_count2 INT DEFAULT 0;
  DECLARE v_capacity2 INT;

  IF NEW.room_id IS NOT NULL AND (OLD.room_id IS NULL OR OLD.room_id <> NEW.room_id) THEN
    SELECT COUNT(*) INTO v_count2 FROM Student WHERE room_id = NEW.room_id;
    SELECT capacity INTO v_capacity2 FROM Room WHERE room_id = NEW.room_id LIMIT 1;

    IF v_capacity2 IS NULL THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room does not exist.';
    END IF;

    IF v_count2 >= v_capacity2 THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room is full. Cannot move student.';
    END IF;
  END IF;
END$$
DELIMITER ;
-- =================================================================================================================
-- 3) AFTER INSERT on Student: update Room.status based on occupancy
DROP TRIGGER IF EXISTS trg_room_status_after_insert;
DELIMITER $$
CREATE TRIGGER trg_room_status_after_insert
AFTER INSERT ON Student
FOR EACH ROW
BEGIN
  DECLARE cur_count INT DEFAULT 0;
  DECLARE cap INT;

  IF NEW.room_id IS NOT NULL THEN
    SELECT COUNT(*) INTO cur_count FROM Student WHERE room_id = NEW.room_id;
    SELECT capacity INTO cap FROM Room WHERE room_id = NEW.room_id LIMIT 1;

    IF cap IS NOT NULL THEN
      IF cur_count >= cap THEN
        UPDATE Room SET status = 'Occupied' WHERE room_id = NEW.room_id;
      ELSE
        UPDATE Room SET status = 'Available' WHERE room_id = NEW.room_id;
      END IF;
    END IF;
  END IF;
END$$
DELIMITER ;

-- =================================================================================================
-- 4) AFTER DELETE on Student: update Room.status based on occupancy
DROP TRIGGER IF EXISTS trg_room_status_after_delete;
DELIMITER $$
CREATE TRIGGER trg_room_status_after_delete
AFTER DELETE ON Student
FOR EACH ROW
BEGIN
  DECLARE cur_count INT DEFAULT 0;
  DECLARE cap INT;

  IF OLD.room_id IS NOT NULL THEN
    SELECT COUNT(*) INTO cur_count FROM Student WHERE room_id = OLD.room_id;
    SELECT capacity INTO cap FROM Room WHERE room_id = OLD.room_id LIMIT 1;

    IF cap IS NOT NULL THEN
      IF cur_count = 0 THEN
        UPDATE Room SET status = 'Available' WHERE room_id = OLD.room_id;
      ELSEIF cur_count < cap THEN
        UPDATE Room SET status = 'Partially Occupied' WHERE room_id = OLD.room_id;
      ELSE
        UPDATE Room SET status = 'Occupied' WHERE room_id = OLD.room_id;
      END IF;
    END IF;
  END IF;
END$$
DELIMITER ;

-- -------------------------
-- STORED PROCEDURES
-- -------------------------

-- assign_room(srn, room_id): capacity check then assign
DROP PROCEDURE IF EXISTS assign_room;
DELIMITER $$
CREATE PROCEDURE assign_room(IN p_srn VARCHAR(20), IN p_room_id INT)
BEGIN
  DECLARE v_capacity INT;
  DECLARE v_count INT;
  SELECT capacity INTO v_capacity FROM Room WHERE room_id = p_room_id;
  IF v_capacity IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room does not exist.';
  END IF;

  SELECT COUNT(*) INTO v_count FROM Student WHERE room_id = p_room_id;
  IF v_count >= v_capacity THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room is full. Cannot assign.';
  END IF;

  UPDATE Student SET room_id = p_room_id WHERE SRN = p_srn;
  IF ROW_COUNT() = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Student SRN not found.';
  END IF;
END$$
DELIMITER ;

-- mark_fee_paid(txn_id, date): mark fee as paid on given date
DROP PROCEDURE IF EXISTS mark_fee_paid;
DELIMITER $$
CREATE PROCEDURE mark_fee_paid(IN p_txn INT, IN p_date DATE)
BEGIN
  UPDATE Fee SET status = 'Paid', date_of_payment = p_date
  WHERE transaction_id = p_txn;
  IF ROW_COUNT() = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Transaction ID not found.';
  END IF;
END$$
DELIMITER ;

-- get_room_occupancy(room_id): returns room info + current count
DROP PROCEDURE IF EXISTS get_room_occupancy;
DELIMITER $$
CREATE PROCEDURE get_room_occupancy(IN p_room_id INT)
BEGIN
  SELECT r.room_id, r.room_number, r.capacity, COUNT(s.SRN) AS current_count
  FROM Room r
  LEFT JOIN Student s ON r.room_id = s.room_id
  WHERE r.room_id = p_room_id
  GROUP BY r.room_id, r.room_number, r.capacity;
END$$
DELIMITER ;

-- -------------------------
-- FUNCTIONS
-- -------------------------

-- total_pending_amount(srn): sum of pending fees for a student
DROP FUNCTION IF EXISTS total_pending_amount;
DELIMITER $$
CREATE FUNCTION total_pending_amount(p_srn VARCHAR(20))
RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
  DECLARE total DECIMAL(10,2);
  SELECT COALESCE(SUM(amount),0) INTO total
  FROM Fee
  WHERE SRN = p_srn AND status = 'Pending';
  RETURN total;
END$$
DELIMITER ;


-- ============================================================
