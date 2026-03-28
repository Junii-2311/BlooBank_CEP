"""
Blood Unit Model
Handles all database operations related to blood units
"""

from app.database import Database


class BloodUnitModel:
    """Model class for BloodUnit table operations"""
    
    @staticmethod
    def get_all():
        """Get all blood units with related information"""
        query = """
            SELECT 
                bu.unit_id,
                bu.unit_number,
                CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
                bg.group_name AS blood_group,
                bu.collection_date,
                bu.expiry_date,
                DATEDIFF(DAY, CAST(GETDATE() AS DATE), bu.expiry_date) AS days_to_expiry,
                bu.volume_ml,
                bu.status,
                bu.storage_location,
                CONCAT(s.first_name, ' ', s.last_name) AS collected_by
            FROM BloodUnit bu
            JOIN Donor d ON bu.donor_id = d.donor_id
            JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
            JOIN Staff s ON bu.collected_by = s.staff_id
            ORDER BY bu.collection_date DESC
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_by_id(unit_id):
        """Get a single blood unit by ID"""
        query = """
            SELECT 
                bu.*,
                CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
                bg.group_name AS blood_group,
                tr.overall_result AS test_result,
                DATEDIFF(DAY, CAST(GETDATE() AS DATE), bu.expiry_date) AS days_to_expiry
            FROM BloodUnit bu
            JOIN Donor d ON bu.donor_id = d.donor_id
            JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
            LEFT JOIN TestReport tr ON bu.unit_id = tr.unit_id
            WHERE bu.unit_id = ?
        """
        return Database.execute_query(query, (unit_id,), fetch_one=True)
    
    @staticmethod
    def get_available_by_blood_group(blood_group_id=None):
        """
        Get available blood units, optionally filtered by blood group
        """
        if blood_group_id:
            query = """
                SELECT 
                    bu.*,
                    bg.group_name AS blood_group,
                    DATEDIFF(DAY, CAST(GETDATE() AS DATE), bu.expiry_date) AS days_to_expiry
                FROM BloodUnit bu
                JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
                WHERE bu.status = 'Available'
                  AND bu.blood_group_id = ?
                  AND bu.expiry_date > CAST(GETDATE() AS DATE)
                ORDER BY bu.expiry_date ASC
            """
            return Database.execute_query(query, (blood_group_id,))
        else:
            query = """
                SELECT 
                    bu.*,
                    bg.group_name AS blood_group,
                    DATEDIFF(DAY, CAST(GETDATE() AS DATE), bu.expiry_date) AS days_to_expiry
                FROM BloodUnit bu
                JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
                WHERE bu.status = 'Available'
                  AND bu.expiry_date > CAST(GETDATE() AS DATE)
                ORDER BY bu.expiry_date ASC
            """
            return Database.execute_query(query)
    
    @staticmethod
    def create(data):
        """
        Create a new blood unit entry
        
        Args:
            data: Dictionary with unit information
            
        Returns:
            Newly created unit ID
        """
        # Generate unit number
        query_count = "SELECT COUNT(*) AS count FROM BloodUnit WHERE YEAR(collection_date) = YEAR(GETDATE())"
        result = Database.execute_query(query_count, fetch_one=True)
        unit_number = f"BU-{data['collection_date'][:4]}-{str(result['count'] + 1).zfill(4)}"
        
        query = """
            INSERT INTO BloodUnit (
                unit_number, donor_id, blood_group_id, collection_date,
                expiry_date, volume_ml, status, collected_by, storage_location
            ) VALUES (?, ?, ?, ?, DATEADD(DAY, 42, ?), ?, ?, ?, ?)
        """
        params = (
            unit_number,
            data['donor_id'],
            data['blood_group_id'],
            data['collection_date'],
            data['collection_date'],  # For expiry calculation
            data.get('volume_ml', 450),
            'Collected',
            data['collected_by'],
            data.get('storage_location')
        )
        return Database.execute_insert(query, params)
    
    @staticmethod
    def update_status(unit_id, new_status):
        """Update blood unit status"""
        valid_statuses = ['Collected', 'Testing', 'Available', 'Reserved', 'Issued', 'Expired', 'Rejected']
        if new_status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")
        
        query = "UPDATE BloodUnit SET status = ? WHERE unit_id = ?"
        return Database.execute_update(query, (new_status, unit_id))
    
    @staticmethod
    def get_expiring_units(days=7):
        """Get blood units expiring within specified days"""
        query = """
            SELECT 
                bu.unit_id,
                bu.unit_number,
                bg.group_name AS blood_group,
                bu.collection_date,
                bu.expiry_date,
                DATEDIFF(DAY, CAST(GETDATE() AS DATE), bu.expiry_date) AS days_to_expiry,
                bu.storage_location
            FROM BloodUnit bu
            JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
            WHERE bu.status = 'Available'
              AND bu.expiry_date BETWEEN CAST(GETDATE() AS DATE) AND DATEADD(DAY, ?, CAST(GETDATE() AS DATE))
            ORDER BY bu.expiry_date
        """
        return Database.execute_query(query, (days,))
    
    @staticmethod
    def get_expired_units():
        """Get all expired blood units"""
        query = """
            SELECT 
                bu.*,
                bg.group_name AS blood_group,
                CONCAT(d.first_name, ' ', d.last_name) AS donor_name
            FROM BloodUnit bu
            JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
            JOIN Donor d ON bu.donor_id = d.donor_id
            WHERE bu.status = 'Expired'
               OR (bu.expiry_date < CAST(GETDATE() AS DATE) AND bu.status NOT IN ('Issued', 'Rejected'))
            ORDER BY bu.expiry_date DESC
        """
        return Database.execute_query(query)
    
    @staticmethod
    def mark_expired():
        """Mark all expired blood units (should be run daily)"""
        query = """
            UPDATE BloodUnit 
            SET status = 'Expired'
            WHERE expiry_date < CAST(GETDATE() AS DATE) 
              AND status IN ('Available', 'Testing', 'Collected')
        """
        return Database.execute_update(query)
    
    @staticmethod
    def get_blood_availability():
        """Get blood availability summary by blood group"""
        query = """
            SELECT 
                bg.blood_group_id,
                bg.group_name AS blood_group,
                COUNT(CASE WHEN bu.status = 'Available' THEN 1 END) AS available_units,
                COUNT(CASE WHEN bu.status = 'Reserved' THEN 1 END) AS reserved_units,
                i.minimum_threshold,
                CASE 
                    WHEN COUNT(CASE WHEN bu.status = 'Available' THEN 1 END) < i.minimum_threshold THEN 'LOW'
                    WHEN COUNT(CASE WHEN bu.status = 'Available' THEN 1 END) < i.minimum_threshold * 2 THEN 'MODERATE'
                    ELSE 'SUFFICIENT'
                END AS stock_status
            FROM BloodGroup bg
            LEFT JOIN BloodUnit bu ON bg.blood_group_id = bu.blood_group_id 
                AND bu.expiry_date > CAST(GETDATE() AS DATE)
            LEFT JOIN Inventory i ON bg.blood_group_id = i.blood_group_id
            GROUP BY bg.blood_group_id, bg.group_name, i.minimum_threshold
            ORDER BY bg.group_name
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_all_blood_groups():
        """Get all blood groups for dropdown"""
        query = "SELECT blood_group_id, group_name FROM BloodGroup ORDER BY group_name"
        return Database.execute_query(query)
