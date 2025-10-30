import os
import pyodbc
import json
from datetime import datetime
from dotenv import load_dotenv

# ======================================
# LOAD ENVIRONMENT VARIABLES
# ======================================

load_dotenv()

DB_SERVER = os.getenv("DB_SERVER")
DB_DATABASE = os.getenv("DB_DATABASE")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_TRUSTED = os.getenv("DB_TRUSTED_CONNECTION", "yes").lower() in ("yes", "true", "1")

# Read comma-separated table list from .env
TABLE_NAMES = [
    name.strip()
    for name in os.getenv("TABLE_NAMES", "").split(",")
    if name.strip()
]

LOG_FILE = os.getenv("LOG_FILE", "db_structure.log")  # Optional: can override via .env

# ======================================
# CONNECTION STRING BUILDER
# ======================================

def build_connection_string():
    if DB_TRUSTED:
        return (
            f"Driver={{ODBC Driver 17 for SQL Server}};"
            f"Server={DB_SERVER};"
            f"Database={DB_DATABASE};"
            "Trusted_Connection=yes;"
        )
    else:
        return (
            f"Driver={{ODBC Driver 17 for SQL Server}};"
            f"Server={DB_SERVER};"
            f"Database={DB_DATABASE};"
            f"UID={DB_USER};"
            f"PWD={DB_PASSWORD};"
        )


# ======================================
# CORE LOGIC
# ======================================

def get_table_structure(cursor, table_names=None):
    """
    Reads structure of tables from SQL Server.
    Returns a dictionary: {table_name: {"columns": [...], "foreign_keys": [...]}}
    """
    table_filter = ""
    params = []

    if table_names:
        placeholders = ",".join("?" for _ in table_names)
        table_filter = f"AND t.name IN ({placeholders})"
        params = table_names

    # Query for columns
    query = f"""
        SELECT
            s.name AS schema_name,
            t.name AS table_name,
            c.name AS column_name,
            ty.name AS data_type,
            c.max_length,
            c.is_nullable,
            c.column_id
        FROM sys.tables t
        JOIN sys.schemas s ON t.schema_id = s.schema_id
        JOIN sys.columns c ON t.object_id = c.object_id
        JOIN sys.types ty ON c.user_type_id = ty.user_type_id
        WHERE 1=1
        {table_filter}
        ORDER BY s.name, t.name, c.column_id;
    """

    cursor.execute(query, params)
    tables = {}

    for row in cursor.fetchall():
        full_table_name = f"{row.schema_name}.{row.table_name}"
        if full_table_name not in tables:
            tables[full_table_name] = {"columns": [], "foreign_keys": []}

        tables[full_table_name]["columns"].append({
            "name": row.column_name,
            "type": row.data_type,
            "max_length": row.max_length,
            "nullable": bool(row.is_nullable)
        })

    # Query for foreign keys
    fk_query = f"""
        SELECT
            sch1.name AS schema_name,
            t1.name AS table_name,
            fk.name AS fk_name,
            c1.name AS column_name,
            sch2.name AS ref_schema_name,
            t2.name AS ref_table_name,
            c2.name AS ref_column_name
        FROM sys.foreign_keys fk
        INNER JOIN sys.foreign_key_columns fkc ON fk.object_id = fkc.constraint_object_id
        INNER JOIN sys.tables t1 ON fkc.parent_object_id = t1.object_id
        INNER JOIN sys.schemas sch1 ON t1.schema_id = sch1.schema_id
        INNER JOIN sys.columns c1 ON fkc.parent_column_id = c1.column_id AND fkc.parent_object_id = c1.object_id
        INNER JOIN sys.tables t2 ON fkc.referenced_object_id = t2.object_id
        INNER JOIN sys.schemas sch2 ON t2.schema_id = sch2.schema_id
        INNER JOIN sys.columns c2 ON fkc.referenced_column_id = c2.column_id AND fkc.referenced_object_id = c2.object_id
        WHERE 1=1
        {table_filter}
        ORDER BY sch1.name, t1.name, fk.name;
    """

    cursor.execute(fk_query, params)

    for row in cursor.fetchall():
        full_table_name = f"{row.schema_name}.{row.table_name}"
        if full_table_name not in tables:
            continue
        tables[full_table_name]["foreign_keys"].append({
            "constraint": row.fk_name,
            "column": row.column_name,
            "references": f"{row.ref_schema_name}.{row.ref_table_name}",
            "ref_column": row.ref_column_name
        })

    return tables


# ======================================
# MAIN
# ======================================

def main():
    conn_str = build_connection_string()
    with pyodbc.connect(conn_str) as conn:
        cursor = conn.cursor()
        structure = get_table_structure(cursor, TABLE_NAMES)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        output = {
            "timestamp": timestamp,
            "server": DB_SERVER,
            "database": DB_DATABASE,
            "tables": structure,
        }

        # Write to log file
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=4)

        print(f"✅ Database structure written to {LOG_FILE}")


if __name__ == "__main__":
    main()
