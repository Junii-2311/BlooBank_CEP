# 🩸 BlooBank - Blood Bank Management System

A full-stack **Blood Bank Management System** built with **Flask** (Python) and **Microsoft SQL Server**. This system allows staff to manage donors, blood units, hospitals, blood requests, inventory, and more through a clean web interface.

---

## ✨ Features

- **Staff Authentication** — Login system with password hashing (bcrypt)
- **Donor Management** — Register, view, edit, and manage blood donors
- **Blood Unit Tracking** — Track blood units from donation to usage
- **Hospital Management** — Manage partner hospitals
- **Blood Request Processing** — Handle and fulfill blood requests from hospitals
- **Inventory Management** — Real-time blood inventory tracking by blood type
- **Dashboard** — Visual overview of system statistics

---

## 🛠️ Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python 3.8+, Flask 3.0              |
| Database   | Microsoft SQL Server (via pyodbc)    |
| Frontend   | HTML, CSS, JavaScript (Jinja2 templates) |
| Auth       | bcrypt for password hashing          |

---

## 📁 Project Structure

```
BlooBank_CEP/
├── Blood Bank/                  # Main Flask application
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── config.py            # Configuration settings
│   │   ├── database.py          # Database connection (pyodbc)
│   │   ├── models/              # SQL query models
│   │   │   ├── donor.py
│   │   │   ├── blood_unit.py
│   │   │   ├── hospital.py
│   │   │   ├── blood_request.py
│   │   │   ├── staff.py
│   │   │   └── inventory.py
│   │   ├── routes/              # Flask route handlers
│   │   │   ├── auth.py
│   │   │   ├── donor.py
│   │   │   ├── blood_unit.py
│   │   │   ├── hospital.py
│   │   │   ├── blood_request.py
│   │   │   └── dashboard.py
│   │   ├── templates/           # HTML templates (Jinja2)
│   │   └── static/              # CSS, JS, images
│   ├── database/
│   │   └── blood_bank_schema.sql  # Full database schema
│   ├── requirements.txt         # Python dependencies
│   └── run.py                   # Application entry point
│
└── ssms-quries/
    └── SQLQuery1.sql            # Additional SQL queries
```

---

## 🚀 How to Run the Project

### Prerequisites

Make sure you have the following installed on your computer:

1. **Python 3.8 or higher** — [Download Python](https://www.python.org/downloads/)
2. **Microsoft SQL Server** — [Download SQL Server Express](https://www.microsoft.com/en-us/sql-server/sql-server-downloads)
3. **SQL Server Management Studio (SSMS)** — [Download SSMS](https://learn.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms)
4. **ODBC Driver 18 for SQL Server** — [Download ODBC Driver](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
5. **Git** — [Download Git](https://git-scm.com/downloads)

---

### Step 1: Set Up the Database

1. Open **SQL Server Management Studio (SSMS)**
2. Connect to your SQL Server instance (e.g., `YOURPC\SQLEXPRESS`)
3. Open the file `Blood Bank/database/blood_bank_schema.sql`
4. Run the script — this will create the `blood_bank_management` database and all required tables

---

### Step 2: Update Database Config

Open `Blood Bank/app/config.py` and update these values to match your SQL Server setup:

```python
DB_SERVER = r'YOUR_PC_NAME\SQLEXPRESS'   # Your SQL Server instance name
DB_NAME = 'blood_bank_management'         # Database name (keep as is)
DB_DRIVER = 'ODBC Driver 18 for SQL Server'
```

> **Tip:** To find your SQL Server instance name, open SSMS and check the "Server name" field when connecting.

---

### Step 3: Set Up Python Environment

Open a terminal (Command Prompt or PowerShell) and run:

```bash
# Navigate to the Blood Bank folder
cd "Blood Bank"

# Create a virtual environment
python -m venv venv

# Activate the virtual environment (Windows)
venv\Scripts\activate

# Install all required packages
pip install -r requirements.txt
```

---

### Step 4: Run the Application

```bash
# Make sure you are in the "Blood Bank" folder and venv is activated
python run.py
```

The app will start and you will see:
```
 * Running on http://127.0.0.1:5000
```

Open your browser and go to **http://127.0.0.1:5000** to use the application.

---

## 📌 Important Notes

- The app uses **Windows Authentication** to connect to SQL Server, so no database username/password is needed
- Make sure SQL Server is running before starting the app
- The default port is **5000** — make sure it is not in use by another app
- To stop the server, press `Ctrl + C` in the terminal

---

## 👥 Contributors

- Junaid — Developer

---

## 📄 License

This project is for educational purposes (University CEP Project).
