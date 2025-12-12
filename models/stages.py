from .db import get_connection

# ----- Lấy tất cả giai đoạn -----
def get_all_stages():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM stages ORDER BY id DESC")
    stages = [dict(r) for r in cur.fetchall()]
    for s in stages:
        # Lấy các tháng thuộc giai đoạn
        cur.execute("SELECT * FROM months WHERE stage_id=? ORDER BY id", (s["id"],))
        months = [dict(m) for m in cur.fetchall()]
        for m in months:
            # Lấy tuần thuộc tháng
            cur.execute("SELECT * FROM weeks WHERE month_id=? ORDER BY id", (m["id"],))
            m["weeks"] = [dict(w) for w in cur.fetchall()]
        s["months"] = months
    conn.close()
    return stages

# ----- Lấy giai đoạn theo id -----
def get_stage(stage_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM stages WHERE id=?", (stage_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None
    stage = dict(row)
    # Lấy tháng → tuần
    cur.execute("SELECT * FROM months WHERE stage_id=? ORDER BY id", (stage_id,))
    months = [dict(m) for m in cur.fetchall()]
    for m in months:
        cur.execute("SELECT * FROM weeks WHERE month_id=? ORDER BY id", (m["id"],))
        m["weeks"] = [dict(w) for w in cur.fetchall()]
    stage["months"] = months
    conn.close()
    return stage

# ----- Tạo giai đoạn -----
def create_stage(name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO stages (name) VALUES (?)", (name,))
    stage_id = cur.lastrowid
    conn.commit()
    conn.close()
    return stage_id

# ----- Cập nhật giai đoạn -----
def update_stage(stage_id, name, month_ids=[]):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE stages SET name=? WHERE id=?", (name, stage_id))
    # Reset các tháng hiện tại
    cur.execute("UPDATE months SET stage_id=NULL WHERE stage_id=?", (stage_id,))
    # Gán các tháng mới
    for mid in month_ids:
        cur.execute("UPDATE months SET stage_id=? WHERE id=?", (stage_id, mid))
    conn.commit()
    conn.close()

# ----- Xóa giai đoạn -----
def delete_stage(stage_id):
    conn = get_connection()
    cur = conn.cursor()
    # Xóa tháng gán stage_id trước (tuần vẫn còn)
    cur.execute("UPDATE months SET stage_id=NULL WHERE stage_id=?", (stage_id,))
    cur.execute("DELETE FROM stages WHERE id=?", (stage_id,))
    conn.commit()
    conn.close()
