# PHASE 2: DATABASE DESIGN
## Blood Bank Management System

---

## 1. Entity Identification

Based on the requirements analysis, we identify the following **9 entities** for our Blood Bank Management System:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         ENTITY OVERVIEW                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐             │
│   │    DONOR     │    │  BLOOD_GROUP │    │  BLOOD_UNIT  │             │
│   └──────────────┘    └──────────────┘    └──────────────┘             │
│                                                                         │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐             │
│   │   HOSPITAL   │    │BLOOD_REQUEST │    │  TEST_REPORT │             │
│   └──────────────┘    └──────────────┘    └──────────────┘             │
│                                                                         │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐             │
│   │    STAFF     │    │  INVENTORY   │    │DONATION_REC  │             │
│   └──────────────┘    └──────────────┘    └──────────────┘             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Entity-Attribute Table with Keys & Constraints

### 2.1 DONOR Entity

> Stores information about blood donors registered in the system.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **donor_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique donor identifier |
| national_id | VARCHAR(20) | UNIQUE, NOT NULL | National ID/CNIC number |
| first_name | VARCHAR(50) | NOT NULL | Donor's first name |
| last_name | VARCHAR(50) | NOT NULL | Donor's last name |
| date_of_birth | DATE | NOT NULL | For age calculation |
| gender | ENUM('Male','Female','Other') | NOT NULL | Donor's gender |
| blood_group_id | INT | FOREIGN KEY, NOT NULL | Reference to BloodGroup |
| phone | VARCHAR(15) | NOT NULL | Contact number |
| email | VARCHAR(100) | UNIQUE | Email address (optional) |
| address | VARCHAR(255) | NOT NULL | Residential address |
| city | VARCHAR(50) | NOT NULL | City name |
| weight | DECIMAL(5,2) | NOT NULL, CHECK (weight >= 50) | Weight in kg |
| registration_date | DATE | NOT NULL, DEFAULT CURDATE() | Registration date |
| is_eligible | BOOLEAN | DEFAULT TRUE | Current eligibility status |
| last_donation_date | DATE | NULL | Date of most recent donation |

**Keys:**
- **Primary Key:** `donor_id`
- **Candidate Keys:** `national_id`, `email`
- **Foreign Key:** `blood_group_id` → `BloodGroup(blood_group_id)`

**Business Rules:**
- Donor must be 18-65 years old (calculated from date_of_birth)
- Weight must be at least 50 kg
- Must wait 3 months between donations

---

### 2.2 BLOOD_GROUP Entity

> Master table storing blood group types.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **blood_group_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique blood group ID |
| group_name | VARCHAR(5) | UNIQUE, NOT NULL | Blood group (A+, O-, etc.) |
| can_donate_to | VARCHAR(50) | NOT NULL | Compatible recipient groups |
| can_receive_from | VARCHAR(50) | NOT NULL | Compatible donor groups |

**Keys:**
- **Primary Key:** `blood_group_id`
- **Candidate Key:** `group_name`

**Standard Blood Groups:**
```
┌────────────────┬─────────────────────────────┬─────────────────────────────┐
│ Blood Group    │ Can Donate To               │ Can Receive From            │
├────────────────┼─────────────────────────────┼─────────────────────────────┤
│ O-             │ All (Universal Donor)       │ O-                          │
│ O+             │ O+, A+, B+, AB+             │ O+, O-                      │
│ A-             │ A-, A+, AB-, AB+            │ A-, O-                      │
│ A+             │ A+, AB+                     │ A+, A-, O+, O-              │
│ B-             │ B-, B+, AB-, AB+            │ B-, O-                      │
│ B+             │ B+, AB+                     │ B+, B-, O+, O-              │
│ AB-            │ AB-, AB+                    │ AB-, A-, B-, O-             │
│ AB+            │ AB+ (Universal Recipient)   │ All                         │
└────────────────┴─────────────────────────────┴─────────────────────────────┘
```

---

### 2.3 BLOOD_UNIT Entity

