# Blood Bank Management System - Backend

## Project Structure
```
Blood Bank/
├── app/
│   ├── __init__.py          # Flask app initialization
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   ├── models/              # Database models (queries)
│   │   ├── __init__.py
│   │   ├── donor.py
│   │   ├── blood_unit.py
│   │   ├── hospital.py
│   │   ├── blood_request.py
│   │   ├── staff.py
│   │   └── inventory.py
│   ├── routes/              # Flask route handlers
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── donor.py
│   │   ├── blood_unit.py
│   │   ├── hospital.py
│   │   ├── blood_request.py
│   │   └── dashboard.py
│   ├── templates/           # HTML templates
│   └── static/              # CSS, JS, images
├── database/
│   └── blood_bank_schema.sql
├── docs/
├── requirements.txt
└── run.py                   # Application entry point
```

## Setup Instructions

1. Install Python 3.8+
2. Create virtual environment: `python -m venv venv`
3. Activate: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Configure database in `app/config.py`
6. Run: `python run.py`
