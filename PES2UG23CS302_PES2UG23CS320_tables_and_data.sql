
create schema project_302_320;
use  project_302_320;

-- Hostel
CREATE TABLE Hostel (
    hostel_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Staff
CREATE TABLE Staff (
    staff_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    designation VARCHAR(50) NOT NULL,
    salary DECIMAL(10,2) CHECK (salary >= 0),
    contact VARCHAR(15) UNIQUE NOT NULL,
    hostel_id INT,
    FOREIGN KEY (hostel_id) REFERENCES Hostel(hostel_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);


-- Room
CREATE TABLE Room (
    room_id INT PRIMARY KEY,
    room_number VARCHAR(10) UNIQUE NOT NULL,
    capacity INT CHECK (capacity > 0),
    status VARCHAR(20) DEFAULT 'Available',
    hostel_id INT NOT NULL,
    FOREIGN KEY (hostel_id) REFERENCES Hostel(hostel_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);


-- STUDENT TABLE
CREATE TABLE Student (
    SRN VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    contact VARCHAR(15) UNIQUE NOT NULL,
    address VARCHAR(200),
    admission_date DATE NOT NULL,
    sem INT CHECK (sem >= 1 AND sem <= 8),
    hostel_id INT,
    room_id INT,
    FOREIGN KEY (hostel_id) REFERENCES Hostel(hostel_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ========================
-- WIFI TABLE
-- ========================
CREATE TABLE Wifi (
    SRN VARCHAR(20),
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(50) NOT NULL,
    PRIMARY KEY (SRN),
    FOREIGN KEY (SRN) REFERENCES Student(SRN)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);


-- FEE TABLE
CREATE TABLE Fee (
    transaction_id INT PRIMARY KEY,
    amount DECIMAL(10,2) CHECK (amount > 0),
    status VARCHAR(20) DEFAULT 'Pending',
    date_of_payment DATE,
    SRN VARCHAR(20) NOT NULL,
    FOREIGN KEY (SRN) REFERENCES Student(SRN)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- COMPLAINT TABLE
CREATE TABLE Complaint (
    complaint_id INT PRIMARY KEY,
    lodge_date DATE NOT NULL,
    category VARCHAR(50) NOT NULL,
    resolved_status VARCHAR(20) DEFAULT 'Pending',
    SRN VARCHAR(20) NOT NULL,
    FOREIGN KEY (SRN) REFERENCES Student(SRN)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- WardenLogin
CREATE TABLE WardenLogin (
staff_id INT PRIMARY KEY,
password VARCHAR(100) NOT NULL,
FOREIGN KEY (staff_id) REFERENCES Staff(staff_id)
ON DELETE CASCADE
ON UPDATE CASCADE
);
-- -------------------------------------------------------------------------------------------------------
-- Adding Data

-- HOSTEL
INSERT INTO Hostel VALUES 
(1, 'A Block'),
(2, 'B Block'),
(3, 'C Block'),
(4, 'D Block'),
(5, 'E Block');

-- STAFF
INSERT INTO Staff VALUES
(101, 'Ravi Kumar', 'Warden', 55000, '9876543210', 1),
(102, 'Meena Rao', 'Cook', 30000, '9123456780', 1),
(103, 'Suresh Nair', 'Warden', 52000, '9988776655', 2),
(104, 'Geetha R', 'Housekeeping', 25000, '9090909090', 2),
(105, 'Arun P', 'Security', 22000, '9191919191', 3);

-- ROOM
INSERT INTO Room VALUES
(201, 'A101', 2, 'Available', 1),
(202, 'A102', 2, 'Occupied', 1),
(203, 'B201', 2, 'Available', 2),
(204, 'C301', 2, 'Occupied', 3),
(205, 'D401', 1, 'Available', 4);

-- STUDENT
INSERT INTO Student VALUES
('PES2UG25CS001', 'Akash Verma', '8888888888', 'Delhi', '2022-07-01', 5, 1, 201),
('PES2UG25CS002', 'Priya Sharma', '7777777777', 'Mumbai', '2021-08-12', 7, 1, 202),
('PES2UG25CS003', 'Rahul Singh', '6666666666', 'Bangalore', '2023-01-05', 3, 2, 203),
('PES2UG25CS004', 'Sneha Rao', '5555555555', 'Chennai', '2022-09-10', 4, 3, 204),
('PES2UG25CS005', 'Arjun Das', '4444444444', 'Kolkata', '2023-02-20', 2, 4, 205);

-- WIFI
INSERT INTO Wifi VALUES
('PES2UG25CS001', 'akash.v', 'pass123'),
('PES2UG25CS002', 'priya.s', 'secure456'),
('PES2UG25CS003', 'rahul.s', 'rahul@789'),
('PES2UG25CS004', 'sneha.r', 'sneha@321'),
('PES2UG25CS005', 'arjun.d', 'arjun@111');

-- FEE
INSERT INTO Fee VALUES
(301, 50000, 'Paid', '2023-08-01', 'PES2UG25CS001'),
(302, 48000, 'Pending', NULL, 'PES2UG25CS002'),
(303, 45000, 'Paid', '2023-08-15', 'PES2UG25CS003'),
(304, 47000, 'Paid', '2023-09-01', 'PES2UG25CS004'),
(305, 46000, 'Pending', NULL, 'PES2UG25CS005');

-- COMPLAINT
INSERT INTO Complaint VALUES
(401, '2023-09-01', 'Water Issue', 'Resolved', 'PES2UG25CS001'),
(402, '2023-09-05', 'WiFi Issue', 'Pending', 'PES2UG25CS002'),
(403, '2023-09-10', 'Mess Food', 'Resolved', 'PES2UG25CS003'),
(404, '2023-09-15', 'Electricity', 'Pending', 'PES2UG25CS004'),
(405, '2023-09-20', 'Cleaning', 'Pending', 'PES2UG25CS005');

-- WardenLogin
INSERT INTO WardenLogin VALUES ('101', 'warden123');

-- ------------------------------------------------------------------------------------------

DESCRIBE Hostel;
SELECT * FROM Hostel;

DESCRIBE Staff;
SELECT * FROM Staff;

DESCRIBE Room;
SELECT * FROM Room;

DESCRIBE Student;
SELECT * FROM Student;

DESCRIBE Wifi;
SELECT * FROM Wifi;

DESCRIBE Fee;
SELECT * FROM Fee;

DESCRIBE Complaint;
SELECT * FROM Complaint;

DESCRIBE WardenLogin;
SELECT * FROM WardenLogin;