> Tracks individual blood units collected from donors.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **unit_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique blood unit ID |
| unit_number | VARCHAR(20) | UNIQUE, NOT NULL | Human-readable unit code |
| donor_id | INT | FOREIGN KEY, NOT NULL | Reference to Donor |
| blood_group_id | INT | FOREIGN KEY, NOT NULL | Reference to BloodGroup |
| collection_date | DATE | NOT NULL | Date blood was collected |
| expiry_date | DATE | NOT NULL | Expiry date (42 days after collection) |
| volume_ml | INT | NOT NULL, DEFAULT 450, CHECK (volume_ml > 0) | Volume in milliliters |
| status | ENUM('Collected','Testing','Available','Reserved','Issued','Expired','Rejected') | NOT NULL, DEFAULT 'Collected' | Current status |
| collected_by | INT | FOREIGN KEY, NOT NULL | Staff who collected |
| storage_location | VARCHAR(50) | NULL | Storage refrigerator ID |

**Keys:**
- **Primary Key:** `unit_id`
- **Candidate Key:** `unit_number`
- **Foreign Keys:** 
  - `donor_id` → `Donor(donor_id)`
  - `blood_group_id` → `BloodGroup(blood_group_id)`
  - `collected_by` → `Staff(staff_id)`

**Business Rules:**
- Expiry date = Collection date + 42 days
- Cannot issue if status is not 'Available'
- Auto-update to 'Expired' when current_date > expiry_date

---

### 2.4 HOSPITAL Entity

> Stores registered hospitals that can request blood.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **hospital_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique hospital ID |
| hospital_name | VARCHAR(100) | NOT NULL | Hospital name |
| license_number | VARCHAR(50) | UNIQUE, NOT NULL | Medical license number |
| address | VARCHAR(255) | NOT NULL | Hospital address |
| city | VARCHAR(50) | NOT NULL | City |
| phone | VARCHAR(15) | NOT NULL | Contact number |
| email | VARCHAR(100) | UNIQUE, NOT NULL | Official email |
| contact_person | VARCHAR(100) | NOT NULL | Point of contact name |
| password_hash | VARCHAR(255) | NOT NULL | Hashed login password |
| is_active | BOOLEAN | DEFAULT TRUE | Account status |
| registration_date | DATE | NOT NULL, DEFAULT CURDATE() | Registration date |

**Keys:**
- **Primary Key:** `hospital_id`
- **Candidate Keys:** `license_number`, `email`

---

### 2.5 BLOOD_REQUEST Entity

> Tracks blood requests made by hospitals.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **request_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique request ID |
| hospital_id | INT | FOREIGN KEY, NOT NULL | Requesting hospital |
| blood_group_id | INT | FOREIGN KEY, NOT NULL | Required blood group |
| units_requested | INT | NOT NULL, CHECK (units_requested > 0) | Number of units needed |
| units_fulfilled | INT | DEFAULT 0 | Units provided so far |
| priority | ENUM('Normal','Urgent','Emergency') | NOT NULL, DEFAULT 'Normal' | Request priority |
| patient_name | VARCHAR(100) | NOT NULL | Patient name |
| patient_condition | VARCHAR(255) | NULL | Brief medical condition |
| request_date | DATETIME | NOT NULL, DEFAULT NOW() | Request timestamp |
| required_by_date | DATE | NOT NULL | When blood is needed |
| status | ENUM('Pending','Approved','Partial','Fulfilled','Rejected','Cancelled') | NOT NULL, DEFAULT 'Pending' | Request status |
| processed_by | INT | FOREIGN KEY, NULL | Staff who processed |
| processed_date | DATETIME | NULL | When request was processed |
| remarks | VARCHAR(255) | NULL | Additional notes |

**Keys:**
- **Primary Key:** `request_id`
- **Foreign Keys:** 
  - `hospital_id` → `Hospital(hospital_id)`
  - `blood_group_id` → `BloodGroup(blood_group_id)`
  - `processed_by` → `Staff(staff_id)`

---

### 2.6 TEST_REPORT Entity

