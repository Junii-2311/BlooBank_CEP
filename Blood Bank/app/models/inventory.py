"""
Inventory Model
Handles all database operations related to blood inventory
"""

from app.database import Database


class InventoryModel:
    """Model class for Inventory table operations"""
    
    @staticmethod
    def get_all():
        """Get complete inventory status"""
        query = """
            SELECT 
                i.inventory_id,
                bg.blood_group_id,
                bg.group_name AS blood_group,
                i.total_units,
                i.units_reserved,
                (i.total_units - i.units_reserved) AS available_units,
                i.minimum_threshold,
                i.last_updated,
                CASE 
                    WHEN i.total_units < i.minimum_threshold THEN 'LOW'
                    WHEN i.total_units < i.minimum_threshold * 2 THEN 'MODERATE'
                    ELSE 'SUFFICIENT'
                END AS stock_status,
                bg.can_donate_to,
                bg.can_receive_from
            FROM Inventory i
            JOIN BloodGroup bg ON i.blood_group_id = bg.blood_group_id
            ORDER BY bg.group_name
        """
        return Database.execute_query(query)
    
    @staticmethod
    def get_by_blood_group(blood_group_id):
        """Get inventory for a specific blood group"""
        query = """
            SELECT 
                i.*,
                bg.group_name AS blood_group
            FROM Inventory i
            JOIN BloodGroup bg ON i.blood_group_id = bg.blood_group_id
            WHERE i.blood_group_id = ?
        """
        return Database.execute_query(query, (blood_group_id,), fetch_one=True)
    
    @staticmethod
    def update_count(blood_group_id, total_units, units_reserved=None):
        """Manually update inventory counts"""
        if units_reserved is not None:
            query = """
                UPDATE Inventory SET
                    total_units = ?,
                    units_reserved = ?,
                    last_updated = GETDATE()
                WHERE blood_group_id = ?
            """
            return Database.execute_update(query, (total_units, units_reserved, blood_group_id))
        else:
            query = """
                UPDATE Inventory SET
                    total_units = ?,
                    last_updated = GETDATE()
                WHERE blood_group_id = ?
            """
            return Database.execute_update(query, (total_units, blood_group_id))
    
    @staticmethod
    def increment(blood_group_id, count=1):
        """Increment inventory count"""
        query = """
            UPDATE Inventory SET
                total_units = total_units + ?,
                last_updated = GETDATE()
            WHERE blood_group_id = ?
        """
        return Database.execute_update(query, (count, blood_group_id))
    
    @staticmethod
    def decrement(blood_group_id, count=1):
        """Decrement inventory count"""
        query = """
            UPDATE Inventory SET
                total_units = CASE WHEN total_units - ? < 0 THEN 0 ELSE total_units - ? END,
                last_updated = GETDATE()
            WHERE blood_group_id = ?
        """
        return Database.execute_update(query, (count, count, blood_group_id))
    
    @staticmethod
    def reserve(blood_group_id, count=1):
        """Reserve units from inventory"""
        query = """
            UPDATE Inventory SET
                units_reserved = units_reserved + ?,
                last_updated = GETDATE()
            WHERE blood_group_id = ?
              AND units_reserved + ? <= total_units
        """
        return Database.execute_update(query, (count, blood_group_id, count))
    
    @staticmethod
    def release_reservation(blood_group_id, count=1):
        """Release reserved units"""
        query = """
            UPDATE Inventory SET
                units_reserved = CASE WHEN units_reserved - ? < 0 THEN 0 ELSE units_reserved - ? END,
                last_updated = GETDATE()
            WHERE blood_group_id = ?
        """
        return Database.execute_update(query, (count, count, blood_group_id))
    
    @staticmethod
    def get_low_stock():
        """Get blood groups with low stock"""
        query = """
            SELECT 
                bg.group_name AS blood_group,
                i.total_units,
                i.minimum_threshold,
                (i.minimum_threshold - i.total_units) AS units_needed
            FROM Inventory i
            JOIN BloodGroup bg ON i.blood_group_id = bg.blood_group_id
            WHERE i.total_units < i.minimum_threshold
            ORDER BY (i.minimum_threshold - i.total_units) DESC
        """
        return Database.execute_query(query)
    
    @staticmethod
    def update_threshold(blood_group_id, new_threshold):
        """Update minimum threshold for a blood group"""
        query = """
            UPDATE Inventory SET
                minimum_threshold = ?,
                last_updated = GETDATE()
            WHERE blood_group_id = ?
        """
        return Database.execute_update(query, (new_threshold, blood_group_id))
    
    @staticmethod
    def sync_with_blood_units():
        """
        Synchronize inventory counts with actual blood unit counts
        Useful for fixing any discrepancies
        """
        query = """
            UPDATE i
            SET i.total_units = (
                SELECT COUNT(*) 
                FROM BloodUnit bu 
                WHERE bu.blood_group_id = i.blood_group_id 
                  AND bu.status = 'Available'
                  AND bu.expiry_date > CAST(GETDATE() AS DATE)
            ),
            i.units_reserved = (
                SELECT COUNT(*) 
                FROM BloodUnit bu 
                WHERE bu.blood_group_id = i.blood_group_id 
                  AND bu.status = 'Reserved'
            ),
            i.last_updated = GETDATE()
            FROM Inventory i
        """
        return Database.execute_update(query)
    
    @staticmethod
    def get_summary():
        """Get inventory summary for dashboard"""
        query = """
            SELECT 
                SUM(total_units) AS total_available,
                SUM(units_reserved) AS total_reserved,
                SUM(CASE WHEN total_units < minimum_threshold THEN 1 ELSE 0 END) AS low_stock_groups,
                (SELECT COUNT(*) FROM BloodUnit 
                 WHERE status = 'Available' 
                   AND expiry_date BETWEEN CAST(GETDATE() AS DATE) AND DATEADD(DAY, 7, CAST(GETDATE() AS DATE))) AS expiring_soon
            FROM Inventory
        """
        return Database.execute_query(query, fetch_one=True)
