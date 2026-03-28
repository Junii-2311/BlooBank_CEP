# PHASE 4: SQL IMPLEMENTATION
## Blood Bank Management System

---

## 1. Overview

This phase implements the complete database schema in MySQL, including:
- Database creation
- All 9 tables with proper constraints
- Views for reporting
- Triggers for automation
- Stored procedures for business logic
- Sample data for testing
- Complex queries demonstrating SQL proficiency

**SQL File Location:** `database/blood_bank_schema.sql`

---

## 2. Database Creation

```sql
CREATE DATABASE blood_bank_management
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
```

**Why UTF8MB4?**
- Supports all Unicode characters including emojis
- Best practice for modern applications
- Handles names in various languages

---

## 3. Table Creation Summary

### 3.1 Creation Order (Dependency-Based)

Tables are created in order of dependencies:

```
1. BloodGroup    (Independent - no FKs)
2. Staff         (Independent - no FKs)
3. Hospital      (Independent - no FKs)
4. Donor         (Depends on: BloodGroup)
5. BloodUnit     (Depends on: Donor, BloodGroup, Staff)
6. TestReport    (Depends on: BloodUnit, Staff)
7. DonationRecord (Depends on: Donor, BloodUnit, Staff)
8. BloodRequest  (Depends on: Hospital, BloodGroup, Staff)
9. Inventory     (Depends on: BloodGroup)
```

### 3.2 Table Constraint Summary

| Table | PK | FK Count | UNIQUE | CHECK | DEFAULT |
|-------|-----|----------|--------|-------|---------|
| BloodGroup | blood_group_id | 0 | 1 | 0 | 0 |
| Staff | staff_id | 0 | 2 | 0 | 3 |
| Hospital | hospital_id | 0 | 2 | 0 | 2 |
| Donor | donor_id | 1 | 2 | 2 | 2 |
| BloodUnit | unit_id | 3 | 1 | 2 | 2 |
| TestReport | test_id | 2 | 1 | 1 | 6 |
| DonationRecord | donation_id | 3 | 2 | 2 | 1 |
| BloodRequest | request_id | 3 | 0 | 2 | 4 |
| Inventory | inventory_id | 1 | 1 | 3 | 3 |
| **TOTAL** | **9** | **13** | **12** | **12** | **23** |

---

## 4. Foreign Key Rules Explained

### 4.1 ON DELETE Rules Used

| FK Relationship | ON DELETE | Reason |
|-----------------|-----------|--------|
| Donor → BloodGroup | RESTRICT | Cannot delete blood group if donors exist |
| BloodUnit → Donor | RESTRICT | Cannot delete donor if blood units exist |
| BloodUnit → Staff | RESTRICT | Cannot delete staff if they collected units |
| TestReport → BloodUnit | CASCADE | If unit deleted, delete its test report |
| TestReport → Staff | RESTRICT | Cannot delete staff if they performed tests |
| DonationRecord → Donor | RESTRICT | Cannot delete donor with donation records |
| DonationRecord → BloodUnit | CASCADE | If unit deleted, delete donation record |
| BloodRequest → Hospital | RESTRICT | Cannot delete hospital with pending requests |
| BloodRequest → Staff | SET NULL | If staff deleted, set processed_by to NULL |
| Inventory → BloodGroup | RESTRICT | Cannot delete blood group with inventory |

### 4.2 ON UPDATE Rules

All foreign keys use `ON UPDATE CASCADE` to propagate primary key changes.

---

## 5. Views Created

### 5.1 vw_blood_availability
**Purpose:** Real-time blood stock by blood group with stock status

```sql
SELECT * FROM vw_blood_availability;
```

| blood_group | available_units | minimum_threshold | stock_status |
|-------------|-----------------|-------------------|--------------|
| O+ | 8 | 15 | LOW STOCK |
| A+ | 5 | 10 | MODERATE |

---

### 5.2 vw_pending_requests
**Purpose:** All pending hospital requests sorted by priority

```sql
SELECT * FROM vw_pending_requests;
```

---

### 5.3 vw_donor_profile
**Purpose:** Complete donor information with donation statistics

```sql
SELECT * FROM vw_donor_profile WHERE donor_id = 1;
```

---

### 5.4 vw_expiring_units
**Purpose:** Blood units expiring within 7 days

```sql
SELECT * FROM vw_expiring_units;
```

---

### 5.5 vw_dashboard_stats
**Purpose:** Summary statistics for admin dashboard

```sql
SELECT * FROM vw_dashboard_stats;
```

---

## 6. Triggers Implemented

### 6.1 Trigger Summary

| Trigger Name | Event | Purpose |
|--------------|-------|---------|
| trg_update_inventory_after_unit_update | AFTER UPDATE on BloodUnit | Maintain inventory counts |
| trg_update_donor_last_donation | AFTER INSERT on DonationRecord | Update donor's last donation date |
| trg_set_expiry_date | BEFORE INSERT on BloodUnit | Auto-calculate expiry (collection + 42 days) |
| trg_calculate_test_result | BEFORE UPDATE on TestReport | Auto-set overall_result from individual tests |
| trg_update_unit_status_after_test | AFTER UPDATE on TestReport | Update blood unit status based on test |
| trg_update_request_status | BEFORE UPDATE on BloodRequest | Auto-update request status |

### 6.2 Key Trigger: Auto-Update Inventory