> Stores blood testing results for each blood unit.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **test_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique test ID |
| unit_id | INT | FOREIGN KEY, UNIQUE, NOT NULL | Blood unit tested |
| tested_by | INT | FOREIGN KEY, NOT NULL | Staff who performed test |
| test_date | DATE | NOT NULL | Date of testing |
| hiv_test | ENUM('Positive','Negative','Pending') | NOT NULL, DEFAULT 'Pending' | HIV screening |
| hepatitis_b_test | ENUM('Positive','Negative','Pending') | NOT NULL, DEFAULT 'Pending' | Hepatitis B screening |
| hepatitis_c_test | ENUM('Positive','Negative','Pending') | NOT NULL, DEFAULT 'Pending' | Hepatitis C screening |
| syphilis_test | ENUM('Positive','Negative','Pending') | NOT NULL, DEFAULT 'Pending' | Syphilis screening |
| malaria_test | ENUM('Positive','Negative','Pending') | NOT NULL, DEFAULT 'Pending' | Malaria screening |
| blood_pressure | VARCHAR(10) | NULL | BP at donation (e.g., 120/80) |
| hemoglobin_level | DECIMAL(4,1) | NULL, CHECK (hemoglobin_level > 0) | Hb level in g/dL |
| overall_result | ENUM('Passed','Failed','Pending') | NOT NULL, DEFAULT 'Pending' | Final test result |
| remarks | VARCHAR(255) | NULL | Additional observations |

**Keys:**
- **Primary Key:** `test_id`
- **Candidate Key:** `unit_id` (one test per unit)
- **Foreign Keys:** 
  - `unit_id` → `BloodUnit(unit_id)`
  - `tested_by` → `Staff(staff_id)`

**Business Rules:**
- If ANY test is 'Positive', overall_result = 'Failed'
- Blood unit can only be marked 'Available' if overall_result = 'Passed'

---

### 2.7 STAFF Entity

> Stores blood bank staff information and credentials.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **staff_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique staff ID |
| employee_code | VARCHAR(20) | UNIQUE, NOT NULL | Employee code |
| first_name | VARCHAR(50) | NOT NULL | Staff first name |
| last_name | VARCHAR(50) | NOT NULL | Staff last name |
| email | VARCHAR(100) | UNIQUE, NOT NULL | Email address |
| phone | VARCHAR(15) | NOT NULL | Contact number |
| role | ENUM('Admin','Staff') | NOT NULL, DEFAULT 'Staff' | User role |
| password_hash | VARCHAR(255) | NOT NULL | Hashed password |
| hire_date | DATE | NOT NULL | Date of joining |
| is_active | BOOLEAN | DEFAULT TRUE | Account status |
| last_login | DATETIME | NULL | Last login timestamp |

**Keys:**
- **Primary Key:** `staff_id`
- **Candidate Keys:** `employee_code`, `email`

---

### 2.8 INVENTORY Entity

> Aggregated blood stock summary by blood group.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **inventory_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique inventory ID |
| blood_group_id | INT | FOREIGN KEY, UNIQUE, NOT NULL | Blood group reference |
| total_units | INT | NOT NULL, DEFAULT 0, CHECK (total_units >= 0) | Total available units |
| units_reserved | INT | NOT NULL, DEFAULT 0 | Reserved for requests |
| last_updated | DATETIME | NOT NULL, DEFAULT NOW() | Last update timestamp |
| minimum_threshold | INT | DEFAULT 10 | Low stock alert threshold |

**Keys:**
- **Primary Key:** `inventory_id`
- **Candidate Key:** `blood_group_id` (one record per blood group)
- **Foreign Key:** `blood_group_id` → `BloodGroup(blood_group_id)`

**Note:** This table is denormalized for performance. It can be derived from BloodUnit table but is maintained for quick dashboard queries.

---

### 2.9 DONATION_RECORD Entity

> Records each blood donation event.

