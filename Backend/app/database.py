import mysql.connector
from mysql.connector import pooling
from app.config import settings
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """MySQL database manager with connection pooling."""
    
    def __init__(self):
        self._pool: Optional[pooling.MySQLConnectionPool] = None
    
    def initialize(self):
        """Initialize connection pool."""
        try:
            self._pool = pooling.MySQLConnectionPool(
                pool_name="mypool",
                pool_size=10,
                pool_reset_session=True,
                host=settings.mysql_host,
                port=settings.mysql_port,
                database=settings.mysql_db,
                user=settings.mysql_user,
                password=settings.mysql_password
            )
            logger.info("Database connection pool initialized")
        except Exception as e:
            logger.error(f"Failed to initialize database pool: {e}")
            raise
    
    def close(self):
        """Close all connections in the pool."""
        if self._pool:
            # mysql-connector pool doesn't have a closeall implementation in the same way
            # connections are returned to pool, but we can iterate if we managed them manually
            # For this simple implementation, we just logging
            logger.info("Database connection pool closing (no-op in mysql-connector)")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = self._pool.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = None, db_name: str = None) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results as list of dictionaries.
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
            db_name: Target database name (optional)
            
        Returns:
            List of row dictionaries
        """
        with self.get_connection() as conn:
            # Switch database if specified
            if db_name:
                try:
                    conn.database = db_name
                except Exception as e:
                    logger.warning(f"Could not switch to database {db_name}: {e}")
                    # Try executing USE command as fallback
                    with conn.cursor() as cursor:
                        cursor.execute(f"USE {db_name}")

            # use dictionary=True to get dict results
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                # If results are already dicts, we can just return them
                return results
    
    def get_available_databases(self) -> List[str]:
        """
        List all available non-system databases.
        
        Returns:
            List of database names
        """
        excluded = {'information_schema', 'mysql', 'performance_schema', 'sys'}
        
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SHOW DATABASES")
                    databases = [x[0] for x in cursor.fetchall()]
                    return [db for db in databases if db not in excluded]
        except Exception as e:
            logger.error(f"Failed to list databases: {e}")
            return []

    def get_schema_info(self, db_name: str = None) -> Dict[str, Any]:
        """
        Get database schema information for all tables.
        
        Args:
            db_name: Target database name (optional, defaults to configured DB)
        
        Returns:
            Dictionary with table names and their columns
        """
        target_db = db_name or settings.mysql_db
        
        schema_query = """
        SELECT 
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = %s
        ORDER BY table_name, ordinal_position;
        """
        
        with self.get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(schema_query, (target_db,))
                columns = cursor.fetchall()
        
        # Group by table
        schema = {}
        for col in columns:
            # Handle potential case sensitivity in dictionary keys from driver
            table = col.get('table_name') or col.get('TABLE_NAME')
            column = col.get('column_name') or col.get('COLUMN_NAME')
            dtype = col.get('data_type') or col.get('DATA_TYPE')
            nullable = col.get('is_nullable') or col.get('IS_NULLABLE')
            
            if table not in schema:
                schema[table] = []
            schema[table].append({
                'name': column,
                'type': dtype,
                'nullable': nullable == 'YES'
            })
        
        return schema


# Global database manager instance
db_manager = DatabaseManager()
