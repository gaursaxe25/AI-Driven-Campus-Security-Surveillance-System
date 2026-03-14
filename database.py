import sqlite3
from datetime import datetime

DB_PATH = "events.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY,
            timestamp TEXT,
            camera_id TEXT,
            event_type TEXT,
            details TEXT,
            track_id INTEGER
        )
    """)
    conn.commit()
    conn.close()

def log_event(camera_id: str, event_type: str, details: str, track_id: int | None = None):
    conn = sqlite3.connect(DB_PATH)
    ts = datetime.now().isoformat()
    conn.execute(
        "INSERT INTO events (timestamp, camera_id, event_type, details, track_id) VALUES (?, ?, ?, ?, ?)",
        (ts, camera_id, event_type, details, track_id)
    )
    conn.commit()
    conn.close()

def get_events(
    event_type: str | None = None,
    camera_id: str | None = None,
    start_time: str | None = None,
    end_time: str | None = None,
    limit: int = 50
):
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT id, timestamp, camera_id, event_type, details, track_id FROM events"
    conditions = []
    params = []

    if event_type:
        conditions.append("event_type = ?")
        params.append(event_type)
    if camera_id:
        conditions.append("camera_id = ?")
        params.append(camera_id)
    if start_time:
        conditions.append("timestamp >= ?")
        params.append(start_time)
    if end_time:
        conditions.append("timestamp <= ?")
        params.append(end_time)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(query, params).fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "timestamp": r[1],
            "camera_id": r[2],
            "event_type": r[3],
            "details": r[4],
            "track_id": r[5]
        }
        for r in rows
    ]