| Attribute | Data Type | Constraints | Description |
|-----------|-----------|-------------|-------------|
| **donation_id** | INT | PRIMARY KEY, AUTO_INCREMENT | Unique donation ID |
| donor_id | INT | FOREIGN KEY, NOT NULL | Donor reference |
| unit_id | INT | FOREIGN KEY, UNIQUE, NOT NULL | Blood unit created |
| donation_date | DATE | NOT NULL | Date of donation |
| donation_time | TIME | NOT NULL | Time of donation |
| collected_by | INT | FOREIGN KEY, NOT NULL | Staff who collected |
| donation_type | ENUM('Voluntary','Replacement') | NOT NULL, DEFAULT 'Voluntary' | Type of donation |
| donor_weight | DECIMAL(5,2) | NOT NULL | Weight at donation |
| blood_pressure | VARCHAR(10) | NOT NULL | BP reading |
| pulse_rate | INT | NOT NULL | Pulse rate |
| remarks | VARCHAR(255) | NULL | Any observations |

**Keys:**
- **Primary Key:** `donation_id`
- **Candidate Key:** `unit_id` (one donation per unit)
- **Composite Key Candidate:** `(donor_id, donation_date)` - A donor can donate only once per day
- **Foreign Keys:** 
  - `donor_id` → `Donor(donor_id)`
  - `unit_id` → `BloodUnit(unit_id)`
  - `collected_by` → `Staff(staff_id)`

---

## 3. Key Summary Table

| Entity | Primary Key | Candidate Keys | Foreign Keys | Composite Key |
|--------|-------------|----------------|--------------|---------------|
| Donor | donor_id | national_id, email | blood_group_id | - |
| BloodGroup | blood_group_id | group_name | - | - |
| BloodUnit | unit_id | unit_number | donor_id, blood_group_id, collected_by | - |
| Hospital | hospital_id | license_number, email | - | - |
| BloodRequest | request_id | - | hospital_id, blood_group_id, processed_by | - |
| TestReport | test_id | unit_id | unit_id, tested_by | - |
| Staff | staff_id | employee_code, email | - | - |
| Inventory | inventory_id | blood_group_id | blood_group_id | - |
| DonationRecord | donation_id | unit_id | donor_id, unit_id, collected_by | (donor_id, donation_date)* |

*Composite key is used as a UNIQUE constraint, not primary key.

---

## 4. Constraint Summary

### 4.1 NOT NULL Constraints

All required fields for data integrity:
- Donor: national_id, first_name, last_name, date_of_birth, gender, phone, address, city, weight
- BloodUnit: unit_number, donor_id, blood_group_id, collection_date, expiry_date
- Hospital: hospital_name, license_number, address, city, phone, email, contact_person, password_hash
- BloodRequest: hospital_id, blood_group_id, units_requested, patient_name, request_date, required_by_date
- All foreign keys are NOT NULL (mandatory relationships)

### 4.2 UNIQUE Constraints

| Entity | Column(s) | Purpose |
|--------|-----------|---------|
| Donor | national_id | No duplicate national IDs |
| Donor | email | No duplicate emails |
| BloodGroup | group_name | No duplicate blood groups |
| BloodUnit | unit_number | Each unit has unique code |
| Hospital | license_number | No duplicate licenses |
| Hospital | email | No duplicate emails |
| Staff | employee_code | No duplicate employee codes |
| Staff | email | No duplicate emails |
| TestReport | unit_id | One test per blood unit |
| Inventory | blood_group_id | One inventory record per group |
| DonationRecord | (donor_id, donation_date) | One donation per donor per day |

### 4.3 CHECK Constraints

| Entity | Column | Constraint | Purpose |
|--------|--------|------------|---------|
| Donor | weight | weight >= 50 | Minimum donation weight |
| BloodUnit | volume_ml | volume_ml > 0 | Positive volume |
| BloodRequest | units_requested | units_requested > 0 | At least 1 unit |
| TestReport | hemoglobin_level | hemoglobin_level > 0 | Positive Hb level |
| Inventory | total_units | total_units >= 0 | No negative stock |

### 4.4 DEFAULT Constraints

| Entity | Column | Default Value |
|--------|--------|---------------|
| Donor | is_eligible | TRUE |
| Donor | registration_date | CURDATE() |
| BloodUnit | volume_ml | 450 |
| BloodUnit | status | 'Collected' |
| Hospital | is_active | TRUE |
| BloodRequest | units_fulfilled | 0 |
| BloodRequest | priority | 'Normal' |
| BloodRequest | status | 'Pending' |
| TestReport | overall_result | 'Pending' |
| Staff | role | 'Staff' |
| Staff | is_active | TRUE |
| Inventory | total_units | 0 |
| Inventory | units_reserved | 0 |

