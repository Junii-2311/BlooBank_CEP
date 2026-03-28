# PHASE 1: REQUIREMENT ANALYSIS
## Blood Bank Management System

---

## 1. Problem Statement

Blood banks are critical healthcare facilities that collect, test, process, store, and distribute blood and blood components to hospitals and patients in need. However, many blood banks, especially in developing regions, still rely on manual record-keeping systems that are prone to:

- **Data Inconsistency**: Manual entries lead to errors in donor records, blood inventory, and distribution logs.
- **Inventory Mismanagement**: Difficulty tracking blood unit expiration dates leads to wastage of precious blood resources.
- **Delayed Response**: Manual searching for compatible blood during emergencies wastes critical time.
- **Poor Traceability**: Lack of proper tracking from donation to transfusion creates accountability issues.
- **Inefficient Communication**: Hospitals struggle to communicate urgent blood requirements efficiently.
- **Compliance Issues**: Difficulty maintaining proper records for regulatory audits.

### The Core Problem

> There is a critical need for a centralized, computerized Blood Bank Management System that can efficiently manage the entire blood supply chain—from donor registration and blood collection to testing, storage, and distribution to hospitals—while ensuring data integrity, regulatory compliance, and rapid response to emergency blood requests.

---

## 2. Objectives

### Primary Objectives

| # | Objective | Description |
|---|-----------|-------------|
| 1 | **Donor Management** | Register, track, and maintain comprehensive donor information including donation history and eligibility status |
| 2 | **Blood Inventory Control** | Track all blood units with their blood group, collection date, expiry date, and availability status |
| 3 | **Blood Testing Records** | Maintain detailed test reports for each blood unit including screening for infectious diseases |
| 4 | **Hospital Request Processing** | Handle blood requests from hospitals with priority-based allocation |
| 5 | **Automated Alerts** | Generate alerts for low inventory, expiring blood units, and pending requests |
| 6 | **Reporting & Analytics** | Generate reports on donations, distributions, inventory levels, and donor statistics |

### Secondary Objectives

- Ensure data security and integrity through proper access control
- Maintain audit trails for all critical operations
- Reduce blood wastage by efficient expiry management
- Facilitate quick blood availability searches during emergencies
- Support multiple blood banks within the system (scalability)

---

## 3. Scope of the System

### 3.1 In Scope (Features to be Implemented)

#### Module 1: Donor Management
- New donor registration with complete demographic data
- Donor eligibility check (age, weight, last donation date)
- Donor search and update functionality
- Donation history tracking
- Donor card generation

#### Module 2: Blood Collection & Processing
- Blood unit registration with unique ID
- Blood group assignment
- Component separation tracking (if applicable)
- Collection staff assignment

#### Module 3: Blood Testing
- Test report entry (HIV, Hepatitis B, Hepatitis C, Syphilis, Malaria)
- Test result status (Passed/Failed/Pending)
- Quarantine management for untested/failed units

#### Module 4: Inventory Management
- Real-time blood stock by blood group
- Expiry date tracking
- Automatic status updates (Available/Reserved/Expired/Issued)
- Low stock alerts

#### Module 5: Hospital Management
- Hospital registration
- Blood request submission
- Request status tracking (Pending/Approved/Rejected/Fulfilled)
- Emergency request prioritization

#### Module 6: Blood Distribution
- Blood unit allocation to requests
- Issue/dispatch recording
- Cross-match verification entry

#### Module 7: Staff Management
- Staff registration and role assignment
- Login credential management
- Activity logging

#### Module 8: Reports & Dashboard
- Admin dashboard with key metrics
- Blood availability reports
- Donation statistics
- Expiry alerts report
- Hospital request history

### 3.2 Out of Scope (Not Implemented)

- Online blood request by general public
- Mobile application
- Integration with external hospital systems (HL7/FHIR)
- Billing and payment processing
- SMS/Email notifications (can be mentioned as future enhancement)
- Multiple blood bank branch management
- Blood component separation details (simplified model)

---

## 4. System Actors

### 4.1 Actor Identification

