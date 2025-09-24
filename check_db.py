import sqlite3

conn = sqlite3.connect("offset_full.db")
c = conn.cursor()

print("=== Tables ===")
print(c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())

print("\n=== Records (first 5) ===")
for row in c.execute("SELECT id, project_name, registry, vintage, quantity FROM records LIMIT 5"):
    print(row)

print("\n=== Events (first 5) ===")
for row in c.execute("SELECT id, record_id, event_type, payload, created_at FROM events LIMIT 5"):
    print(row)

print("\n=== Retire Events (first 5) ===")
for row in c.execute("SELECT * FROM retire_events LIMIT 5"):
    print(row)

conn.close()
