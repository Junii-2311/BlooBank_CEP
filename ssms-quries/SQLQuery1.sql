-- ============================================================================
-- PHASE 4: SQL IMPLEMENTATION
-- Blood Bank Management System
-- Database: Microsoft SQL Server (T-SQL)
-- ============================================================================

-- ============================================================================
-- SECTION 1: DATABASE CREATION
-- ============================================================================

-- Drop database if exists (for clean installation)
IF EXISTS (SELECT name FROM sys.databases WHERE name = 'blood_bank_management')
BEGIN
    ALTER DATABASE blood_bank_management SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE blood_bank_management;
END
GO

-- Create the database
CREATE DATABASE blood_bank_management;
GO

-- Use the database
USE blood_bank_management;
GO

-- ============================================================================
-- SECTION 2: TABLE CREATION
-- Order: Independent tables first, then dependent tables
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 2.1 BLOOD_GROUP Table (Master/Lookup Table)
-- Independent table - no foreign keys
-- ----------------------------------------------------------------------------
CREATE TABLE BloodGroup (
    blood_group_id INT IDENTITY(1,1),
    group_name VARCHAR(5) NOT NULL,
    can_donate_to VARCHAR(50) NOT NULL,
    can_receive_from VARCHAR(50) NOT NULL,
    
    -- Primary Key
    CONSTRAINT pk_blood_group PRIMARY KEY (blood_group_id),
    
    -- Unique Constraint
    CONSTRAINT uk_group_name UNIQUE (group_name)
);
GO

-- ----------------------------------------------------------------------------
-- 2.2 STAFF Table
-- Independent table - no foreign keys
-- ----------------------------------------------------------------------------
CREATE TABLE Staff (
    staff_id INT IDENTITY(1,1),
    employee_code VARCHAR(20) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    role VARCHAR(10) NOT NULL DEFAULT 'Staff',
    password_hash VARCHAR(255) NOT NULL,
    hire_date DATE NOT NULL,
    is_active BIT DEFAULT 1,
    last_login DATETIME NULL,
    
    -- Primary Key
    CONSTRAINT pk_staff PRIMARY KEY (staff_id),
    
    -- Unique Constraints
    CONSTRAINT uk_employee_code UNIQUE (employee_code),
    CONSTRAINT uk_staff_email UNIQUE (email),
    
    -- Check Constraint for role
    CONSTRAINT chk_staff_role CHECK (role IN ('Admin', 'Staff'))
);
GO

-- ----------------------------------------------------------------------------
-- 2.3 HOSPITAL Table
-- Independent table - no foreign keys
-- ----------------------------------------------------------------------------
CREATE TABLE Hospital (
    hospital_id INT IDENTITY(1,1),
    hospital_name VARCHAR(100) NOT NULL,
    license_number VARCHAR(50) NOT NULL,
    address VARCHAR(255) NOT NULL,
    city VARCHAR(50) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    email VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BIT DEFAULT 1,
    registration_date DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    
    -- Primary Key
    CONSTRAINT pk_hospital PRIMARY KEY (hospital_id),
    
    -- Unique Constraints
    CONSTRAINT uk_license_number UNIQUE (license_number),
    CONSTRAINT uk_hospital_email UNIQUE (email)
);
GO

-- ----------------------------------------------------------------------------
-- 2.4 DONOR Table
-- Depends on: BloodGroup
-- ----------------------------------------------------------------------------
CREATE TABLE Donor (
    donor_id INT IDENTITY(1,1),
    national_id VARCHAR(20) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10) NOT NULL,
    blood_group_id INT NOT NULL,
    phone VARCHAR(15) NOT NULL,
    email VARCHAR(100) NULL,
    address VARCHAR(255) NOT NULL,
    city VARCHAR(50) NOT NULL,
    weight DECIMAL(5,2) NOT NULL,
    registration_date DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    is_eligible BIT DEFAULT 1,
    last_donation_date DATE NULL,
    
    -- Primary Key
    CONSTRAINT pk_donor PRIMARY KEY (donor_id),
    
    -- Unique Constraints
    CONSTRAINT uk_national_id UNIQUE (national_id),
    CONSTRAINT uk_donor_email UNIQUE (email),
    
    -- Foreign Key
    CONSTRAINT fk_donor_blood_group 
        FOREIGN KEY (blood_group_id) 
        REFERENCES BloodGroup(blood_group_id)
        ON DELETE NO ACTION
        ON UPDATE CASCADE,
    
    -- Check Constraints
    CONSTRAINT chk_donor_gender CHECK (gender IN ('Male', 'Female', 'Other')),
    CONSTRAINT chk_donor_weight CHECK (weight >= 50),
    CONSTRAINT chk_donor_dob CHECK (date_of_birth <= CAST(GETDATE() AS DATE))
);
GO

-- ----------------------------------------------------------------------------
-- 2.5 BLOOD_UNIT Table
-- Depends on: Donor, BloodGroup, Staff
-- ----------------------------------------------------------------------------
CREATE TABLE BloodUnit (
    unit_id INT IDENTITY(1,1),
    unit_number VARCHAR(20) NOT NULL,
    donor_id INT NOT NULL,
    blood_group_id INT NOT NULL,
    collection_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    volume_ml INT NOT NULL DEFAULT 450,
    status VARCHAR(15) NOT NULL DEFAULT 'Collected',
    collected_by INT NOT NULL,
    storage_location VARCHAR(50) NULL,
    
    -- Primary Key
    CONSTRAINT pk_blood_unit PRIMARY KEY (unit_id),
    
    -- Unique Constraint
    CONSTRAINT uk_unit_number UNIQUE (unit_number),
    
    -- Foreign Keys
    CONSTRAINT fk_blood_unit_donor 
        FOREIGN KEY (donor_id) 
        REFERENCES Donor(donor_id)
        ON DELETE NO ACTION
        ON UPDATE CASCADE,
    
    CONSTRAINT fk_blood_unit_blood_group 
        FOREIGN KEY (blood_group_id) 
        REFERENCES BloodGroup(blood_group_id)
        ON DELETE NO ACTION
        ON UPDATE NO ACTION,
    
    CONSTRAINT fk_blood_unit_staff 
        FOREIGN KEY (collected_by) 
        REFERENCES Staff(staff_id)
        ON DELETE NO ACTION
        ON UPDATE NO ACTION,
    
    -- Check Constraints
    CONSTRAINT chk_unit_status CHECK (status IN ('Collected', 'Testing', 'Available', 'Reserved', 'Issued', 'Expired', 'Rejected')),
    CONSTRAINT chk_volume CHECK (volume_ml > 0),
    CONSTRAINT chk_expiry_after_collection CHECK (expiry_date > collection_date)
);
GO

