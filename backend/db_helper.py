import mysql.connector
from mysql.connector import Error

# Database Configuration for XAMPP
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Default XAMPP password is empty
    'database': 'findash_db'
}

def get_db_connection():
    """Create and return database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

def execute_query(query, params=None, fetch=False, fetch_one=False):
    """Execute SQL query with parameters"""
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch_one:
            result = cursor.fetchone()
        elif fetch:
            result = cursor.fetchall()
        else:
            connection.commit()
            result = cursor.lastrowid
        
        cursor.close()
        connection.close()
        return result
    except Error as e:
        print(f"Query execution error: {e}")
        if connection:
            connection.close()
        return None

def init_database():
    """Initialize database connection (called on app start)"""
    connection = get_db_connection()
    if connection:
        print("✓ Database connected successfully!")
        connection.close()
        return True
    else:
        print("✗ Database connection failed!")
        return False