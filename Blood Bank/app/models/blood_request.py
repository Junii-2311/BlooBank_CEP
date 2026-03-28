"""
Blood Request Model
Handles all database operations related to blood requests from hospitals
"""

from app.database import Database


class BloodRequestModel:
    """Model class for BloodRequest table operations"""
    
    @staticmethod
    def get_all():
        """Get all blood requests with related information"""
        query = """
            SELECT 
                br.request_id,
                h.hospital_name,
                h.city AS hospital_city,
                bg.group_name AS blood_group,
                br.units_requested,
                br.units_fulfilled,
                br.priority,
                br.patient_name,
                br.patient_condition,
                br.request_date,
                br.required_by_date,
                DATEDIFF(DAY, CAST(GETDATE() AS DATE), br.required_by_date) AS days_remaining,
                br.status,
                CONCAT(s.first_name, ' ', s.last_name) AS processed_by,
                br.processed_date,
                br.remarks
            FROM BloodRequest br
            JOIN Hospital h ON br.hospital_id = h.hospital_id
            JOIN BloodGroup bg ON br.blood_group_id = bg.blood_group_id
            LEFT JOIN Staff s ON br.processed_by = s.staff_id
            ORDER BY 
                CASE br.priority 
                    WHEN 'Emergency' THEN 1 
                    WHEN 'Urgent' THEN 2 
                    ELSE 3 
                END,
                br.request_date DESC
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_pending():
        """Get all pending blood requests"""
        query = """
            SELECT 
                br.request_id,
                h.hospital_name,
                bg.group_name AS blood_group,
                br.blood_group_id,
                br.units_requested,
                br.priority,
                br.patient_name,
                br.request_date,
                br.required_by_date,
                DATEDIFF(DAY, CAST(GETDATE() AS DATE), br.required_by_date) AS days_remaining,
                (SELECT COUNT(*) FROM BloodUnit 
                 WHERE blood_group_id = br.blood_group_id 
                   AND status = 'Available') AS available_units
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
                br.required_by_date
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_by_id(request_id):
        """Get a single blood request by ID"""
        query = """
            SELECT 
                br.*,
                h.hospital_name,
                h.phone AS hospital_phone,
                h.contact_person,
                bg.group_name AS blood_group,
                DATEDIFF(DAY, CAST(GETDATE() AS DATE), br.required_by_date) AS days_remaining
            FROM BloodRequest br
            JOIN Hospital h ON br.hospital_id = h.hospital_id
            JOIN BloodGroup bg ON br.blood_group_id = bg.blood_group_id
            WHERE br.request_id = ?
        """
        return Database.execute_query(query, (request_id,), fetch_one=True)
    
    @staticmethod
    def create(data):
        """
        Create a new blood request
        
        Args:
            data: Dictionary with request information
            
        Returns:
            Newly created request ID
        """
        query = """
            INSERT INTO BloodRequest (
                hospital_id, blood_group_id, units_requested,
                priority, patient_name, patient_condition, required_by_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            data['hospital_id'],
            data['blood_group_id'],
            data['units_requested'],
            data.get('priority', 'Normal'),
            data['patient_name'],
            data.get('patient_condition'),
            data['required_by_date']
        )
        return Database.execute_insert(query, params)
    
    @staticmethod
    def approve(request_id, staff_id, remarks=None):
        """Approve a blood request"""
        query = """
            UPDATE BloodRequest SET
                status = 'Approved',
                processed_by = ?,
                processed_date = GETDATE(),
                remarks = ?
            WHERE request_id = ? AND status = 'Pending'
        """
        return Database.execute_update(query, (staff_id, remarks, request_id))
    
    @staticmethod
    def reject(request_id, staff_id, remarks=None):
        """Reject a blood request"""
        query = """
            UPDATE BloodRequest SET
                status = 'Rejected',
                processed_by = ?,
                processed_date = GETDATE(),
                remarks = ?
            WHERE request_id = ? AND status = 'Pending'
        """
        return Database.execute_update(query, (staff_id, remarks, request_id))
    
    @staticmethod
    def fulfill_units(request_id, units_fulfilled):
        """Update fulfilled units count"""
        query = """
            UPDATE BloodRequest SET
                units_fulfilled = units_fulfilled + ?,
                status = CASE 
                    WHEN units_fulfilled + ? >= units_requested THEN 'Fulfilled'
                    ELSE 'Partial'
                END
            WHERE request_id = ?
        """
        return Database.execute_update(query, (units_fulfilled, units_fulfilled, request_id))
    
    @staticmethod
    def cancel(request_id):
        """Cancel a blood request"""
        query = """
            UPDATE BloodRequest SET status = 'Cancelled'
            WHERE request_id = ? AND status IN ('Pending', 'Approved', 'Partial')
        """
        return Database.execute_update(query, (request_id,))
    
    @staticmethod
    def get_by_hospital(hospital_id):
        """Get all requests for a specific hospital"""
        query = """
            SELECT 
                br.*,
                bg.group_name AS blood_group,
                CONCAT(s.first_name, ' ', s.last_name) AS processed_by_name
            FROM BloodRequest br
            JOIN BloodGroup bg ON br.blood_group_id = bg.blood_group_id
            LEFT JOIN Staff s ON br.processed_by = s.staff_id
            WHERE br.hospital_id = ?
            ORDER BY br.request_date DESC
        """
        return Database.execute_query(query, (hospital_id,))
    
    @staticmethod
    def get_statistics():
        """Get request statistics for dashboard"""
        query = """
            SELECT 
                COUNT(*) AS total_requests,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                SUM(CASE WHEN status = 'Approved' THEN 1 ELSE 0 END) AS approved,
                SUM(CASE WHEN status = 'Fulfilled' THEN 1 ELSE 0 END) AS fulfilled,
                SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected,
                SUM(CASE WHEN priority = 'Emergency' AND status = 'Pending' THEN 1 ELSE 0 END) AS emergency_pending
            FROM BloodRequest
        """
        return Database.execute_query(query, fetch_one=True)
