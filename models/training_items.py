from .db import get_connection
import json

# ----- Lấy tất cả training_items theo danh sách tuần -----
def get_items_by_weeks(week_ids):
    if not week_ids:
        return []

    placeholders = ",".join("?" for _ in week_ids)
    query = f"""
        SELECT * FROM training_items
        WHERE week_id IN ({placeholders})
        ORDER BY week_id, id
    """

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(query, week_ids)
        rows = [dict(r) for r in cur.fetchall()]

    # Chuyển duplicateFiles từ TEXT JSON sang list
    for r in rows:
        r["duplicateFiles"] = json.loads(r.get("duplicateFiles", "[]"))

    return rows

# ----- Tạo mới 1 training_item -----
def create_item(data):
    """
    data = {
        week_id: int,
        day: str,
        target: str,
        type: str,
        lesson: str,
        enlistYear: str,
        file: str,
        dayObj: str,
        normalizedTarget: str
    }
    """
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO training_items 
            (week_id, day, target, type, lesson, enlistYear, file, dayObj, normalizedTarget)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["week_id"], data.get("day"), data.get("target"), data.get("type"),
            data.get("lesson"), data.get("enlistYear"), data.get("file"),
            data.get("dayObj"), data.get("normalizedTarget")
        ))
        conn.commit()
        return cur.lastrowid

# ----- Cập nhật 1 training_item -----
def update_item(item_id, data):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE training_items SET 
                week_id = ?, day = ?, target = ?, type = ?, lesson = ?, 
                enlistYear = ?, file = ?, dayObj = ?, normalizedTarget = ?
            WHERE id = ?
        """, (
            data["week_id"], data.get("day"), data.get("target"), data.get("type"),
            data.get("lesson"), data.get("enlistYear"), data.get("file"),
            data.get("dayObj"), data.get("normalizedTarget"), item_id
        ))
        conn.commit()

# ----- Xóa 1 training_item -----
def delete_item(item_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM training_items WHERE id = ?", (item_id,))
        conn.commit()

# ----- Lấy 1 training_item theo id -----
def get_item(item_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM training_items WHERE id = ?", (item_id,))
        row = cur.fetchone()
    if not row:
        return None
    r = dict(row)
    r["duplicateFiles"] = json.loads(r.get("duplicateFiles", "[]"))
    return r