---

## 5. ER Diagram

### 5.1 Entity-Relationship Diagram (Textual Representation)

```
                                    ┌─────────────────┐
                                    │   BLOOD_GROUP   │
                                    │─────────────────│
                                    │ blood_group_id  │◄───────────────────────────────┐
                                    │ group_name      │                                │
                                    │ can_donate_to   │                                │
                                    │ can_receive_from│                                │
                                    └────────┬────────┘                                │
                                             │                                         │
                               ┌─────────────┼─────────────┐                          │
                               │             │             │                          │
                               │ 1           │ 1           │ 1                        │
                               │             │             │                          │
                               ▼ N           ▼ N           ▼ 1                        │
                    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
                    │      DONOR       │  │    BLOOD_UNIT    │  │    INVENTORY     │  │
                    │──────────────────│  │──────────────────│  │──────────────────│  │
                    │ donor_id    [PK] │  │ unit_id     [PK] │  │ inventory_id [PK]│  │
                    │ national_id [UK] │  │ unit_number [UK] │  │ blood_group_id[FK]│─┘
                    │ blood_group_id[FK]│  │ donor_id    [FK] │  │ total_units      │
                    │ first_name       │  │ blood_group_id[FK]│  │ units_reserved   │
                    │ last_name        │  │ collected_by [FK]│  └──────────────────┘
                    │ date_of_birth    │  │ collection_date  │
                    │ gender           │  │ expiry_date      │
                    │ phone            │  │ volume_ml        │
                    │ email       [UK] │  │ status           │
                    │ address          │  │ storage_location │
                    │ city             │  └────────┬─────────┘
                    │ weight           │           │
                    │ is_eligible      │           │ 1
                    │ last_donation_date│          │
                    └────────┬─────────┘           │
                             │                     │
                             │ 1                   │
                             │                     │
                             ▼ N                   ▼ 1
                    ┌──────────────────┐  ┌──────────────────┐
                    │ DONATION_RECORD  │  │   TEST_REPORT    │
                    │──────────────────│  │──────────────────│
                    │ donation_id [PK] │  │ test_id     [PK] │
                    │ donor_id    [FK] │  │ unit_id [FK][UK] │
                    │ unit_id [FK][UK] │  │ tested_by   [FK] │
                    │ collected_by [FK]│  │ test_date        │
                    │ donation_date    │  │ hiv_test         │
                    │ donation_time    │  │ hepatitis_b_test │
                    │ donation_type    │  │ hepatitis_c_test │
                    │ donor_weight     │  │ syphilis_test    │
                    │ blood_pressure   │  │ malaria_test     │
                    │ pulse_rate       │  │ hemoglobin_level │
                    │ remarks          │  │ overall_result   │
                    └──────────────────┘  │ remarks          │
                                          └──────────────────┘
                                                   │
                                                   │ tested_by
                                                   │
        ┌──────────────────────────────────────────┼──────────────────────────────┐
        │                                          │                              │
        │                                          ▼                              │
        │                                 ┌──────────────────┐                    │
        │                                 │      STAFF       │                    │
        │                                 │──────────────────│                    │
        │                                 │ staff_id    [PK] │                    │
        │                                 │ employee_code[UK]│                    │
        │                                 │ first_name       │                    │
        │                                 │ last_name        │                    │
        │                                 │ email       [UK] │                    │
        │                                 │ phone            │                    │
        │                                 │ role             │                    │
        │                                 │ password_hash    │                    │
        │                                 │ hire_date        │                    │
        │                                 │ is_active        │                    │
        │                                 │ last_login       │                    │
        │                                 └────────┬─────────┘                    │
        │                                          │                              │
        │              ┌───────────────────────────┴──────────────────┐           │
        │              │                                              │           │
        │              │ processed_by                                 │           │
        │              ▼ N                                            ▼ N         │
        │     ┌──────────────────┐                          ┌──────────────────┐  │
        │     │  BLOOD_REQUEST   │                          │    HOSPITAL      │  │
        │     │──────────────────│                          │──────────────────│  │
        │     │ request_id  [PK] │                          │ hospital_id [PK] │  │
        │     │ hospital_id [FK] │◄────────────────────────►│ hospital_name    │  │
        │     │ blood_group_id[FK]│                         │ license_number[UK]│  │
        │     │ processed_by [FK]│                          │ address          │  │
        │     │ units_requested  │                          │ city             │  │
        │     │ units_fulfilled  │                          │ phone            │  │
        │     │ priority         │                          │ email       [UK] │  │
        │     │ patient_name     │                          │ contact_person   │  │
        │     │ request_date     │                          │ password_hash    │  │
        │     │ required_by_date │                          │ is_active        │  │
        │     │ status           │                          │ registration_date│  │
        │     │ remarks          │                          └──────────────────┘  │
        │     └──────────────────┘                                                │
        │              │                                                          │
        │              │ blood_group_id                                           │
        │              └──────────────────────────────────────────────────────────┤
        │                                                                         │
        └─────────────────────────────────────────────────────────────────────────┘
                              (connects to BLOOD_GROUP)
```

