import sqlite3

conn = sqlite3.connect('database/db.sqlite3')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [t[0] for t in cursor.fetchall()]

print(f"Database: database/db.sqlite3")
print(f"Total tables: {len(tables)}\n")

for table in tables:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM [{table}]")
        count = cursor.fetchone()[0]
        print(f"  {table:40s} {count:6d} rows")
    except Exception as e:
        print(f"  {table:40s} (error: {e})")

conn.close()