```
┌─────────────────────────────────────────────────────────────────┐
│                    BLOOD BANK MANAGEMENT SYSTEM                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐   │
│    │  ADMIN  │    │  STAFF  │    │  DONOR  │    │HOSPITAL │   │
│    └────┬────┘    └────┬────┘    └────┬────┘    └────┬────┘   │
│         │              │              │              │         │
│         ▼              ▼              ▼              ▼         │
│    [Full Access]  [Operations]   [Limited]    [Requests]      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 Detailed Actor Descriptions

#### ACTOR 1: Admin (System Administrator)

| Attribute | Details |
|-----------|---------|
| **Role** | System administrator with full access |
| **Responsibilities** | System configuration, user management, report generation, data oversight |
| **Access Level** | Full (Read/Write/Delete on all modules) |

**Use Cases:**
- Manage staff accounts (Create, Update, Deactivate)
- View all system reports and analytics
- Manage hospital registrations
- Override system restrictions if needed
- View audit logs
- Configure system settings
- Manage blood group master data

---

#### ACTOR 2: Staff (Blood Bank Staff/Technician)

| Attribute | Details |
|-----------|---------|
| **Role** | Day-to-day blood bank operations |
| **Responsibilities** | Donor handling, blood collection, testing, inventory management |
| **Access Level** | Operational (Read/Write on assigned modules) |

**Use Cases:**
- Register new donors
- Record blood donations
- Enter test results
- Update blood unit status
- Process hospital blood requests
- Issue blood units
- View inventory status
- Generate operational reports

---

#### ACTOR 3: Donor

| Attribute | Details |
|-----------|---------|
| **Role** | Blood donor (external actor) |
| **Responsibilities** | Provide accurate personal/medical information, donate blood |
| **Access Level** | None (interacts through staff) |

**Interactions:**
- Provides information for registration
- Receives donor card
- Donates blood at scheduled appointments
- May inquire about donation eligibility

> **Note:** In this system, donors do not have direct system access. All donor interactions are mediated through Staff.

---

#### ACTOR 4: Hospital (Hospital Representative)

| Attribute | Details |
|-----------|---------|
| **Role** | External entity requesting blood |
| **Responsibilities** | Submit blood requests, receive blood units |
| **Access Level** | Limited (Own requests only) |

**Use Cases:**
- Register hospital in the system
- Submit new blood requests
- View status of submitted requests
- Receive blood units
- View request history

---

#### ACTOR 5: Lab Technician (Sub-role of Staff) - *Optional*

| Attribute | Details |
|-----------|---------|
| **Role** | Specialized staff for blood testing |
| **Responsibilities** | Conduct blood tests, enter test results |
| **Access Level** | Testing module only |

**Use Cases:**
- Access pending blood units for testing
- Enter test results
- Mark units as passed/failed

> **Design Decision:** For simplicity in this academic project, Lab Technician can be consolidated under the Staff role with appropriate permissions.

---

## 5. Functional Requirements

### FR-1: Donor Management
| ID | Requirement |
|----|-------------|
| FR-1.1 | System shall allow registration of new donors with personal details |
| FR-1.2 | System shall validate donor eligibility based on age (18-65), weight (>50kg), and last donation date (>3 months) |
| FR-1.3 | System shall maintain complete donation history for each donor |
| FR-1.4 | System shall allow search of donors by ID, name, or blood group |

### FR-2: Blood Unit Management
| ID | Requirement |
|----|-------------|
| FR-2.1 | System shall generate unique ID for each blood unit |
| FR-2.2 | System shall track blood unit status (Collected → Testing → Available → Issued/Expired) |
| FR-2.3 | System shall automatically mark units as expired after 42 days (for whole blood) |
| FR-2.4 | System shall not allow issuance of expired or untested blood units |

### FR-3: Testing Module
| ID | Requirement |
|----|-------------|
| FR-3.1 | System shall record test results for mandatory screenings |
| FR-3.2 | System shall mark blood unit as rejected if any test fails |
| FR-3.3 | System shall maintain complete test history |

### FR-4: Hospital Requests
| ID | Requirement |
|----|-------------|
| FR-4.1 | System shall allow hospitals to submit blood requests |
| FR-4.2 | System shall support priority levels (Normal, Urgent, Emergency) |
| FR-4.3 | System shall track request status through fulfillment |
| FR-4.4 | System shall validate blood availability before approval |

### FR-5: Inventory & Reports
| ID | Requirement |
|----|-------------|
| FR-5.1 | System shall display real-time blood stock by blood group |
| FR-5.2 | System shall alert when stock falls below threshold |
| FR-5.3 | System shall generate reports on donations, distributions, and expiries |

---

## 6. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Security** | Passwords must be hashed; SQL injection prevention required |
| **Reliability** | System should handle concurrent users without data corruption |
| **Usability** | Interface should be intuitive for non-technical staff |
| **Performance** | Queries should return results within 3 seconds |
| **Maintainability** | Code should follow MVC pattern with clear separation |
| **Portability** | System should run on Windows/Linux with Python 3.x |

---

## 7. System Boundary Diagram

```
                         ┌──────────────────────────────────────┐
                         │     BLOOD BANK MANAGEMENT SYSTEM     │
                         │                                      │
     ┌───────┐           │  ┌────────────────────────────────┐ │
     │ ADMIN │◄─────────►│  │     AUTHENTICATION MODULE      │ │
     └───────┘           │  └────────────────────────────────┘ │
                         │                                      │
     ┌───────┐           │  ┌────────────────────────────────┐ │
     │ STAFF │◄─────────►│  │       DONOR MANAGEMENT         │ │
     └───────┘           │  └────────────────────────────────┘ │
                         │                                      │
                         │  ┌────────────────────────────────┐ │
                         │  │    BLOOD UNIT MANAGEMENT       │ │
                         │  └────────────────────────────────┘ │
     ┌───────┐           │                                      │
     │ DONOR │──────────►│  ┌────────────────────────────────┐ │
     └───────┘           │  │      TESTING MODULE            │ │
   (via Staff)           │  └────────────────────────────────┘ │
                         │                                      │
                         │  ┌────────────────────────────────┐ │
     ┌──────────┐        │  │    INVENTORY MANAGEMENT        │ │
     │ HOSPITAL │◄──────►│  └────────────────────────────────┘ │
     └──────────┘        │                                      │
                         │  ┌────────────────────────────────┐ │
                         │  │    REQUEST PROCESSING          │ │
                         │  └────────────────────────────────┘ │
                         │                                      │
                         │  ┌────────────────────────────────┐ │
                         │  │    REPORTS & DASHBOARD         │ │
                         │  └────────────────────────────────┘ │
                         │                                      │
                         └──────────────────────────────────────┘
