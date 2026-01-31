import re
from typing import List
import logging

logger = logging.getLogger(__name__)


class SQLValidator:
    """Validates SQL queries for safety (read-only enforcement)."""
    
    # Destructive operations to block
    FORBIDDEN_KEYWORDS = [
        'INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER',
        'TRUNCATE', 'GRANT', 'REVOKE', 'EXEC', 'EXECUTE'
    ]
    
    # Allowed operations
    ALLOWED_KEYWORDS = ['SELECT', 'WITH', 'UNION', 'INTERSECT', 'EXCEPT', 'SHOW', 'DESCRIBE']
    
    @classmethod
    def is_read_only(cls, query: str) -> bool:
        """
        Check if SQL query is read-only (SELECT only).
        
        Args:
            query: SQL query string
            
        Returns:
            True if query is safe (read-only), False otherwise
        """
        # Normalize query
        normalized = query.strip().upper()
        
        # Remove comments
        normalized = re.sub(r'--.*', '', normalized)
        normalized = re.sub(r'/\*.*?\*/', '', normalized, flags=re.DOTALL)
        
        # Check for forbidden keywords
        for keyword in cls.FORBIDDEN_KEYWORDS:
            # Use word boundaries to avoid false positives
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, normalized):
                logger.warning(f"Forbidden keyword detected: {keyword}")
                return False
        
        # Check if query starts with allowed keyword
        first_keyword = normalized.split()[0] if normalized.split() else ""
        if first_keyword not in cls.ALLOWED_KEYWORDS:
            logger.warning(f"Query must start with SELECT or WITH, got: {first_keyword}")
            return False
        
        return True
    
    @classmethod
    def validate(cls, query: str) -> tuple[bool, str]:
        """
        Validate SQL query and return result with message.
        
        Args:
            query: SQL query string
            
        Returns:
            Tuple of (is_valid, message)
        """
        if not query or not query.strip():
            return False, "Empty query"
        
        if not cls.is_read_only(query):
            return False, "Query contains forbidden operations. Only SELECT and SHOW queries are allowed."
        
        # Basic syntax checks
        if query.count('(') != query.count(')'):
            return False, "Unbalanced parentheses"
        
        if query.count("'") % 2 != 0:
            return False, "Unclosed string literal"
        
        return True, "Query is valid"
