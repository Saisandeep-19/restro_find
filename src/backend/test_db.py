from sqlalchemy import text
from backend.core.database import engine

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        version = result.scalar()
        print(f"Database version: {version}")
except Exception as e:
    print(f"Error connecting to the database: {e}")