```

---

## 8. Use Case Summary

| Use Case ID | Use Case Name | Primary Actor | Description |
|-------------|---------------|---------------|-------------|
| UC-01 | Login | Admin/Staff/Hospital | Authenticate user and grant role-based access |
| UC-02 | Register Donor | Staff | Add new donor to the system |
| UC-03 | Record Donation | Staff | Record blood donation from a donor |
| UC-04 | Enter Test Results | Staff | Record test results for a blood unit |
| UC-05 | Check Blood Availability | Staff/Hospital | Search available blood by group |
| UC-06 | Submit Blood Request | Hospital | Request blood units |
| UC-07 | Process Blood Request | Staff | Approve/reject blood requests |
| UC-08 | Issue Blood Unit | Staff | Dispatch blood to hospital |
| UC-09 | View Inventory | Staff/Admin | View current blood stock |
| UC-10 | Generate Reports | Admin | Create various system reports |
| UC-11 | Manage Staff | Admin | Add/update/remove staff accounts |
| UC-12 | Manage Hospitals | Admin | Register/update hospital records |

---

## 9. Assumptions and Constraints

### Assumptions
1. Single blood bank location (no multi-branch support)
2. Staff are trained to use computer systems
3. Reliable electricity and internet connectivity
4. Blood is stored as whole units (component separation simplified)
5. Standard blood groups (A+, A-, B+, B-, AB+, AB-, O+, O-)

### Constraints
1. Academic project timeline constraints
2. No actual medical device integration
3. Single database server deployment
4. No real-time external notifications
5. English language interface only

---

## 10. Glossary

| Term | Definition |
|------|------------|
| **Blood Unit** | A single unit of collected blood (~450ml) with unique identifier |
| **Blood Group** | Classification of blood (ABO + Rh factor) |
| **Cross-match** | Compatibility test before transfusion |
| **Expiry** | Blood units expire 42 days after collection |
| **Quarantine** | Status of blood units awaiting test results |
| **Screening** | Mandatory tests for infectious diseases |

---

## ✅ Phase 1 Completion Checklist

- [x] Problem Statement defined
- [x] Objectives (Primary & Secondary) listed
- [x] Scope (In-scope & Out-of-scope) defined
- [x] Actors identified and described
- [x] Functional Requirements documented
- [x] Non-Functional Requirements documented
- [x] System Boundary Diagram created
- [x] Use Cases summarized
- [x] Assumptions and Constraints listed

---

## 📌 Ready for Phase 2?

Phase 1 (Requirement Analysis) is complete. 

**Next Phase: DATABASE DESIGN**
- Entity identification
- Attribute listing
- Keys and constraints
- ER Diagram
- Relationship definitions

---

*Document Version: 1.0*  
*Created for: Blood Bank Management System - Database CEP*  
*Academic Year: 8th Semester*
