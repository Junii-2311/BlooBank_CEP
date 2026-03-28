"""
Database Connection Module
Handles SQL Server database connections using pyodbc
Uses parameterized queries to prevent SQL injection
"""

import pyodbc
from flask import g


class Database:
    """Database connection handler for SQL Server"""
    
    _connection_string = None
    
    @classmethod
    def initialize_pool(cls, config):
        """
        Initialize the connection string
        Called once when the application starts
        """
        try:
            cls._connection_string = (
                f"DRIVER={{{config.DB_DRIVER}}};"
                f"SERVER={config.DB_SERVER};"
                f"DATABASE={config.DB_NAME};"
                f"Trusted_Connection={config.DB_TRUSTED_CONNECTION};"
                f"TrustServerCertificate=yes;"
            )
            # Test connection
            conn = pyodbc.connect(cls._connection_string, timeout=5)
            conn.close()
            print("✅ Database connection initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Error initializing database connection: {e}")
            cls._connection_string = None
            return False
    
    @classmethod
    def get_connection(cls):
        """Get a new connection"""
        try:
            if cls._connection_string is None:
                raise Exception("Database connection not initialized")
            return pyodbc.connect(cls._connection_string)
        except Exception as e:
            print(f"❌ Error getting connection: {e}")
            raise
    
    @classmethod
    def _row_to_dict(cls, cursor, row):
        """Convert a pyodbc Row to a dictionary"""
        if row is None:
            return None
        columns = [column[0] for column in cursor.description]
        return dict(zip(columns, row))
    
    @classmethod
    def _rows_to_dicts(cls, cursor, rows):
        """Convert pyodbc Rows to list of dictionaries"""
        if not rows:
            return []
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    
    @classmethod
    def execute_query(cls, query, params=None, fetch_one=False, fetch_all=True):
        """
        Execute a SELECT query with parameterized values
        
        Args:
            query: SQL query string with ? placeholders
            params: Tuple of parameters to substitute
            fetch_one: If True, return only first row
            fetch_all: If True, return all rows
            
        Returns:
            Query results as list of dictionaries
        """
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            # Execute with parameterized query (prevents SQL injection)
            cursor.execute(query, params or ())
            
            if fetch_one:
                row = cursor.fetchone()
                result = cls._row_to_dict(cursor, row)
            elif fetch_all:
                rows = cursor.fetchall()
                result = cls._rows_to_dicts(cursor, rows)
            else:
                result = None
                
            return result
            
        except Exception as e:
            print(f"❌ Query execution error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    @classmethod
    def execute_insert(cls, query, params=None):
        """
        Execute an INSERT query and return the last inserted ID
        
        Args:
            query: SQL INSERT query with ? placeholders
            params: Tuple of parameters
            
        Returns:
            Last inserted ID
        """
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            cursor.execute(query, params or ())
            
            # Use @@IDENTITY to get the last inserted ID
            # (SCOPE_IDENTITY() doesn't work with pyodbc separate execute calls)
            cursor.execute("SELECT @@IDENTITY")
            row = cursor.fetchone()
            last_id = int(row[0]) if row and row[0] is not None else None
            
            connection.commit()
            return last_id
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"❌ Insert error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    @classmethod
    def execute_update(cls, query, params=None):
        """
        Execute an UPDATE or DELETE query
        
        Args:
            query: SQL query with ? placeholders
            params: Tuple of parameters
            
        Returns:
            Number of affected rows
        """
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            cursor.execute(query, params or ())
            connection.commit()
            
            affected_rows = cursor.rowcount
            return affected_rows
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"❌ Update error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    @classmethod
    def execute_procedure(cls, procedure_name, params=None):
        """
        Execute a stored procedure
        
        Args:
            procedure_name: Name of the stored procedure
            params: List of parameters
            
        Returns:
            Results from the stored procedure
        """
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            # Build EXEC statement with parameters
            if params:
                placeholders = ', '.join(['?' for _ in params])
                query = f"EXEC {procedure_name} {placeholders}"
                cursor.execute(query, params)
            else:
                cursor.execute(f"EXEC {procedure_name}")
            
            # Try to get results
            results = []
            try:
                rows = cursor.fetchall()
                if cursor.description:
                    results = cls._rows_to_dicts(cursor, rows)
            except pyodbc.ProgrammingError:
                pass  # No results returned
            
            connection.commit()
            return results
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"❌ Procedure error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()


def get_db():
    """Get database instance for the current request context"""
    if 'db' not in g:
        g.db = Database
    return g.db


def close_db(e=None):
    """Close database connection at the end of request"""
    db = g.pop('db', None)
    # Connections are managed per-query, nothing to close here