```sql
-- When blood unit becomes Available → Increment inventory
-- When blood unit is Issued/Expired → Decrement inventory

CREATE TRIGGER trg_update_inventory_after_unit_update
AFTER UPDATE ON BloodUnit
FOR EACH ROW
BEGIN
    IF NEW.status = 'Available' AND OLD.status != 'Available' THEN
        UPDATE Inventory 
        SET total_units = total_units + 1
        WHERE blood_group_id = NEW.blood_group_id;
    END IF;
    
    IF OLD.status = 'Available' AND NEW.status IN ('Issued', 'Expired') THEN
        UPDATE Inventory 
        SET total_units = total_units - 1
        WHERE blood_group_id = NEW.blood_group_id;
    END IF;
END
```

---

## 7. Stored Procedures

### 7.1 sp_check_donor_eligibility
**Purpose:** Check if a donor can donate blood

```sql
CALL sp_check_donor_eligibility(1, @eligible, @message);
SELECT @eligible, @message;
```

**Checks:**
- Age between 18-65
- Weight at least 50 kg
- At least 90 days since last donation

---

### 7.2 sp_process_blood_request
**Purpose:** Approve or reject a blood request

```sql
CALL sp_process_blood_request(1, 2, 'Approve', @result);
SELECT @result;
```

---

### 7.3 sp_mark_expired_units
**Purpose:** Mark all expired blood units (run daily)

```sql
CALL sp_mark_expired_units();
```

---

## 8. Sample Queries Explained

### 8.1 Query Using JOIN - Available Blood by Group

```sql
SELECT 
    bg.group_name AS blood_group,
    COUNT(bu.unit_id) AS available_units
FROM BloodGroup bg
LEFT JOIN BloodUnit bu ON bg.blood_group_id = bu.blood_group_id 
    AND bu.status = 'Available'
GROUP BY bg.blood_group_id, bg.group_name;
```

**Explanation:**
- LEFT JOIN ensures all blood groups appear even if no units available
- WHERE clause filters to 'Available' status
- GROUP BY aggregates by blood group

---

### 8.2 Query Using SUBQUERY - Donors Above Average

```sql
SELECT donor_name, total_donations
FROM (
    SELECT d.donor_id, CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
           COUNT(dr.donation_id) AS total_donations
    FROM Donor d
    LEFT JOIN DonationRecord dr ON d.donor_id = dr.donor_id
    GROUP BY d.donor_id
) AS donor_stats
WHERE total_donations > (
    SELECT AVG(donation_count) 
    FROM (
        SELECT COUNT(*) AS donation_count 
        FROM DonationRecord 
        GROUP BY donor_id
    ) AS avg_calc
);
```

**Explanation:**
- Inner subquery calculates average donations per donor
- Outer query filters donors above this average
- Demonstrates nested subqueries

---

### 8.3 Query Using AGGREGATE - Monthly Statistics

```sql
SELECT 
    DATE_FORMAT(donation_date, '%Y-%m') AS month,
    COUNT(*) AS total_donations,
    COUNT(DISTINCT donor_id) AS unique_donors,
    SUM(CASE WHEN donation_type = 'Voluntary' THEN 1 ELSE 0 END) AS voluntary
FROM DonationRecord
GROUP BY DATE_FORMAT(donation_date, '%Y-%m');
```

**Explanation:**
- DATE_FORMAT extracts year-month for grouping
- COUNT(DISTINCT) counts unique donors
- CASE expression for conditional counting

---

## 9. Sample Data Summary

| Table | Records | Notes |
|-------|---------|-------|
| BloodGroup | 8 | All standard blood groups |
| Staff | 4 | 1 Admin, 3 Staff |
| Hospital | 4 | Various cities |
| Donor | 8 | Mix of genders, blood groups |
| BloodUnit | 10 | Various statuses |
| TestReport | 10 | One per blood unit |
| DonationRecord | 10 | Complete donation history |
| BloodRequest | 5 | Various statuses |
| Inventory | 8 | One per blood group |

---

## 10. Indexes Created

```sql
-- For search performance
CREATE INDEX idx_donor_blood_group ON Donor(blood_group_id);
CREATE INDEX idx_blood_unit_status ON BloodUnit(status);
CREATE INDEX idx_blood_unit_expiry ON BloodUnit(expiry_date);
CREATE INDEX idx_request_status ON BloodRequest(status);
CREATE INDEX idx_request_priority ON BloodRequest(priority);
```

---

## 11. How to Execute

### Step 1: Open MySQL Client
```bash
mysql -u root -p
```

### Step 2: Run the Script
```sql
SOURCE path/to/blood_bank_schema.sql;
```

### Step 3: Verify Tables
```sql
USE blood_bank_management;
SHOW TABLES;
```

### Step 4: Test a View
```sql
SELECT * FROM vw_blood_availability;
SELECT * FROM vw_dashboard_stats;
```

---

## ✅ Phase 4 Completion Checklist

- [x] CREATE DATABASE statement
- [x] 9 CREATE TABLE statements
- [x] All Primary Keys defined
- [x] 13 Foreign Keys with ON DELETE/UPDATE rules
- [x] 12 CHECK constraints
- [x] 12 UNIQUE constraints
- [x] 23 DEFAULT values
- [x] Performance indexes created
- [x] 5 Views created
- [x] 6 Triggers implemented
- [x] 3 Stored Procedures created
- [x] Sample data for all tables
- [x] 10 complex queries (JOIN, SUBQUERY, AGGREGATE)

---

## 📌 Ready for Phase 5?

Phase 4 (SQL Implementation) is complete.

**Next Phase: BACKEND (PYTHON + FLASK)**
- Project folder structure
- Database connection
- Flask routes for all features
- Parameterized queries

---

*Document Version: 1.0*
*Created for: Blood Bank Management System - Database CEP*