### 5.2 Simplified ER Diagram

```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│             │    N:1  │             │   1:N   │             │
│    DONOR    │─────────│ BLOOD_GROUP │─────────│  BLOOD_UNIT │
│             │ has     │             │ has     │             │
└──────┬──────┘         └──────┬──────┘         └──────┬──────┘
       │                       │                       │
       │ 1:N                   │ 1:N                   │ 1:1
       │ donates               │                       │ has
       ▼                       │                       ▼
┌─────────────┐                │                ┌─────────────┐
│  DONATION   │                │                │   TEST      │
│  RECORD     │                │                │   REPORT    │
└─────────────┘                │                └─────────────┘
                               │
                               │ 1:1
                               │
                               ▼
                        ┌─────────────┐
                        │  INVENTORY  │
                        └─────────────┘

┌─────────────┐         ┌─────────────────┐         ┌─────────────┐
│             │    1:N  │                 │   N:1   │             │
│  HOSPITAL   │─────────│  BLOOD_REQUEST  │─────────│ BLOOD_GROUP │
│             │ makes   │                 │ for     │             │
└─────────────┘         └────────┬────────┘         └─────────────┘
                                 │
                                 │ N:1
                                 │ processed by
                                 ▼
                          ┌─────────────┐
                          │    STAFF    │
                          └─────────────┘
```

---

## 6. Relationship Details

### 6.1 Relationship Matrix

| Relationship | Entity 1 | Entity 2 | Cardinality | Type | Participation |
|--------------|----------|----------|-------------|------|---------------|
| R1 | Donor | BloodGroup | N:1 | has | Total : Total |
| R2 | BloodUnit | BloodGroup | N:1 | belongs_to | Total : Total |
| R3 | BloodUnit | Donor | N:1 | donated_by | Total : Partial |
| R4 | BloodUnit | Staff | N:1 | collected_by | Total : Partial |
| R5 | TestReport | BloodUnit | 1:1 | tests | Total : Partial |
| R6 | TestReport | Staff | N:1 | tested_by | Total : Partial |
| R7 | DonationRecord | Donor | N:1 | records_donation | Total : Partial |
| R8 | DonationRecord | BloodUnit | 1:1 | produces | Total : Total |
| R9 | DonationRecord | Staff | N:1 | recorded_by | Total : Partial |
| R10 | BloodRequest | Hospital | N:1 | requested_by | Total : Partial |
| R11 | BloodRequest | BloodGroup | N:1 | requests | Total : Total |
| R12 | BloodRequest | Staff | N:1 | processed_by | Partial : Partial |
| R13 | Inventory | BloodGroup | 1:1 | tracks | Total : Total |

### 6.2 Relationship Explanations

#### R1: Donor - has - BloodGroup (N:1)
- **Description:** Each donor has one blood group; each blood group can be associated with many donors.
- **Cardinality:** Many-to-One (N:1)
- **Participation:** 
  - Donor → Total (every donor must have a blood group)
  - BloodGroup → Total (every blood group exists, but may have 0 donors)

