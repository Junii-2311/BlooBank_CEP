# PHASE 5: BACKEND (PYTHON + FLASK)
## Blood Bank Management System

---

## 1. Project Structure

```
Blood Bank/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── config.py             # Configuration settings
│   ├── database.py           # Database connection handler
│   ├── models/               # Data access layer
│   │   ├── __init__.py
│   │   ├── donor.py          # Donor operations
│   │   ├── blood_unit.py     # Blood unit operations
│   │   ├── hospital.py       # Hospital operations
│   │   ├── blood_request.py  # Request operations
│   │   ├── staff.py          # Staff operations
│   │   └── inventory.py      # Inventory operations
│   ├── routes/               # Route handlers (Controllers)
│   │   ├── __init__.py
│   │   ├── auth.py           # Authentication routes
│   │   ├── donor.py          # Donor management
│   │   ├── blood_unit.py     # Blood unit management
│   │   ├── hospital.py       # Hospital management
│   │   ├── blood_request.py  # Request management
│   │   └── dashboard.py      # Dashboard views
│   ├── templates/            # HTML templates (Phase 6)
│   └── static/               # CSS, JS, images (Phase 6)
├── database/
│   └── blood_bank_schema.sql
├── docs/
├── requirements.txt
└── run.py                    # Entry point
```

---

## 2. Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Language | Python | 3.8+ |
| Framework | Flask | 3.0.0 |
| Database Connector | mysql-connector-python | 8.2.0 |
| Password Hashing | bcrypt | 4.1.2 |
| Environment Variables | python-dotenv | 1.0.0 |

---

## 3. MVC Architecture Pattern

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                │
│                    (HTML Templates)                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         ROUTES                                  │
│                     (Controllers)                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │  auth.py │ │ donor.py │ │blood_unit│ │dashboard │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         MODELS                                  │
│                    (Data Access Layer)                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │  donor   │ │blood_unit│ │ hospital │ │inventory │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       DATABASE                                  │
│                   (MySQL Connection)                            │
│                     database.py                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Database Connection

### 4.1 Connection Pooling

```python
# Connection pool for efficient database access
cls._pool = pooling.MySQLConnectionPool(
    pool_name="blood_bank_pool",
    pool_size=5,
    host=config.DB_HOST,
    user=config.DB_USER,
    password=config.DB_PASSWORD,
    database=config.DB_NAME
)
```

**Benefits:**
- Reuses connections instead of creating new ones
- Improves performance
- Prevents connection exhaustion

### 4.2 Parameterized Queries (SQL Injection Prevention)

```python
# SAFE - Parameterized query
query = "SELECT * FROM Donor WHERE national_id = %s"
result = Database.execute_query(query, (national_id,))

# UNSAFE - String concatenation (NEVER DO THIS!)
# query = f"SELECT * FROM Donor WHERE national_id = '{national_id}'"
```

---

## 5. Models (Data Access Layer)

### 5.1 Model Methods Summary

| Model | Methods |
|-------|---------|
| **DonorModel** | get_all, get_by_id, get_by_national_id, create, update, delete, get_donation_history, check_eligibility, search, get_eligible_donors |
| **BloodUnitModel** | get_all, get_by_id, get_available_by_blood_group, create, update_status, get_expiring_units, get_expired_units, mark_expired, get_blood_availability |
| **HospitalModel** | get_all, get_by_id, get_by_email, create, update, verify_password, get_request_history, deactivate, activate |
| **BloodRequestModel** | get_all, get_pending, get_by_id, create, approve, reject, fulfill_units, cancel, get_statistics |
| **StaffModel** | get_all, get_by_id, get_by_email, create, update, update_password, verify_password |
| **InventoryModel** | get_all, get_by_blood_group, update_count, increment, decrement, reserve, get_low_stock, sync_with_blood_units |

### 5.2 Example Model Method

```python
@staticmethod
def check_eligibility(donor_id):
    """
    Check if donor is eligible to donate
    Returns tuple (is_eligible, message)
    """
    donor = DonorModel.get_by_id(donor_id)
    
    if not donor:
        return False, "Donor not found"
    
    # Check age (18-65)
    if donor['age'] < 18:
        return False, "Donor must be at least 18 years old"
    if donor['age'] > 65:
        return False, "Donor must be 65 years or younger"
    
    # Check weight (>= 50 kg)
    if donor['weight'] < 50:
        return False, "Donor must weigh at least 50 kg"
    
    # Check last donation (>= 90 days)
    if donor['last_donation_date']:
        days_since = ... # Calculate
        if days_since < 90:
            return False, f"Must wait {90 - days_since} more days"
    
    return True, "Donor is eligible to donate"
```

---

## 6. Routes (Controllers)

### 6.1 Route Blueprint Summary

| Blueprint | URL Prefix | Purpose |
|-----------|------------|---------|
| auth_bp | /auth | Login, logout, registration |
| donor_bp | /donors | Donor CRUD operations |
| blood_unit_bp | /blood-units | Blood unit management |
| hospital_bp | /hospitals | Hospital management |
| blood_request_bp | /requests | Request processing |
| dashboard_bp | /dashboard | Dashboards and reports |

### 6.2 Route Endpoints

#### Authentication Routes (/auth)
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET/POST | /login | User login | Public |
| GET | /logout | User logout | Logged in |
| GET/POST | /register-hospital | Hospital registration | Public |
| GET | /profile | User profile | Logged in |
| GET/POST | /change-password | Change password | Logged in |

