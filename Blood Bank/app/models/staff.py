"""
Staff Model
Handles all database operations related to staff/admin users
"""

from app.database import Database
import bcrypt


class StaffModel:
    """Model class for Staff table operations"""
    
    @staticmethod
    def get_all():
        """Get all staff members"""
        query = """
            SELECT 
                staff_id,
                employee_code,
                first_name,
                last_name,
                CONCAT(first_name, ' ', last_name) AS full_name,
                email,
                phone,
                role,
                hire_date,
                is_active,
                last_login
            FROM Staff
            ORDER BY role DESC, first_name
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_by_id(staff_id):
        """Get a single staff member by ID"""
        query = """
            SELECT 
                staff_id,
                employee_code,
                first_name,
                last_name,
                email,
                phone,
                role,
                hire_date,
                is_active,
                last_login
            FROM Staff
            WHERE staff_id = ?
        """
        return Database.execute_query(query, (staff_id,), fetch_one=True)
    
    @staticmethod
    def get_by_email(email):
        """Get staff by email (for login)"""
        query = "SELECT * FROM Staff WHERE email = ? AND is_active = 1"
        return Database.execute_query(query, (email,), fetch_one=True)
    
    @staticmethod
    def create(data):
        """
        Create a new staff member
        
        Args:
            data: Dictionary with staff information
            
        Returns:
            Newly created staff ID
        """
        # Hash password
        password_hash = bcrypt.hashpw(
            data['password'].encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        query = """
            INSERT INTO Staff (
                employee_code, first_name, last_name, email,
                phone, role, password_hash, hire_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            data['employee_code'],
            data['first_name'],
            data['last_name'],
            data['email'],
            data['phone'],
            data.get('role', 'Staff'),
            password_hash,
            data['hire_date']
        )
        return Database.execute_insert(query, params)
    
    @staticmethod
    def update(staff_id, data):
        """Update staff information"""
        query = """
            UPDATE Staff SET
                first_name = ?,
                last_name = ?,
                phone = ?,
                role = ?,
                is_active = ?
            WHERE staff_id = ?
        """
        params = (
            data['first_name'],
            data['last_name'],
            data['phone'],
            data.get('role', 'Staff'),
            1 if data.get('is_active', True) else 0,
            staff_id
        )
        return Database.execute_update(query, params)
    
    @staticmethod
    def update_password(staff_id, new_password):
        """Update staff password"""
        password_hash = bcrypt.hashpw(
            new_password.encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        query = "UPDATE Staff SET password_hash = ? WHERE staff_id = ?"
        return Database.execute_update(query, (password_hash, staff_id))
    
    @staticmethod
    def verify_password(email, password):
        """
        Verify staff login credentials
        
        Returns:
            Staff record if credentials are valid, None otherwise
        """
        staff = StaffModel.get_by_email(email)
        if staff and bcrypt.checkpw(
            password.encode('utf-8'), 
            staff['password_hash'].encode('utf-8')
        ):
            # Update last login
            StaffModel.update_last_login(staff['staff_id'])
            return staff
        return None
    
    @staticmethod
    def update_last_login(staff_id):
        """Update last login timestamp"""
        query = "UPDATE Staff SET last_login = GETDATE() WHERE staff_id = ?"
        return Database.execute_update(query, (staff_id,))
    
    @staticmethod
    def deactivate(staff_id):
        """Deactivate a staff account"""
        query = "UPDATE Staff SET is_active = 0 WHERE staff_id = ?"
        return Database.execute_update(query, (staff_id,))
    
    @staticmethod
    def get_active_staff():
        """Get all active staff members (for dropdowns)"""
        query = """
            SELECT staff_id, CONCAT(first_name, ' ', last_name) AS full_name
            FROM Staff
            WHERE is_active = 1
            ORDER BY first_name
        """
        return Database.execute_query(query)
