from app.database.db import get_connection

conn = get_connection()
cursor = conn.cursor()

# Landing sites
cursor.execute("""
CREATE TABLE IF NOT EXISTS landing_sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    latitude REAL,
    longitude REAL,
    score REAL
)
""")

# Ice detections
cursor.execute("""
CREATE TABLE IF NOT EXISTS ice_regions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    latitude REAL,
    longitude REAL,
    cpr REAL,
    dop REAL,
    probability REAL
)
""")

# Rover paths
cursor.execute("""
CREATE TABLE IF NOT EXISTS rover_paths (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    start_lat REAL,
    start_lon REAL,
    end_lat REAL,
    end_lon REAL,
    distance REAL
)
""")

# Reports
cursor.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Todos
cursor.execute("""
CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    completed INTEGER DEFAULT 0,
    priority TEXT DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("Database initialized successfully")