#### Donor Routes (/donors)
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | / | List all donors | Staff |
| GET/POST | /create | Register new donor | Staff |
| GET | /<id> | View donor details | Staff |
| GET/POST | /<id>/edit | Edit donor | Staff |
| POST | /<id>/delete | Delete donor | Staff |
| GET | /search | Search donors | Staff |
| GET | /eligible | List eligible donors | Staff |

#### Blood Unit Routes (/blood-units)
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | / | List all blood units | Staff |
| GET | /availability | Blood availability | Public |
| GET/POST | /donate | Record donation | Staff |
| GET | /<id> | View unit details | Staff |
| POST | /<id>/update-status | Update status | Staff |
| GET/POST | /<id>/test | Enter test results | Staff |
| GET | /expiring | Expiring units | Staff |
| GET | /expired | Expired units | Staff |

#### Blood Request Routes (/requests)
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | / | List requests | Staff/Hospital |
| GET | /pending | Pending requests | Staff |
| GET/POST | /create | Create request | Hospital |
| GET | /<id> | View request | Staff/Hospital |
| POST | /<id>/approve | Approve request | Staff |
| POST | /<id>/reject | Reject request | Staff |
| POST | /<id>/fulfill | Issue blood | Staff |
| POST | /<id>/cancel | Cancel request | Staff/Hospital |

#### Dashboard Routes (/dashboard)
| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | / | Main dashboard | Logged in |
| GET | /staff | Staff dashboard | Staff |
| GET | /hospital | Hospital dashboard | Hospital |
| GET | /admin | Admin dashboard | Admin |
| GET | /reports | Reports page | Staff |

---

## 7. Authentication & Authorization

### 7.1 Decorators

```python
@login_required      # Requires any logged-in user
@staff_required      # Requires staff login (not hospital)
@admin_required      # Requires admin role
```

### 7.2 Session Management

```python
# After successful login
session['user_id'] = user['staff_id']
session['user_name'] = f"{user['first_name']} {user['last_name']}"
session['email'] = user['email']
session['role'] = user['role']  # 'Admin' or 'Staff'
session['user_type'] = 'staff'  # or 'hospital'
```

### 7.3 Password Hashing

```python
# Creating hash
password_hash = bcrypt.hashpw(
    password.encode('utf-8'), 
    bcrypt.gensalt()
).decode('utf-8')

# Verifying password
bcrypt.checkpw(
    password.encode('utf-8'), 
    stored_hash.encode('utf-8')
)
```

---

## 8. Key Features Implemented

### 8.1 Donor Registration
- Complete form validation
- Duplicate national ID check
- Automatic blood group assignment
- Eligibility tracking

### 8.2 Blood Donation Entry
- Donor eligibility verification
- Automatic unit number generation
- Blood unit creation
- Donation record creation
- Test report initialization

### 8.3 Blood Availability Check
- Real-time stock by blood group
- Expiry tracking
- Stock status (LOW/MODERATE/SUFFICIENT)
- API endpoint for AJAX

### 8.4 Hospital Blood Request
- Priority levels (Normal/Urgent/Emergency)
- Request workflow (Pending → Approved → Fulfilled)
- Automated status updates
- Unit allocation

### 8.5 Admin Dashboard
- Today's statistics
- Pending requests
- Expiring units
- Low stock alerts
- Recent donations

---

## 9. Security Features

| Feature | Implementation |
|---------|----------------|
| SQL Injection Prevention | Parameterized queries (%s placeholders) |
| Password Security | bcrypt hashing with salt |
| Session Security | Flask secure sessions with secret key |
| Access Control | Role-based decorators |
| Input Validation | Form validation in routes |

---

## 10. Configuration

### Environment Variables (.env file)

```
SECRET_KEY=your-secret-key-here
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=blood_bank_management
```

### Configuration Classes

```python
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'default-key'
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_PORT = int(os.environ.get('DB_PORT') or 3306)
    DB_USER = os.environ.get('DB_USER') or 'root'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or ''
    DB_NAME = os.environ.get('DB_NAME') or 'blood_bank_management'
```

---

## 11. How to Run

### Step 1: Install Dependencies
```bash
cd "Blood Bank"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure Database
1. Run `database/blood_bank_schema.sql` in MySQL
2. Update `app/config.py` with your MySQL credentials

### Step 3: Run the Application
```bash
python run.py
```

### Step 4: Access the Application
- Open browser: http://127.0.0.1:5000
- Login: ahmed.khan@bloodbank.com / password123

---

## ✅ Phase 5 Completion Checklist

- [x] Project folder structure created
- [x] Database connection with pooling
- [x] Parameterized queries (no SQL injection)
- [x] 6 Model classes with CRUD operations
- [x] 6 Route blueprints
- [x] Donor registration route
- [x] Blood donation entry route
- [x] Blood availability check route
- [x] Hospital blood request route
- [x] Admin dashboard route
- [x] Authentication system
- [x] Role-based access control
- [x] Password hashing with bcrypt

---

## 📌 Ready for Phase 6?

Phase 5 (Backend) is complete.

**Next Phase: FRONTEND**
- HTML templates
- CSS styling
- JavaScript for interactivity
- Form validation

---

*Document Version: 1.0*
*Created for: Blood Bank Management System - Database CEP*