#### R3: BloodUnit - donated_by - Donor (N:1)
- **Description:** Each blood unit comes from one donor; a donor can provide many blood units over time.
- **Cardinality:** Many-to-One (N:1)
- **Participation:**
  - BloodUnit → Total (every unit must have a donor)
  - Donor → Partial (a donor may not have donated yet)

#### R5: TestReport - tests - BloodUnit (1:1)
- **Description:** Each blood unit has exactly one test report; each test report is for exactly one blood unit.
- **Cardinality:** One-to-One (1:1)
- **Participation:**
  - TestReport → Total (test report must be for a unit)
  - BloodUnit → Partial (unit may not be tested yet)

#### R10: BloodRequest - requested_by - Hospital (N:1)
- **Description:** Each request comes from one hospital; a hospital can make many requests.
- **Cardinality:** Many-to-One (N:1)
- **Participation:**
  - BloodRequest → Total (every request must come from a hospital)
  - Hospital → Partial (hospital may not have made any requests)

---

## 7. Schema Diagram Summary

```
┌──────────────────────────────────────────────────────────────────────────┐
│                          DATABASE SCHEMA                                 │
│                      blood_bank_management                               │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────┐    ┌────────────┐    ┌────────────┐    ┌────────────┐   │
│  │   Staff    │    │BloodGroup  │    │  Donor     │    │ Hospital   │   │
│  │ (staff_id) │    │(bg_id)     │    │ (donor_id) │    │(hospital_id)│  │
│  └─────┬──────┘    └─────┬──────┘    └─────┬──────┘    └─────┬──────┘   │
│        │                 │                 │                  │          │
│        │         ┌───────┴───────┐         │                  │          │
│        │         │               │         │                  │          │
│        │         ▼               ▼         ▼                  │          │
│        │    ┌─────────┐    ┌─────────┐    │                   │          │
│        │    │Inventory│    │BloodUnit│◄───┘                   │          │
│        │    └─────────┘    └────┬────┘                        │          │
│        │                        │                             │          │
│        │         ┌──────────────┼──────────────┐              │          │
│        │         │              │              │              │          │
│        │         ▼              ▼              ▼              ▼          │
│        │    ┌─────────┐   ┌──────────┐   ┌─────────────┐                 │
│        └───►│TestReport│   │Donation  │   │BloodRequest │◄───────────────┘│
│             │          │   │Record    │   │             │                 │
│             └──────────┘   └──────────┘   └─────────────┘                 │
│                                                                          │
│  Legend: ──► = Foreign Key Relationship                                  │
│          (X) = Primary Key                                               │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 8. Design Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| Separate BloodGroup table | Master data that doesn't change; avoids redundancy |
| Inventory as separate table | Denormalization for dashboard performance; could be a view |
| unit_id as PK for BloodUnit | Auto-increment is simpler than composite key |
| 1:1 between TestReport and BloodUnit | Each unit tested once; UNIQUE constraint on unit_id |
| Staff processes requests | Audit trail for who approved/rejected |
| ENUM for status fields | Limited, predefined values; database-enforced validation |
| Password stored as hash | Security best practice |

---

## ✅ Phase 2 Completion Checklist

- [x] All 9 entities identified
- [x] Attributes listed for each entity
- [x] Primary Keys defined
- [x] Foreign Keys defined
- [x] Candidate Keys identified
- [x] Composite Keys identified where applicable
- [x] NOT NULL constraints specified
- [x] UNIQUE constraints specified
- [x] CHECK constraints specified
- [x] DEFAULT values specified
- [x] ER Diagram created (textual)
- [x] Relationships defined with cardinality
- [x] Participation (total/partial) documented

---

## 📌 Ready for Phase 3?

Phase 2 (Database Design) is complete.

**Next Phase: NORMALIZATION**
- Functional dependencies analysis
- Step-by-step normalization (1NF → 2NF → 3NF)
- Justification of final design

---

*Document Version: 1.0*
*Created for: Blood Bank Management System - Database CEP*
