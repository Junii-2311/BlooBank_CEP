"""
Donor Model
Handles all database operations related to donors
Uses parameterized queries to prevent SQL injection
"""

from app.database import Database


class DonorModel:
    """Model class for Donor table operations"""
    
    @staticmethod
    def get_all():
        """Get all donors with their blood group names"""
        query = """
            SELECT 
                d.donor_id,
                d.national_id,
                d.first_name,
                d.last_name,
                CONCAT(d.first_name, ' ', d.last_name) AS full_name,
                d.date_of_birth,
                DATEDIFF(YEAR, d.date_of_birth, GETDATE()) AS age,
                d.gender,
                bg.group_name AS blood_group,
                d.blood_group_id,
                d.phone,
                d.email,
                d.address,
                d.city,
                d.weight,
                d.registration_date,
                d.is_eligible,
                d.last_donation_date
            FROM Donor d
            JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
            ORDER BY d.registration_date DESC
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_by_id(donor_id):
        """Get a single donor by ID"""
        query = """
            SELECT 
                d.*,
                bg.group_name AS blood_group,
                DATEDIFF(YEAR, d.date_of_birth, GETDATE()) AS age,
                (SELECT COUNT(*) FROM DonationRecord WHERE donor_id = d.donor_id) AS total_donations
            FROM Donor d
            JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
            WHERE d.donor_id = ?
        """
        return Database.execute_query(query, (donor_id,), fetch_one=True)
    
    @staticmethod
    def get_by_national_id(national_id):
        """Get donor by national ID"""
        query = "SELECT * FROM Donor WHERE national_id = ?"
        return Database.execute_query(query, (national_id,), fetch_one=True)
    
    @staticmethod
    def create(data):
        """
        Create a new donor
        
        Args:
            data: Dictionary containing donor information
            
        Returns:
            Newly created donor ID
        """
        query = """
            INSERT INTO Donor (
                national_id, first_name, last_name, date_of_birth,
                gender, blood_group_id, phone, email, address, city, weight
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            data['national_id'],
            data['first_name'],
            data['last_name'],
            data['date_of_birth'],
            data['gender'],
            data['blood_group_id'],
            data['phone'],
            data.get('email'),  # Optional
            data['address'],
            data['city'],
            data['weight']
        )
        return Database.execute_insert(query, params)
    
    @staticmethod
    def update(donor_id, data):
        """Update donor information"""
        query = """
            UPDATE Donor SET
                national_id = ?,
                first_name = ?,
                last_name = ?,
                date_of_birth = ?,
                gender = ?,
                blood_group_id = ?,
                phone = ?,
                email = ?,
                address = ?,
                city = ?,
                weight = ?,
                is_eligible = ?
            WHERE donor_id = ?
        """
        params = (
            data['national_id'],
            data['first_name'],
            data['last_name'],
            data['date_of_birth'],
            data['gender'],
            data['blood_group_id'],
            data['phone'],
            data.get('email'),
            data['address'],
            data['city'],
            data['weight'],
            1 if data.get('is_eligible', True) else 0,
            donor_id
        )
        return Database.execute_update(query, params)
    
    @staticmethod
    def delete(donor_id):
        """Delete a donor (only if no donations)"""
        query = "DELETE FROM Donor WHERE donor_id = ?"
        return Database.execute_update(query, (donor_id,))
    
    @staticmethod
    def get_donation_history(donor_id):
        """Get complete donation history for a donor"""
        query = """
            SELECT 
                dr.donation_id,
                dr.donation_date,
                dr.donation_time,
                dr.donation_type,
                bu.unit_number,
                bu.status AS unit_status,
                tr.overall_result AS test_result,
                CONCAT(s.first_name, ' ', s.last_name) AS collected_by
            FROM DonationRecord dr
            JOIN BloodUnit bu ON dr.unit_id = bu.unit_id
            JOIN Staff s ON dr.collected_by = s.staff_id
            LEFT JOIN TestReport tr ON bu.unit_id = tr.unit_id
            WHERE dr.donor_id = ?
            ORDER BY dr.donation_date DESC
        """
        return Database.execute_query(query, (donor_id,))
    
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
            query = """
                SELECT DATEDIFF(DAY, ?, CAST(GETDATE() AS DATE)) AS days_since
            """
            result = Database.execute_query(
                query, 
                (donor['last_donation_date'],), 
                fetch_one=True
            )
            days_since = result['days_since']
            if days_since < 90:
                return False, f"Must wait {90 - days_since} more days since last donation"
        
        return True, "Donor is eligible to donate"
    
    @staticmethod
    def search(search_term):
        """Search donors by name, national ID, or phone"""
        query = """
            SELECT 
                d.*,
                bg.group_name AS blood_group
            FROM Donor d
            JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
            WHERE d.national_id LIKE ?
               OR d.first_name LIKE ?
               OR d.last_name LIKE ?
               OR d.phone LIKE ?
            ORDER BY d.first_name
        """
        search_pattern = f"%{search_term}%"
        params = (search_pattern, search_pattern, search_pattern, search_pattern)
        return Database.execute_query(query, params)
    
    @staticmethod
    def get_eligible_donors():
        """Get all currently eligible donors"""
        query = """
            SELECT 
                d.*,
                bg.group_name AS blood_group,
                DATEDIFF(YEAR, d.date_of_birth, GETDATE()) AS age,
                CONCAT(d.first_name, ' ', d.last_name) AS full_name,
                CASE 
                    WHEN d.last_donation_date IS NOT NULL 
                    THEN DATEDIFF(DAY, d.last_donation_date, CAST(GETDATE() AS DATE))
                    ELSE NULL 
                END AS days_since_donation
            FROM Donor d
            JOIN BloodGroup bg ON d.blood_group_id = bg.blood_group_id
            WHERE d.is_eligible = 1
              AND DATEDIFF(YEAR, d.date_of_birth, GETDATE()) BETWEEN 18 AND 65
              AND d.weight >= 50
              AND (d.last_donation_date IS NULL 
                   OR DATEDIFF(DAY, d.last_donation_date, CAST(GETDATE() AS DATE)) >= 90)
            ORDER BY d.last_donation_date ASC
        """
        return Database.execute_query(query)
