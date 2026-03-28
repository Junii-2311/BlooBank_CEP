"""
Hospital Model
Handles all database operations related to hospitals
"""

from app.database import Database
import bcrypt


class HospitalModel:
    """Model class for Hospital table operations"""
    
    @staticmethod
    def get_all():
        """Get all hospitals"""
        query = """
            SELECT 
                h.hospital_id,
                h.hospital_name,
                h.license_number,
                h.address,
                h.city,
                h.phone,
                h.email,
                h.contact_person,
                h.is_active,
                h.registration_date,
                (SELECT COUNT(*) FROM BloodRequest WHERE hospital_id = h.hospital_id) AS total_requests
            FROM Hospital h
            ORDER BY h.hospital_name
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_by_id(hospital_id):
        """Get a single hospital by ID"""
        query = """
            SELECT 
                h.*,
                (SELECT COUNT(*) FROM BloodRequest WHERE hospital_id = h.hospital_id) AS total_requests,
                (SELECT COUNT(*) FROM BloodRequest 
                 WHERE hospital_id = h.hospital_id AND status = 'Fulfilled') AS fulfilled_requests
            FROM Hospital h
            WHERE h.hospital_id = ?
        """
        return Database.execute_query(query, (hospital_id,), fetch_one=True)
    
    @staticmethod
    def get_by_email(email):
        """Get hospital by email (for login)"""
        query = "SELECT * FROM Hospital WHERE email = ? AND is_active = 1"
        return Database.execute_query(query, (email,), fetch_one=True)
    
    @staticmethod
    def create(data):
        """
        Create a new hospital
        
        Args:
            data: Dictionary with hospital information
            
        Returns:
            Newly created hospital ID
        """
        # Hash password
        password_hash = bcrypt.hashpw(
            data['password'].encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        query = """
            INSERT INTO Hospital (
                hospital_name, license_number, address, city,
                phone, email, contact_person, password_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            data['hospital_name'],
            data['license_number'],
            data['address'],
            data['city'],
            data['phone'],
            data['email'],
            data['contact_person'],
            password_hash
        )
        return Database.execute_insert(query, params)
    
    @staticmethod
    def update(hospital_id, data):
        """Update hospital information"""
        query = """
            UPDATE Hospital SET
                hospital_name = ?,
                address = ?,
                city = ?,
                phone = ?,
                contact_person = ?,
                is_active = ?
            WHERE hospital_id = ?
        """
        params = (
            data['hospital_name'],
            data['address'],
            data['city'],
            data['phone'],
            data['contact_person'],
            1 if data.get('is_active', True) else 0,
            hospital_id
        )
        return Database.execute_update(query, params)
    
    @staticmethod
    def verify_password(email, password):
        """Verify hospital login credentials"""
        hospital = HospitalModel.get_by_email(email)
        if hospital and bcrypt.checkpw(
            password.encode('utf-8'), 
            hospital['password_hash'].encode('utf-8')
        ):
            return hospital
        return None
    
    @staticmethod
    def update_password(hospital_id, new_password):
        """Update hospital password"""
        password_hash = bcrypt.hashpw(
            new_password.encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        query = "UPDATE Hospital SET password_hash = ? WHERE hospital_id = ?"
        return Database.execute_update(query, (password_hash, hospital_id))
    
    @staticmethod
    def get_request_history(hospital_id):
        """Get all blood requests made by a hospital"""
        query = """
            SELECT 
                br.request_id,
                bg.group_name AS blood_group,
                br.units_requested,
                br.units_fulfilled,
                br.priority,
                br.patient_name,
                br.request_date,
                br.required_by_date,
                br.status,
                CONCAT(s.first_name, ' ', s.last_name) AS processed_by
            FROM BloodRequest br
            JOIN BloodGroup bg ON br.blood_group_id = bg.blood_group_id
            LEFT JOIN Staff s ON br.processed_by = s.staff_id
            WHERE br.hospital_id = ?
            ORDER BY br.request_date DESC
        """
        return Database.execute_query(query, (hospital_id,))
    
    @staticmethod
    def deactivate(hospital_id):
        """Deactivate a hospital account"""
        query = "UPDATE Hospital SET is_active = 0 WHERE hospital_id = ?"
        return Database.execute_update(query, (hospital_id,))
    
    @staticmethod
    def activate(hospital_id):
        """Activate a hospital account"""
        query = "UPDATE Hospital SET is_active = 1 WHERE hospital_id = ?"
        return Database.execute_update(query, (hospital_id,))