-- ----------------------------------------------------------------------------
-- 2.6 TEST_REPORT Table
-- Depends on: BloodUnit, Staff
-- ----------------------------------------------------------------------------
CREATE TABLE TestReport (
    test_id INT IDENTITY(1,1),
    unit_id INT NOT NULL,
    tested_by INT NOT NULL,
    test_date DATE NOT NULL,
    hiv_test VARCHAR(10) NOT NULL DEFAULT 'Pending',
    hepatitis_b_test VARCHAR(10) NOT NULL DEFAULT 'Pending',
    hepatitis_c_test VARCHAR(10) NOT NULL DEFAULT 'Pending',
    syphilis_test VARCHAR(10) NOT NULL DEFAULT 'Pending',
    malaria_test VARCHAR(10) NOT NULL DEFAULT 'Pending',
    blood_pressure VARCHAR(10) NULL,
    hemoglobin_level DECIMAL(4,1) NULL,
    overall_result VARCHAR(10) NOT NULL DEFAULT 'Pending',
    remarks VARCHAR(255) NULL,
    
    -- Primary Key
    CONSTRAINT pk_test_report PRIMARY KEY (test_id),
    
    -- Unique Constraint (One test per blood unit)
    CONSTRAINT uk_unit_test UNIQUE (unit_id),
    
    -- Foreign Keys
    CONSTRAINT fk_test_blood_unit 
        FOREIGN KEY (unit_id) 
        REFERENCES BloodUnit(unit_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    
    CONSTRAINT fk_test_staff 
        FOREIGN KEY (tested_by) 
        REFERENCES Staff(staff_id)
        ON DELETE NO ACTION
        ON UPDATE NO ACTION,
    
    -- Check Constraints
    CONSTRAINT chk_hiv CHECK (hiv_test IN ('Positive', 'Negative', 'Pending')),
    CONSTRAINT chk_hepb CHECK (hepatitis_b_test IN ('Positive', 'Negative', 'Pending')),
    CONSTRAINT chk_hepc CHECK (hepatitis_c_test IN ('Positive', 'Negative', 'Pending')),
    CONSTRAINT chk_syphilis CHECK (syphilis_test IN ('Positive', 'Negative', 'Pending')),
    CONSTRAINT chk_malaria CHECK (malaria_test IN ('Positive', 'Negative', 'Pending')),
    CONSTRAINT chk_overall CHECK (overall_result IN ('Passed', 'Failed', 'Pending')),
    CONSTRAINT chk_hemoglobin CHECK (hemoglobin_level IS NULL OR hemoglobin_level > 0)
);
GO

-- ----------------------------------------------------------------------------
-- 2.7 DONATION_RECORD Table
-- Depends on: Donor, BloodUnit, Staff
-- ----------------------------------------------------------------------------
CREATE TABLE DonationRecord (
    donation_id INT IDENTITY(1,1),
    donor_id INT NOT NULL,
    unit_id INT NOT NULL,
    donation_date DATE NOT NULL,
    donation_time TIME NOT NULL,
    collected_by INT NOT NULL,
    donation_type VARCHAR(15) NOT NULL DEFAULT 'Voluntary',
    donor_weight DECIMAL(5,2) NOT NULL,
    blood_pressure VARCHAR(10) NOT NULL,
    pulse_rate INT NOT NULL,
    remarks VARCHAR(255) NULL,
    
    -- Primary Key
    CONSTRAINT pk_donation_record PRIMARY KEY (donation_id),
    
    -- Unique Constraints
    CONSTRAINT uk_donation_unit UNIQUE (unit_id),
    CONSTRAINT uk_donor_date UNIQUE (donor_id, donation_date),
    
    -- Foreign Keys
    CONSTRAINT fk_donation_donor 
        FOREIGN KEY (donor_id) 
        REFERENCES Donor(donor_id)
        ON DELETE NO ACTION
        ON UPDATE CASCADE,
    
    CONSTRAINT fk_donation_unit 
        FOREIGN KEY (unit_id) 
        REFERENCES BloodUnit(unit_id)
        ON DELETE CASCADE
        ON UPDATE NO ACTION,
    
    CONSTRAINT fk_donation_staff 
        FOREIGN KEY (collected_by) 
        REFERENCES Staff(staff_id)
        ON DELETE NO ACTION
        ON UPDATE NO ACTION,
    
    -- Check Constraints
    CONSTRAINT chk_donation_type CHECK (donation_type IN ('Voluntary', 'Replacement')),
    CONSTRAINT chk_donation_weight CHECK (donor_weight >= 50),
    CONSTRAINT chk_pulse_rate CHECK (pulse_rate > 0 AND pulse_rate < 200)
);
GO

-- ----------------------------------------------------------------------------
-- 2.8 BLOOD_REQUEST Table
-- Depends on: Hospital, BloodGroup, Staff
-- ----------------------------------------------------------------------------
CREATE TABLE BloodRequest (
    request_id INT IDENTITY(1,1),
    hospital_id INT NOT NULL,
    blood_group_id INT NOT NULL,
    units_requested INT NOT NULL,
    units_fulfilled INT DEFAULT 0,
    priority VARCHAR(15) NOT NULL DEFAULT 'Normal',
    patient_name VARCHAR(100) NOT NULL,
    patient_condition VARCHAR(255) NULL,
    request_date DATETIME NOT NULL DEFAULT GETDATE(),
    required_by_date DATE NOT NULL,
    status VARCHAR(15) NOT NULL DEFAULT 'Pending',
    processed_by INT NULL,
    processed_date DATETIME NULL,
    remarks VARCHAR(255) NULL,
    
    -- Primary Key
    CONSTRAINT pk_blood_request PRIMARY KEY (request_id),
    
    -- Foreign Keys
    CONSTRAINT fk_request_hospital 
        FOREIGN KEY (hospital_id) 
        REFERENCES Hospital(hospital_id)
        ON DELETE NO ACTION
        ON UPDATE CASCADE,
    
    CONSTRAINT fk_request_blood_group 
        FOREIGN KEY (blood_group_id) 
        REFERENCES BloodGroup(blood_group_id)
        ON DELETE NO ACTION
        ON UPDATE NO ACTION,
    
    CONSTRAINT fk_request_staff 
        FOREIGN KEY (processed_by) 
        REFERENCES Staff(staff_id)
        ON DELETE SET NULL
        ON UPDATE NO ACTION,
    
    -- Check Constraints
    CONSTRAINT chk_priority CHECK (priority IN ('Normal', 'Urgent', 'Emergency')),
    CONSTRAINT chk_request_status CHECK (status IN ('Pending', 'Approved', 'Partial', 'Fulfilled', 'Rejected', 'Cancelled')),
    CONSTRAINT chk_units_requested CHECK (units_requested > 0),
    CONSTRAINT chk_units_fulfilled CHECK (units_fulfilled >= 0)
);
GO

-- ----------------------------------------------------------------------------
-- 2.9 INVENTORY Table
-- Depends on: BloodGroup
-- ----------------------------------------------------------------------------
CREATE TABLE Inventory (
    inventory_id INT IDENTITY(1,1),
    blood_group_id INT NOT NULL,
    total_units INT NOT NULL DEFAULT 0,
    units_reserved INT NOT NULL DEFAULT 0,
    last_updated DATETIME NOT NULL DEFAULT GETDATE(),
    minimum_threshold INT DEFAULT 10,
    
    -- Primary Key
    CONSTRAINT pk_inventory PRIMARY KEY (inventory_id),
    
    -- Unique Constraint (One inventory record per blood group)
    CONSTRAINT uk_inventory_blood_group UNIQUE (blood_group_id),
    
    -- Foreign Key
    CONSTRAINT fk_inventory_blood_group 
        FOREIGN KEY (blood_group_id) 
        REFERENCES BloodGroup(blood_group_id)
        ON DELETE NO ACTION
        ON UPDATE CASCADE,
    
    -- Check Constraints
    CONSTRAINT chk_total_units CHECK (total_units >= 0),
    CONSTRAINT chk_reserved_units CHECK (units_reserved >= 0),
    CONSTRAINT chk_reserved_not_exceed CHECK (units_reserved <= total_units)
);
GO

-- ============================================================================
-- SECTION 3: INDEXES FOR PERFORMANCE
-- ============================================================================

CREATE INDEX idx_donor_blood_group ON Donor(blood_group_id);
CREATE INDEX idx_donor_city ON Donor(city);
CREATE INDEX idx_donor_eligible ON Donor(is_eligible);

CREATE INDEX idx_blood_unit_status ON BloodUnit(status);
CREATE INDEX idx_blood_unit_expiry ON BloodUnit(expiry_date);
CREATE INDEX idx_blood_unit_blood_group ON BloodUnit(blood_group_id);

CREATE INDEX idx_request_status ON BloodRequest(status);
CREATE INDEX idx_request_hospital ON BloodRequest(hospital_id);
CREATE INDEX idx_request_priority ON BloodRequest(priority);

CREATE INDEX idx_test_result ON TestReport(overall_result);
GO

-- ============================================================================
-- SECTION 4: VIEWS
-- ============================================================================

-- VIEW 1: Available Blood Summary
CREATE VIEW vw_blood_availability AS
SELECT 
    bg.blood_group_id,
    bg.group_name AS blood_group,
    COUNT(bu.unit_id) AS available_units,
    i.minimum_threshold,
    CASE 
        WHEN COUNT(bu.unit_id) < i.minimum_threshold THEN 'LOW STOCK'
        WHEN COUNT(bu.unit_id) < i.minimum_threshold * 2 THEN 'MODERATE'
        ELSE 'SUFFICIENT'
    END AS stock_status
FROM BloodGroup bg
LEFT JOIN BloodUnit bu ON bg.blood_group_id = bu.blood_group_id 
    AND bu.status = 'Available'
LEFT JOIN Inventory i ON bg.blood_group_id = i.blood_group_id
GROUP BY bg.blood_group_id, bg.group_name, i.minimum_threshold;
GO

-- VIEW 2: Pending Hospital Requests
CREATE VIEW vw_pending_requests AS
SELECT 
    br.request_id,
    h.hospital_name,
    h.city AS hospital_city,
    bg.group_name AS blood_group,
    br.units_requested,
    br.priority,
    br.patient_name,
    br.request_date,
    br.required_by_date,
    DATEDIFF(DAY, CAST(GETDATE() AS DATE), br.required_by_date) AS days_remaining,
    br.status
FROM BloodRequest br
JOIN Hospital h ON br.hospital_id = h.hospital_id
JOIN BloodGroup bg ON br.blood_group_id = bg.blood_group_id
WHERE br.status IN ('Pending', 'Approved', 'Partial');
GO

-- VIEW 3: Donor Complete Profile
CREATE VIEW vw_donor_profile AS
SELECT 
    d.donor_id,
    CONCAT(d.first_name, ' ', d.last_name) AS full_name,
    d.national_id,
    bg.group_name AS blood_group,
    d.gender,
    DATEDIFF(YEAR, d.date_of_birth, GETDATE()) AS age,
    d.phone,
    d.email,
    d.city,
    d.is_eligible,
    d.last_donation_date,
    COUNT(dr.donation_id) AS total_donations,
    CASE 
        WHEN d.last_donation_date IS NULL THEN 'Never Donated'
        WHEN DATEDIFF(DAY, d.last_donation_date, CAST(GETDATE() AS DATE)) >= 90 THEN 'Eligible'
        ELSE CONCAT('Wait ', 90 - DATEDIFF(DAY, d.last_donation_date, CAST(GETDATE() AS DATE)), ' days')
    END AS donation_eligibility
FROM Donor d
JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
LEFT JOIN DonationRecord dr ON d.donor_id = dr.donor_id
GROUP BY d.donor_id, d.first_name, d.last_name, d.national_id, 
         bg.group_name, d.gender, d.date_of_birth, d.phone, 
         d.email, d.city, d.is_eligible, d.last_donation_date;
GO

-- VIEW 4: Expiring Blood Units (Next 7 Days)
CREATE VIEW vw_expiring_units AS
SELECT 
    bu.unit_id,
    bu.unit_number,
    bg.group_name AS blood_group,
    bu.collection_date,
    bu.expiry_date,
    DATEDIFF(DAY, CAST(GETDATE() AS DATE), bu.expiry_date) AS days_to_expiry,
    bu.status,
    bu.storage_location
FROM BloodUnit bu
JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
WHERE bu.status = 'Available'
    AND bu.expiry_date BETWEEN CAST(GETDATE() AS DATE) AND DATEADD(DAY, 7, CAST(GETDATE() AS DATE));
GO

-- VIEW 5: Daily Dashboard Statistics
CREATE VIEW vw_dashboard_stats AS
SELECT 
    (SELECT COUNT(*) FROM Donor WHERE is_eligible = 1) AS total_eligible_donors,
    (SELECT COUNT(*) FROM BloodUnit WHERE status = 'Available') AS available_units,
    (SELECT COUNT(*) FROM BloodUnit WHERE status = 'Available' 
        AND expiry_date <= DATEADD(DAY, 7, CAST(GETDATE() AS DATE))) AS expiring_soon,
    (SELECT COUNT(*) FROM BloodRequest WHERE status = 'Pending') AS pending_requests,
    (SELECT COUNT(*) FROM BloodRequest WHERE status = 'Pending' 
        AND priority = 'Emergency') AS emergency_requests,
    (SELECT COUNT(*) FROM DonationRecord 
        WHERE donation_date = CAST(GETDATE() AS DATE)) AS donations_today,
    (SELECT COUNT(*) FROM BloodUnit 
        WHERE status = 'Issued' AND CAST(collection_date AS DATE) = CAST(GETDATE() AS DATE)) AS issued_today;
GO

-- ============================================================================
-- SECTION 5: TRIGGERS
-- ============================================================================

-- TRIGGER 1: Update Inventory on Blood Unit Status Change
CREATE TRIGGER trg_update_inventory_after_unit_update
ON BloodUnit
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Unit became Available (increment)
    IF EXISTS (SELECT 1 FROM inserted i JOIN deleted d ON i.unit_id = d.unit_id 
               WHERE i.status = 'Available' AND d.status != 'Available')
    BEGIN
        UPDATE inv
        SET inv.total_units = inv.total_units + 1,
            inv.last_updated = GETDATE()
        FROM Inventory inv
        JOIN inserted i ON inv.blood_group_id = i.blood_group_id
        JOIN deleted d ON i.unit_id = d.unit_id
        WHERE i.status = 'Available' AND d.status != 'Available';
    END
    
    -- Unit was Available and now is not (decrement)
    IF EXISTS (SELECT 1 FROM inserted i JOIN deleted d ON i.unit_id = d.unit_id 
               WHERE d.status = 'Available' AND i.status IN ('Issued', 'Expired', 'Rejected', 'Reserved'))
    BEGIN
        UPDATE inv
        SET inv.total_units = inv.total_units - 1,
            inv.last_updated = GETDATE()
        FROM Inventory inv
        JOIN inserted i ON inv.blood_group_id = i.blood_group_id
        JOIN deleted d ON i.unit_id = d.unit_id
        WHERE d.status = 'Available' AND i.status IN ('Issued', 'Expired', 'Rejected', 'Reserved');
    END
    
    -- If reserved, also update reserved count
    IF EXISTS (SELECT 1 FROM inserted i JOIN deleted d ON i.unit_id = d.unit_id 
               WHERE d.status = 'Available' AND i.status = 'Reserved')
    BEGIN
        UPDATE inv
        SET inv.units_reserved = inv.units_reserved + 1
        FROM Inventory inv
        JOIN inserted i ON inv.blood_group_id = i.blood_group_id
        JOIN deleted d ON i.unit_id = d.unit_id
        WHERE d.status = 'Available' AND i.status = 'Reserved';
    END
    
    -- Unit was Reserved and now Issued (decrement reserved)
    IF EXISTS (SELECT 1 FROM inserted i JOIN deleted d ON i.unit_id = d.unit_id 
               WHERE d.status = 'Reserved' AND i.status = 'Issued')
    BEGIN
        UPDATE inv
        SET inv.units_reserved = inv.units_reserved - 1
        FROM Inventory inv
        JOIN inserted i ON inv.blood_group_id = i.blood_group_id
        JOIN deleted d ON i.unit_id = d.unit_id
        WHERE d.status = 'Reserved' AND i.status = 'Issued';
    END
END;
GO

-- TRIGGER 2: Update Donor's Last Donation Date
CREATE TRIGGER trg_update_donor_last_donation
ON DonationRecord
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE d
    SET d.last_donation_date = i.donation_date,
        d.is_eligible = 0  -- Set to ineligible (needs 3 months wait)
    FROM Donor d
    JOIN inserted i ON d.donor_id = i.donor_id;
END;
GO

-- TRIGGER 3: Calculate Expiry Date on Blood Unit Insert
CREATE TRIGGER trg_set_expiry_date
ON BloodUnit
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO BloodUnit (unit_number, donor_id, blood_group_id, collection_date, expiry_date, volume_ml, status, collected_by, storage_location)
    SELECT 
        unit_number, donor_id, blood_group_id, collection_date,
        CASE 
            WHEN expiry_date IS NULL OR expiry_date = collection_date 
            THEN DATEADD(DAY, 42, collection_date)
            ELSE expiry_date
        END,
        volume_ml, status, collected_by, storage_location
    FROM inserted;
END;
GO

-- TRIGGER 4: Update Blood Unit Status Based on Test Result
CREATE TRIGGER trg_update_unit_status_after_test
ON TestReport
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Calculate overall_result first
    UPDATE tr
    SET tr.overall_result = 
        CASE 
            WHEN i.hiv_test = 'Positive' OR i.hepatitis_b_test = 'Positive' OR 
                 i.hepatitis_c_test = 'Positive' OR i.syphilis_test = 'Positive' OR 
                 i.malaria_test = 'Positive' THEN 'Failed'
            WHEN i.hiv_test = 'Negative' AND i.hepatitis_b_test = 'Negative' AND 
                 i.hepatitis_c_test = 'Negative' AND i.syphilis_test = 'Negative' AND 
                 i.malaria_test = 'Negative' THEN 'Passed'
            ELSE 'Pending'
        END
    FROM TestReport tr
    JOIN inserted i ON tr.test_id = i.test_id;
    
    -- Update BloodUnit status based on result
    UPDATE bu
    SET bu.status = 'Available'
    FROM BloodUnit bu
    JOIN inserted i ON bu.unit_id = i.unit_id
    JOIN deleted d ON i.test_id = d.test_id
    WHERE i.overall_result = 'Passed' AND d.overall_result != 'Passed';
    
    UPDATE bu
    SET bu.status = 'Rejected'
    FROM BloodUnit bu
    JOIN inserted i ON bu.unit_id = i.unit_id
    JOIN deleted d ON i.test_id = d.test_id
    WHERE i.overall_result = 'Failed' AND d.overall_result != 'Failed';
END;
GO

-- TRIGGER 5: Update Request Status When Units Fulfilled
CREATE TRIGGER trg_update_request_status
ON BloodRequest
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    
    UPDATE br
    SET br.status = 
        CASE 
            WHEN i.units_fulfilled >= i.units_requested THEN 'Fulfilled'
            WHEN i.units_fulfilled > 0 AND i.units_fulfilled < i.units_requested THEN 'Partial'
            ELSE br.status
        END
    FROM BloodRequest br
    JOIN inserted i ON br.request_id = i.request_id
    JOIN deleted d ON i.request_id = d.request_id
    WHERE i.units_fulfilled != d.units_fulfilled;
END;
GO

-- ============================================================================
-- SECTION 6: STORED PROCEDURES
-- ============================================================================

-- PROCEDURE 1: Check Donor Eligibility
CREATE PROCEDURE sp_check_donor_eligibility
    @p_donor_id INT,
    @p_is_eligible BIT OUTPUT,
    @p_message VARCHAR(255) OUTPUT
AS
BEGIN
    DECLARE @v_age INT;
    DECLARE @v_weight DECIMAL(5,2);
    DECLARE @v_last_donation DATE;
    DECLARE @v_days_since INT;
    
    SELECT 
        @v_age = DATEDIFF(YEAR, date_of_birth, GETDATE()),
        @v_weight = weight,
        @v_last_donation = last_donation_date
    FROM Donor
    WHERE donor_id = @p_donor_id;
    
    IF @v_age < 18
    BEGIN
        SET @p_is_eligible = 0;
        SET @p_message = 'Donor must be at least 18 years old';
    END
    ELSE IF @v_age > 65
    BEGIN
        SET @p_is_eligible = 0;
        SET @p_message = 'Donor must be 65 years or younger';
    END
    ELSE IF @v_weight < 50
    BEGIN
        SET @p_is_eligible = 0;
        SET @p_message = 'Donor must weigh at least 50 kg';
    END
    ELSE IF @v_last_donation IS NOT NULL
    BEGIN
        SET @v_days_since = DATEDIFF(DAY, @v_last_donation, CAST(GETDATE() AS DATE));
        IF @v_days_since < 90
        BEGIN
            SET @p_is_eligible = 0;
            SET @p_message = CONCAT('Must wait ', 90 - @v_days_since, ' more days since last donation');
        END
        ELSE
        BEGIN
            SET @p_is_eligible = 1;
            SET @p_message = 'Donor is eligible to donate';
        END
    END
    ELSE
    BEGIN
        SET @p_is_eligible = 1;
        SET @p_message = 'Donor is eligible to donate';
    END
END;
GO

-- PROCEDURE 2: Process Blood Request
CREATE PROCEDURE sp_process_blood_request
    @p_request_id INT,
    @p_staff_id INT,
    @p_action VARCHAR(10),
    @p_result VARCHAR(255) OUTPUT
AS
BEGIN
    DECLARE @v_blood_group_id INT;
    DECLARE @v_units_requested INT;
    DECLARE @v_available_units INT;
    
    SELECT @v_blood_group_id = blood_group_id, @v_units_requested = units_requested
    FROM BloodRequest
    WHERE request_id = @p_request_id AND status = 'Pending';
    
    IF @v_blood_group_id IS NULL
    BEGIN
        SET @p_result = 'Request not found or not pending';
    END
    ELSE IF @p_action = 'Reject'
    BEGIN
        UPDATE BloodRequest 
        SET status = 'Rejected',
            processed_by = @p_staff_id,
            processed_date = GETDATE()
        WHERE request_id = @p_request_id;
        SET @p_result = 'Request rejected successfully';
    END
    ELSE
    BEGIN
        SELECT @v_available_units = COUNT(*)
        FROM BloodUnit
        WHERE blood_group_id = @v_blood_group_id 
            AND status = 'Available';
        
        IF @v_available_units = 0
        BEGIN
            SET @p_result = 'No blood units available for this blood group';
        END
        ELSE
        BEGIN
            UPDATE BloodRequest 
            SET status = 'Approved',
                processed_by = @p_staff_id,
                processed_date = GETDATE()
            WHERE request_id = @p_request_id;
            SET @p_result = CONCAT('Request approved. ', @v_available_units, ' units available');
        END
    END
END;
GO

-- PROCEDURE 3: Mark Expired Blood Units
CREATE PROCEDURE sp_mark_expired_units
AS
BEGIN
    DECLARE @v_expired_count INT;
    
    UPDATE BloodUnit 
    SET status = 'Expired'
    WHERE expiry_date < CAST(GETDATE() AS DATE) 
        AND status IN ('Available', 'Testing', 'Collected');
    
    SET @v_expired_count = @@ROWCOUNT;
    
    SELECT CONCAT(@v_expired_count, ' blood units marked as expired') AS result;
END;
GO

-- ============================================================================
-- SECTION 7: SAMPLE DATA INSERTION
-- ============================================================================

-- 7.1 Insert Blood Groups (Master Data)
INSERT INTO BloodGroup (group_name, can_donate_to, can_receive_from) VALUES
('A+', 'A+, AB+', 'A+, A-, O+, O-'),
('A-', 'A+, A-, AB+, AB-', 'A-, O-'),
('B+', 'B+, AB+', 'B+, B-, O+, O-'),
('B-', 'B+, B-, AB+, AB-', 'B-, O-'),
('AB+', 'AB+', 'All (Universal Recipient)'),
('AB-', 'AB+, AB-', 'AB-, A-, B-, O-'),
('O+', 'O+, A+, B+, AB+', 'O+, O-'),
('O-', 'All (Universal Donor)', 'O-');

-- 7.2 Insert Staff Members
-- Password: 'password123' hashed with bcrypt
INSERT INTO Staff (employee_code, first_name, last_name, email, phone, role, password_hash, hire_date) VALUES
('EMP001', 'Ahmed', 'Khan', 'ahmed.khan@bloodbank.com', '0300-1234567', 'Admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi', '2020-01-15'),
('EMP002', 'Sara', 'Ali', 'sara.ali@bloodbank.com', '0300-2345678', 'Staff', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi', '2021-03-20'),
('EMP003', 'Usman', 'Malik', 'usman.malik@bloodbank.com', '0300-3456789', 'Staff', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi', '2022-06-10'),
('EMP004', 'Fatima', 'Hassan', 'fatima.hassan@bloodbank.com', '0300-4567890', 'Staff', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi', '2023-01-05');

-- 7.3 Insert Hospitals
INSERT INTO Hospital (hospital_name, license_number, address, city, phone, email, contact_person, password_hash) VALUES
('City General Hospital', 'HOS-2024-001', '123 Main Street, Sector F-7', 'Islamabad', '051-1234567', 'info@citygeneral.com', 'Dr. Asif Raza', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi'),
('National Medical Center', 'HOS-2024-002', '456 Hospital Road, Gulberg', 'Lahore', '042-2345678', 'contact@nmc.pk', 'Dr. Ayesha Siddiqui', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi'),
('Jinnah Hospital', 'HOS-2024-003', '789 Jinnah Avenue, Saddar', 'Karachi', '021-3456789', 'admin@jinnah.org.pk', 'Dr. Imran Qureshi', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi'),
('Children Hospital', 'HOS-2024-004', '321 Kids Lane, Blue Area', 'Islamabad', '051-4567890', 'info@childrenhospital.pk', 'Dr. Nadia Kamran', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X.VQ5x9kmFqH2qIHi');

-- 7.4 Insert Donors
INSERT INTO Donor (national_id, first_name, last_name, date_of_birth, gender, blood_group_id, phone, email, address, city, weight, last_donation_date) VALUES
('35201-1234567-1', 'Muhammad', 'Ali', '1990-05-15', 'Male', 1, '0301-1111111', 'mali@email.com', '123 Street 1, G-9', 'Islamabad', 75.5, '2024-10-01'),
('35201-2345678-2', 'Ayesha', 'Tariq', '1995-08-22', 'Female', 7, '0302-2222222', 'ayesha.t@email.com', '456 Street 2, F-10', 'Islamabad', 55.0, NULL),
('35201-3456789-3', 'Hassan', 'Raza', '1988-12-10', 'Male', 3, '0303-3333333', 'hassan.r@email.com', '789 Street 3, Gulberg', 'Lahore', 82.0, '2024-08-15'),
('35201-4567890-4', 'Zainab', 'Ahmed', '1992-03-28', 'Female', 5, '0304-4444444', 'zainab.a@email.com', '101 Street 4, DHA', 'Karachi', 58.5, '2024-11-20'),
('35201-5678901-5', 'Omar', 'Farooq', '1985-07-03', 'Male', 8, '0305-5555555', 'omar.f@email.com', '202 Street 5, Saddar', 'Rawalpindi', 90.0, '2024-09-10'),
('35201-6789012-6', 'Maryam', 'Iqbal', '1998-11-17', 'Female', 2, '0306-6666666', 'maryam.i@email.com', '303 Street 6, F-6', 'Islamabad', 52.0, NULL),
('35201-7890123-7', 'Bilal', 'Hussain', '1991-04-25', 'Male', 4, '0307-7777777', 'bilal.h@email.com', '404 Street 7, Model Town', 'Lahore', 78.0, '2024-07-05'),
('35201-8901234-8', 'Sana', 'Khan', '1996-09-08', 'Female', 6, '0308-8888888', 'sana.k@email.com', '505 Street 8, Clifton', 'Karachi', 60.0, '2024-12-01');

-- 7.5 Insert Inventory Records
INSERT INTO Inventory (blood_group_id, total_units, units_reserved, minimum_threshold) VALUES
(1, 5, 0, 10),
(2, 3, 0, 8),
(3, 4, 0, 10),
(4, 2, 0, 8),
(5, 2, 0, 5),
(6, 1, 0, 5),
(7, 8, 1, 15),
(8, 4, 0, 12);

-- 7.6 Insert Blood Units
-- NOTE: The INSTEAD OF INSERT trigger will handle expiry_date calculation
INSERT INTO BloodUnit (unit_number, donor_id, blood_group_id, collection_date, expiry_date, status, collected_by, storage_location) VALUES
('BU-2024-001', 1, 1, '2024-12-01', '2025-01-12', 'Available', 2, 'REF-A-01'),
('BU-2024-002', 1, 1, '2024-11-15', '2024-12-27', 'Available', 2, 'REF-A-01'),
('BU-2024-003', 1, 1, '2024-10-01', '2024-11-12', 'Expired', 3, 'REF-A-01'),
('BU-2024-004', 5, 8, '2024-12-10', '2025-01-21', 'Available', 2, 'REF-O-01'),
('BU-2024-005', 5, 8, '2024-11-20', '2025-01-01', 'Reserved', 3, 'REF-O-01'),
('BU-2024-006', 5, 8, '2024-12-15', '2025-01-26', 'Testing', 4, 'REF-O-01'),
('BU-2024-007', 3, 3, '2024-12-05', '2025-01-16', 'Available', 2, 'REF-B-01'),
('BU-2024-008', 3, 3, '2024-08-15', '2024-09-26', 'Issued', 3, 'REF-B-01'),
('BU-2024-009', 4, 5, '2024-12-08', '2025-01-19', 'Available', 4, 'REF-AB-01'),
('BU-2024-010', 5, 8, '2024-12-12', '2025-01-23', 'Available', 2, 'REF-O-02');

-- 7.7 Insert Test Reports
INSERT INTO TestReport (unit_id, tested_by, test_date, hiv_test, hepatitis_b_test, hepatitis_c_test, syphilis_test, malaria_test, blood_pressure, hemoglobin_level, overall_result) VALUES
(1, 3, '2024-12-02', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '120/80', 14.5, 'Passed'),
(2, 3, '2024-11-16', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '118/78', 13.8, 'Passed'),
(3, 3, '2024-10-02', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '122/82', 15.0, 'Passed'),
(4, 4, '2024-12-11', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '115/75', 14.2, 'Passed'),
(5, 4, '2024-11-21', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '120/80', 13.5, 'Passed'),
(6, 4, '2024-12-16', 'Pending', 'Pending', 'Pending', 'Pending', 'Pending', '118/76', 14.0, 'Pending'),
(7, 3, '2024-12-06', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '125/85', 15.2, 'Passed'),
(8, 3, '2024-08-16', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '120/80', 14.8, 'Passed'),
(9, 4, '2024-12-09', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '116/74', 13.2, 'Passed'),
(10, 3, '2024-12-13', 'Negative', 'Negative', 'Negative', 'Negative', 'Negative', '122/78', 14.6, 'Passed');

-- 7.8 Insert Donation Records
INSERT INTO DonationRecord (donor_id, unit_id, donation_date, donation_time, collected_by, donation_type, donor_weight, blood_pressure, pulse_rate) VALUES
(1, 1, '2024-12-01', '09:30:00', 2, 'Voluntary', 75.5, '120/80', 72),
(1, 2, '2024-11-15', '10:15:00', 2, 'Voluntary', 75.0, '118/78', 70),
(1, 3, '2024-10-01', '11:00:00', 3, 'Voluntary', 74.5, '122/82', 74),
(5, 4, '2024-12-10', '09:00:00', 2, 'Voluntary', 90.0, '115/75', 68),
(5, 5, '2024-11-20', '14:30:00', 3, 'Voluntary', 89.5, '120/80', 70),
(5, 6, '2024-12-15', '10:45:00', 4, 'Voluntary', 90.0, '118/76', 72),
(3, 7, '2024-12-05', '11:30:00', 2, 'Voluntary', 82.0, '125/85', 76),
(3, 8, '2024-08-15', '15:00:00', 3, 'Replacement', 81.5, '120/80', 74),
(4, 9, '2024-12-08', '13:00:00', 4, 'Voluntary', 58.5, '116/74', 66),
(5, 10, '2024-12-12', '16:00:00', 2, 'Voluntary', 90.0, '122/78', 71);

-- 7.9 Insert Blood Requests
INSERT INTO BloodRequest (hospital_id, blood_group_id, units_requested, units_fulfilled, priority, patient_name, patient_condition, required_by_date, status, processed_by, processed_date) VALUES
(1, 7, 2, 0, 'Emergency', 'Abdul Rehman', 'Accident victim, severe blood loss', '2025-01-10', 'Pending', NULL, NULL),
(2, 1, 3, 1, 'Urgent', 'Fatima Bibi', 'Scheduled surgery', '2025-01-15', 'Partial', 2, '2024-12-20 10:30:00'),
(3, 8, 1, 1, 'Normal', 'Kamran Sheikh', 'Anemia treatment', '2025-01-20', 'Fulfilled', 3, '2024-12-18 14:00:00'),
(4, 5, 2, 0, 'Urgent', 'Baby Hamza', 'Emergency transfusion', '2025-01-08', 'Approved', 2, '2024-12-22 09:15:00'),
(1, 3, 1, 0, 'Normal', 'Saima Naz', 'Regular transfusion', '2025-01-25', 'Pending', NULL, NULL);
GO

-- ============================================================================
-- SECTION 8: SAMPLE QUERIES
-- ============================================================================

-- 8.1 Available Blood by Group (JOIN, GROUP BY, AGGREGATE)
SELECT 
    bg.group_name AS blood_group,
    COUNT(bu.unit_id) AS available_units,
    bg.can_donate_to AS compatible_recipients
FROM BloodGroup bg
LEFT JOIN BloodUnit bu ON bg.blood_group_id = bu.blood_group_id 
    AND bu.status = 'Available'
GROUP BY bg.blood_group_id, bg.group_name, bg.can_donate_to
ORDER BY available_units DESC;

-- 8.2 Donor Donation History (Multiple JOINs)
SELECT 
    CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
    d.national_id,
    bg.group_name AS blood_group,
    dr.donation_date,
    dr.donation_time,
    bu.unit_number,
    bu.status AS unit_status,
    CONCAT(s.first_name, ' ', s.last_name) AS collected_by_staff
FROM Donor d
JOIN DonationRecord dr ON d.donor_id = dr.donor_id
JOIN BloodUnit bu ON dr.unit_id = bu.unit_id
JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
JOIN Staff s ON dr.collected_by = s.staff_id
WHERE d.donor_id = 1
ORDER BY dr.donation_date DESC;

-- 8.3 Expired Blood Units (JOIN, WHERE with date comparison)
SELECT 
    bu.unit_number,
    bg.group_name AS blood_group,
    CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
    bu.collection_date,
    bu.expiry_date,
    DATEDIFF(DAY, bu.expiry_date, CAST(GETDATE() AS DATE)) AS days_since_expiry
FROM BloodUnit bu
JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
JOIN Donor d ON bu.donor_id = d.donor_id
WHERE bu.status = 'Expired' 
   OR (bu.expiry_date < CAST(GETDATE() AS DATE) AND bu.status NOT IN ('Issued', 'Rejected'))
ORDER BY bu.expiry_date DESC;

-- 8.4 Pending Hospital Requests (Multiple JOINs, CASE)
SELECT 
    br.request_id,
    h.hospital_name,
    bg.group_name AS blood_group,
    br.units_requested,
    br.priority,
    br.patient_name,
    br.request_date,
    br.required_by_date,
    CASE 
        WHEN br.required_by_date < CAST(GETDATE() AS DATE) THEN 'OVERDUE'
        WHEN DATEDIFF(DAY, CAST(GETDATE() AS DATE), br.required_by_date) <= 2 THEN 'URGENT'
        ELSE 'ON TRACK'
    END AS urgency_status
FROM BloodRequest br
JOIN Hospital h ON br.hospital_id = h.hospital_id
JOIN BloodGroup bg ON br.blood_group_id = bg.blood_group_id
WHERE br.status = 'Pending'
ORDER BY 
    CASE br.priority 
        WHEN 'Emergency' THEN 1 
        WHEN 'Urgent' THEN 2 
        ELSE 3 
    END,
    br.required_by_date;

-- 8.5 Donors with more than average donations (SUBQUERY)
SELECT 
    d.donor_id,
    CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
    bg.group_name AS blood_group,
    COUNT(dr.donation_id) AS total_donations
FROM Donor d
JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
LEFT JOIN DonationRecord dr ON d.donor_id = dr.donor_id
GROUP BY d.donor_id, d.first_name, d.last_name, bg.group_name
HAVING COUNT(dr.donation_id) > (
    SELECT AVG(CAST(donation_count AS FLOAT)) 
    FROM (
        SELECT COUNT(*) AS donation_count 
        FROM DonationRecord 
        GROUP BY donor_id
    ) AS avg_donations
)
ORDER BY total_donations DESC;

-- 8.6 Blood groups with low inventory (SUBQUERY)
SELECT 
    bg.group_name AS blood_group,
    i.total_units,
    i.minimum_threshold,
    (SELECT COUNT(*) 
     FROM BloodRequest br 
     WHERE br.blood_group_id = bg.blood_group_id 
       AND br.status = 'Pending') AS pending_requests
FROM BloodGroup bg
JOIN Inventory i ON bg.blood_group_id = i.blood_group_id
WHERE i.total_units < i.minimum_threshold
ORDER BY (i.minimum_threshold - i.total_units) DESC;

-- 8.7 Monthly donation statistics (AGGREGATE)
SELECT 
    FORMAT(dr.donation_date, 'yyyy-MM') AS month,
    COUNT(dr.donation_id) AS total_donations,
    COUNT(DISTINCT dr.donor_id) AS unique_donors,
    SUM(CASE WHEN dr.donation_type = 'Voluntary' THEN 1 ELSE 0 END) AS voluntary_donations,
    SUM(CASE WHEN dr.donation_type = 'Replacement' THEN 1 ELSE 0 END) AS replacement_donations
FROM DonationRecord dr
GROUP BY FORMAT(dr.donation_date, 'yyyy-MM')
ORDER BY month DESC;

-- 8.8 Blood Group Distribution Among Donors (AGGREGATE with percentage)
SELECT 
    bg.group_name AS blood_group,
    COUNT(d.donor_id) AS donor_count,
    ROUND(COUNT(d.donor_id) * 100.0 / (SELECT COUNT(*) FROM Donor), 2) AS percentage
FROM BloodGroup bg
LEFT JOIN Donor d ON bg.blood_group_id = d.blood_group_id
GROUP BY bg.blood_group_id, bg.group_name
ORDER BY donor_count DESC;

-- 8.9 Hospital Request Fulfillment Rate (AGGREGATE, CASE)
SELECT 
    h.hospital_name,
    COUNT(br.request_id) AS total_requests,
    SUM(CASE WHEN br.status = 'Fulfilled' THEN 1 ELSE 0 END) AS fulfilled,
    SUM(CASE WHEN br.status = 'Rejected' THEN 1 ELSE 0 END) AS rejected,
    SUM(CASE WHEN br.status IN ('Pending', 'Approved', 'Partial') THEN 1 ELSE 0 END) AS in_progress,
    ROUND(SUM(CASE WHEN br.status = 'Fulfilled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS fulfillment_rate
FROM Hospital h
LEFT JOIN BloodRequest br ON h.hospital_id = br.hospital_id
GROUP BY h.hospital_id, h.hospital_name
ORDER BY total_requests DESC;

-- 8.10 Test Results Summary (JOIN, AGGREGATE, CASE)
SELECT 
    CONCAT(s.first_name, ' ', s.last_name) AS technician_name,
    COUNT(tr.test_id) AS total_tests,
    SUM(CASE WHEN tr.overall_result = 'Passed' THEN 1 ELSE 0 END) AS passed,
    SUM(CASE WHEN tr.overall_result = 'Failed' THEN 1 ELSE 0 END) AS failed,
    SUM(CASE WHEN tr.overall_result = 'Pending' THEN 1 ELSE 0 END) AS pending,
    ROUND(AVG(tr.hemoglobin_level), 2) AS avg_hemoglobin
FROM Staff s
LEFT JOIN TestReport tr ON s.staff_id = tr.tested_by
WHERE s.role = 'Staff'
GROUP BY s.staff_id, s.first_name, s.last_name
ORDER BY total_tests DESC;

-- ============================================================================
-- END OF SQL IMPLEMENTATION
-- ============================================================================

-- Summary of Implementation:
-- 9 Tables created with proper constraints
-- Primary Keys on all tables
-- 12+ Foreign Keys with ON DELETE/UPDATE rules
-- CHECK constraints for data validation
-- UNIQUE constraints for candidate keys
-- 5 Views for reporting
-- 5 Triggers for automation
-- 3 Stored Procedures
-- Comprehensive sample data
-- 10 Complex queries (JOINs, Subqueries, Aggregates)
