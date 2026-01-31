"""
MySQL Connection Test Script
Run this to verify your MySQL connection is working.
"""
import sys
from app.config import settings
from app.database import db_manager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_connection():
    """Test MySQL connection and display database info."""
    try:
        logger.info("=" * 60)
        logger.info("MySQL Connection Test")
        logger.info("=" * 60)
        logger.info(f"Host: {settings.mysql_host}")
        logger.info(f"Port: {settings.mysql_port}")
        logger.info(f"Database: {settings.mysql_db}")
        logger.info(f"User: {settings.mysql_user}")
        logger.info("=" * 60)
        
        # Initialize connection pool
        logger.info("\n✓ Initializing connection pool...")
        db_manager.initialize()
        logger.info("✓ Connection pool initialized successfully!")
        
        # Test basic query
        logger.info("\n✓ Testing basic query...")
        result = db_manager.execute_query("SELECT DATABASE() as db, VERSION() as ver;")
        logger.info(f"✓ Connected to database: {result[0]['db']}")
        logger.info(f"✓ MySQL version: {result[0]['ver']}")
        
        # Get schema info
        logger.info("\n✓ Fetching database schema...")
        schema = db_manager.get_schema_info()
        logger.info(f"✓ Found {len(schema)} tables:")
        for table_name, columns in schema.items():
            logger.info(f"  - {table_name} ({len(columns)} columns)")
        
        # Count records in each table
        logger.info("\n✓ Counting records in tables...")
        for table_name in schema.keys():
            count_result = db_manager.execute_query(f"SELECT COUNT(*) as count FROM {table_name};")
            count = count_result[0]['count']
            logger.info(f"  - {table_name}: {count} records")
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ MySQL connection test PASSED!")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error("\n" + "=" * 60)
        logger.error(f"❌ MySQL connection test FAILED!")
        print(f"CRITICAL ERROR: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        logger.error(f"Error: {str(e)}")
        logger.error("=" * 60)
        logger.error("\nTroubleshooting steps:")
        logger.error("1. Ensure MySQL is installed and running")
        logger.error("2. Verify credentials in config.py or .env")
        logger.error("3. Check if database 'ai_tooling' exists (run setup_database.py)")
        return False
        
    finally:
        # Clean up
        try:
            db_manager.close()
        except:
            pass


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
