import sys
import os
import logging

# Ensure current directory is in path
sys.path.append(os.getcwd())

from app.agents.sql_agent import sql_agent
from app.routers.query_router import route_query
from app.database import db_manager

# Configure logging to show only errors to keep output clean
logging.basicConfig(level=logging.ERROR)

def run_test(name, query, expected_routing='sql'):
    print(f"\n--- Test: {name} ---")
    print(f"Query: '{query}'")
    
    # 1. Test Routing
    agent = route_query(query)
    print(f"Routing: {agent} (Expected: {expected_routing})")
    
    if agent != expected_routing:
        print("❌ ROUTING FAILED")
        return
    
    if agent == 'sql':
        # 2. Test Execution
        try:
            success, data, output_format, metadata = sql_agent.query(query)
            if success:
                print("✅ EXECUTION SUCCESS")
                print(f"Format: {output_format}")
                print(f"SQL: {metadata.get('sql')}")
                if isinstance(data, list):
                    print(f"Rows: {len(data)}")
                    if len(data) > 0:
                        print(f"Sample: {data[0]}")
                else:
                    print(f"Data: {data}")
            else:
                print(f"❌ EXECUTION FAILED: {data}")
        except Exception as e:
            print(f"❌ EXCEPTION: {e}")

if __name__ == "__main__":
    print("Initializing Database...")
    db_manager.initialize()
    
    # Setup: Ensure we are on banking_case for most tests, but we'll test switching too.
    
    # Persona: SQL Developer (Raw SQL, Schema)
    run_test("Dev - Raw SQL", "SELECT * FROM customer LIMIT 2")
    run_test("Dev - Show Tables", "Show tables in banking_case")
    # run_test("Dev - Describe", "DESCRIBE customer") # DESCRIBE might be parsed as text unless explicitly allowed in router
    
    # Persona: Data Analyst (Aggregations, Business Logic)
    run_test("Analyst - Count", "How many customers are there?")
    run_test("Analyst - Filtering", "Find customers with first name 'John'")
    
    # Persona: Data Scientist (Data Quality, Exploration)
    run_test("DS - Duplicates", "Find duplicate customers") # This should now route to SQL
    run_test("DS - Context Switch", "Switch to ai_tooling database")
    run_test("DS - Verification after switch", "Show tables") # Should show ai_tooling tables
