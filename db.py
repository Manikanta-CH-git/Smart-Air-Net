import sqlite3
from datetime import datetime

# ✅ SQLite Database file
DB_FILE = "aqi_data.db"

# ==========================
# Initialize Database & Table
# ==========================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensordata (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            mq135 REAL,
            temperature REAL,
            humidity REAL,
            aqi REAL
        )
    ''')
    conn.commit()
    conn.close()

# ==========================
# Insert Sensor Data
# ==========================
def insert_data(mq135, temperature, humidity, aqi):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sensordata (timestamp, mq135, temperature, humidity, aqi) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), mq135, temperature, humidity, aqi)
    )
    conn.commit()
    conn.close()

# ==========================
# Fetch Latest Entry
# ==========================
def get_latest():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sensordata ORDER BY timestamp DESC LIMIT 1")
    rows = cursor.fetchall()
    conn.close()
    return rows

# ==========================
# Fetch All Entries (Time Ordered)
# ==========================
def get_all():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sensordata ORDER BY timestamp ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows
