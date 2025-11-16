from models.db import get_connection

def get_all_items():
    conn = get_connection()
    items = conn.execute("SELECT * FROM training_items ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in items]

def get_item(id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM training_items WHERE id = ?", (id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def create_item(data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO training_items (day, target, type, lesson, file, dayObj, normalizedTarget)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("day"),
        data.get("target"),
        data.get("type"),
        data.get("lesson"),
        data.get("file"),
        data.get("dayObj"),
        data.get("normalizedTarget"),
    ))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id

def update_item(id, data):
    conn = get_connection()
    conn.execute("""
        UPDATE training_items SET
            day = ?,
            target = ?,
            type = ?,
            lesson = ?,
            file = ?,
            dayObj = ?,
            normalizedTarget = ?
        WHERE id = ?
    """, (
        data.get("day"),
        data.get("target"),
        data.get("type"),
        data.get("lesson"),
        data.get("file"),
        data.get("dayObj"),
        data.get("normalizedTarget"),
        id
    ))
    conn.commit()
    conn.close()

def delete_item(id):
    conn = get_connection()
    conn.execute("DELETE FROM training_items WHERE id = ?", (id,))
    conn.commit()
    conn.close()