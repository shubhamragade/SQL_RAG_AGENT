from app.llm_client import llm_client
from app.database import db_manager
from app.config import settings
from app.agents.sql_validator import SQLValidator
from app.schemas import OutputFormat, ChartType, ChartData
from typing import Dict, Any, List, Tuple, Union
import logging
import json

logger = logging.getLogger(__name__)


class SQLAgent:
    """SQL Agent for generating and executing database queries."""
    
    def __init__(self):
        self.validator = SQLValidator()
    
    def _identify_database(self, user_query: str, available_dbs: List[str]) -> str:
        """
        Identify which database the user wants to query.
        
        Args:
            user_query: User's question
            available_dbs: List of available databases
            
        Returns:
            Target database name
        """
        if not available_dbs:
            return settings.mysql_db
            
        # If only one DB, just use it (or default configuration if preferred)
        # But having 'ai_tooling' and 'banking', we need to choose.
        
        system_prompt = """You are a Database Router. Identify the most relevant database for the user's query.

Available Databases:
{formatted_dbs}

Rules:
1. Return ONLY the exact database name from the list.
2. If the query explicitly mentions a database name, use it.
3. If the query implies a domain (e.g., 'customers' -> banking), choose the best match.
4. If unsure or generic, return 'default' (which implies current configured DB).
"""
        
        messages = [
            {"role": "system", "content": system_prompt.format(formatted_dbs="\n".join(available_dbs))},
            {"role": "user", "content": f"Query: {user_query}"}
        ]
        
        try:
            response = llm_client.chat_completion(messages, max_completion_tokens=50)
            db_name = response.strip()
            
            # Simple validation
            if db_name in available_dbs:
                logger.info(f"Routed query to database: {db_name}")
                return db_name
            
            # If LLM returns something else or default
            return settings.mysql_db
            
        except Exception as e:
            logger.error(f"Routing failed: {e}")
            return settings.mysql_db

    def _get_schema_context(self, db_name: str = None) -> str:
        """Get database schema as formatted string for LLM context."""
        schema = db_manager.get_schema_info(db_name)
        
        context_parts = [f"Database: {db_name or 'default'}\nAvailable tables and columns:\n"]
        for table, columns in schema.items():
            context_parts.append(f"\nTable: {table}")
            for col in columns:
                nullable = "NULL" if col['nullable'] else "NOT NULL"
                context_parts.append(f"  - {col['name']}: {col['type']} ({nullable})")
        
        return "\n".join(context_parts)
    
    def _generate_sql(self, user_query: str, schema_context: str) -> str:
        """
        Generate SQL query from natural language using LLM.
        
        Args:
            user_query: User's natural language question
            schema_context: Database schema information
            
        Returns:
            Generated SQL query
        """
        system_prompt = """You are a SQL expert. Generate accurate MySQL queries based on user questions.

Rules:
1. Generate SELECT or SHOW queries (no INSERT, UPDATE, DELETE, DROP, etc.)
2. Use proper JOIN syntax when querying multiple tables
3. Include appropriate WHERE clauses, GROUP BY, ORDER BY as needed
4. Return ONLY the SQL query, no explanations
5. Use table and column names exactly as shown in the schema
6. For aggregations, use meaningful column aliases
7. Limit results to 100 rows if not specified
8. If user says 'work on' or 'switch to' a DB, generate: SHOW TABLES FROM <db_name>
9. If the user input is already valid SQL (starts with SELECT, SHOW, DESCRIBE), return it EXACTLY as is.

Schema:
{schema}"""

        messages = [
            {"role": "system", "content": system_prompt.format(schema=schema_context)},
            {"role": "user", "content": f"Generate SQL for: {user_query}"}
        ]
        
        sql_query = llm_client.chat_completion(messages)
        
        # Clean up the response
        sql_query = sql_query.strip()
        # Remove markdown code blocks if present
        sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
        
        logger.info(f"Generated SQL: {sql_query}")
        return sql_query
    
    def _determine_output_format(self, user_query: str, results: List[Dict[str, Any]]) -> OutputFormat:
        """
        Determine appropriate output format based on query and results.
        
        Args:
            user_query: Original user query
            results: Query results
            
        Returns:
            Appropriate output format
        """
        query_lower = user_query.lower()
        
        # Check for chart keywords
        chart_keywords = ['chart', 'graph', 'plot', 'visualize', 'show trend']
        if any(keyword in query_lower for keyword in chart_keywords):
            return OutputFormat.CHART
        
        # If results are tabular with multiple rows, return as table
        if results and len(results) > 1:
            return OutputFormat.TABLE
        
        # Default to table for SQL results
        return OutputFormat.TABLE
    
    def _create_chart_data(self, results: List[Dict[str, Any]], user_query: str) -> ChartData:
        """
        Convert SQL results to chart data format.
        
        Args:
            results: Query results
            user_query: Original user query
            
        Returns:
            Chart data structure
        """
        if not results or len(results) < 2:
            raise ValueError("Insufficient data for chart visualization")
        
        # Auto-detect chart type
        query_lower = user_query.lower()
        if 'pie' in query_lower:
            chart_type = ChartType.PIE
        elif 'line' in query_lower or 'trend' in query_lower:
            chart_type = ChartType.LINE
        else:
            chart_type = ChartType.BAR  # Default
        
        # Extract labels and values
        # Assume first column is label, second is value
        keys = list(results[0].keys())
        if len(keys) < 2:
            raise ValueError("Chart requires at least 2 columns (label and value)")
        
        label_key = keys[0]
        value_key = keys[1]
        
        labels = [str(row[label_key]) for row in results]
        values = [float(row[value_key]) for row in results]
        
        return ChartData(
            type=chart_type,
            labels=labels,
            datasets=[{
                "label": value_key,
                "data": values
            }],
            title=f"Chart: {user_query[:50]}"
        )
    
    def query(
        self,
        user_query: str,
        requested_format: OutputFormat = None
    ) -> Tuple[bool, Union[List[Dict[str, Any]], ChartData, str], OutputFormat, Dict[str, Any]]:
        """
        Process user query: generate SQL, validate, execute, and format results.
        
        Args:
            user_query: User's natural language question
            requested_format: Preferred output format (optional)
            
        Returns:
            Tuple of (success, data, output_format, metadata)
        """
        try:
            # 1. Identify Target Database
            available_dbs = db_manager.get_available_databases()
            target_db = self._identify_database(user_query, available_dbs)
            logger.info(f"Using database: {target_db}")

            # 2. Get schema context for that database
            schema_context = self._get_schema_context(target_db)
            
            # 3. Generate SQL
            sql_query = self._generate_sql(user_query, schema_context)
            
            # 4. Validate SQL
            is_valid, validation_msg = self.validator.validate(sql_query)
            if not is_valid:
                logger.error(f"SQL validation failed: {validation_msg}")
                return False, validation_msg, OutputFormat.TEXT, {"sql": sql_query}
            
            # 5. Execute query on the target database
            results = db_manager.execute_query(sql_query, db_name=target_db)
            
            # 6. Determine output format
            output_format = requested_format or self._determine_output_format(user_query, results)
            
            # 7. Format results based on output type
            if output_format == OutputFormat.CHART:
                try:
                    chart_data = self._create_chart_data(results, user_query)
                    return True, chart_data, output_format, {"sql": sql_query, "row_count": len(results), "database": target_db}
                except ValueError as e:
                    # Fall back to table if chart creation fails
                    logger.warning(f"Chart creation failed: {e}, falling back to table")
                    output_format = OutputFormat.TABLE
            
            # Return as table or text
            metadata = {
                "sql": sql_query,
                "row_count": len(results),
                "columns": list(results[0].keys()) if results else [],
                "database": target_db
            }
            
            return True, results, output_format, metadata
            
        except Exception as e:
            logger.error(f"SQL agent error: {e}")
            return False, f"Error processing query: {str(e)}", OutputFormat.TEXT, {}


# Global SQL agent instance
sql_agent = SQLAgent()
