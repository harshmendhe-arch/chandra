from db import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("""
INSERT INTO landing_sites
(latitude, longitude, score)
VALUES (?, ?, ?)
""", (-88.79, -146.86, 95.5))

conn.commit()
conn.close()

print("Inserted")