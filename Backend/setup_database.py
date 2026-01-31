"""
Database setup script - Creates database and runs schema setup
"""
import mysql.connector
from mysql.connector import errorcode
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.config import settings

# Database configuration used from settings
DB_NAME = settings.mysql_db
DB_USER = settings.mysql_user
DB_PASSWORD = settings.mysql_password
DB_HOST = settings.mysql_host
DB_PORT = settings.mysql_port


def create_database():
    """Create the ai_tooling database if it doesn't exist."""
    conn = None
    try:
        # Connect to MySQL server (no database selected yet)
        logger.info("Connecting to MySQL...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Create database with utf8mb4 support
        logger.info(f"Checking database '{DB_NAME}'...")
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET 'utf8mb4'"
        )
        logger.info(f"✓ Database '{DB_NAME}' created/verified successfully!")
        
        cursor.close()
        return True
        
    except mysql.connector.Error as err:
        logger.error(f"❌ Failed to create database: {err}")
        return False
    finally:
        if conn and conn.is_connected():
            conn.close()


def setup_schema():
    """Run the schema setup SQL file."""
    conn = None
    try:
        logger.info(f"Connecting to '{DB_NAME}' database...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Read setup_db.sql
        logger.info("Reading setup_db.sql...")
        with open("setup_db.sql", "r", encoding="utf-8") as f:
            sql_script = f.read()
        
        # Split script into individual statements
        # mysql-connector doesn't support executing full scripts at once easily
        statements = sql_script.split(';')
        
        logger.info("Executing schema setup...")
        for statement in statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                    # Consume any results to avoid "Unread result found" errors
                    if cursor.with_rows:
                        cursor.fetchall()
                except mysql.connector.Error as err:
                    logger.warning(f"Error executing statement: {err}")
                    logger.warning(f"Statement: {statement[:50]}...")
        
        conn.commit()
        logger.info("✓ Schema setup completed successfully!")
        
        cursor.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to setup schema: {e}")
        return False
    finally:
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("MySQL Database Setup")
    logger.info("=" * 60)
    
    # Wait for DB to be ready if needed (optional)
    # time.sleep(2)
    
    # Step 1: Create database
    if not create_database():
        logger.error("Failed to create database. Exiting.")
        exit(1)
    
    # Step 2: Setup schema
    if not setup_schema():
        logger.error("Failed to setup schema. Exiting.")
        exit(1)
    
    logger.info("=" * 60)
    logger.info("✅ Database setup completed successfully!")
    logger.info("=" * 60)
    logger.info("\nYou can now run: python test_connection.py")
