from .db import get_connection

# ----- Lấy tất cả giai đoạn -----
def get_all_stages():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM stages ORDER BY id DESC")
    stages = [dict(r) for r in cur.fetchall()]
    conn.close()
    return stages

# ----- Lấy giai đoạn theo id -----
def get_stage(stage_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM stages WHERE id = ?", (stage_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# ----- Lấy tháng/tuần của giai đoạn -----
def get_stage_items(stage_id):
    """
    Trả về tree:
    [
        {
            "month_id": 1,
            "month_name": "Tháng 1",
            "weeks": [
                {"id": 1, "name": "Tuần 1"},
                ...
            ]
        },
        ...
    ]
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT m.id as month_id, m.name as month_name, w.id as week_id, w.name as week_name
        FROM stage_items si
        LEFT JOIN months m ON si.month_id = m.id
        LEFT JOIN month_items mi ON mi.month_id = m.id
        LEFT JOIN weeks w ON mi.week_id = w.id
        WHERE si.stage_id = ?
        ORDER BY m.id, w.id
    """, (stage_id,))
    
    rows = cur.fetchall()
    conn.close()
    
    tree = {}
    for r in rows:
        if r["month_id"] is None:
            # tuần lẻ
            tree.setdefault("weeks_only", []).append({"id": r["week_id"], "name": r["week_name"]})
        else:
            if r["month_id"] not in tree:
                tree[r["month_id"]] = {"month_name": r["month_name"], "weeks": []}
            if r["week_id"]:
                tree[r["month_id"]]["weeks"].append({"id": r["week_id"], "name": r["week_name"]})
    return tree

# ----- Tạo giai đoạn -----
def create_stage(name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO stages (name) VALUES (?)", (name,))
    stage_id = cur.lastrowid
    conn.commit()
    conn.close()
    return stage_id

# ----- Cập nhật tên giai đoạn -----
def update_stage(stage_id, name, month_ids):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE stages SET name=? WHERE id=?", (name, stage_id))
    # Reset các tháng hiện tại thuộc stage
    cur.execute("UPDATE months SET stage_id=NULL WHERE stage_id=?", (stage_id,))
    # Gán các tháng mới
    for mid in month_ids:
        cur.execute("UPDATE months SET stage_id=? WHERE id=?", (stage_id, mid))
    conn.commit()
    conn.close()

# ----- Cập nhật tháng/tuần của giai đoạn -----
def update_stage_items(stage_id, month_week_map, week_only_ids):
    """
    month_week_map = {
        month_id1: [week_id1, week_id2],
        month_id2: [...],
    }
    week_only_ids = [week_id_lẻ, ...]
    """
    conn = get_connection()
    cur = conn.cursor()
    # xóa tất cả cũ
    cur.execute("DELETE FROM stage_items WHERE stage_id = ?", (stage_id,))
    
    # thêm lại
    for month_id, week_ids in month_week_map.items():
        cur.execute("INSERT INTO stage_items (stage_id, month_id) VALUES (?, ?)", (stage_id, month_id))
        for wid in week_ids:
            cur.execute("INSERT INTO stage_items (stage_id, month_id, week_id) VALUES (?, ?, ?)",
                        (stage_id, month_id, wid))
    # tuần lẻ
    for wid in week_only_ids:
        cur.execute("INSERT INTO stage_items (stage_id, week_id) VALUES (?, ?)", (stage_id, wid))
    
    conn.commit()
    conn.close()

# ----- Xóa giai đoạn -----
def delete_stage(stage_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM stages WHERE id = ?", (stage_id,))
    cur.execute("DELETE FROM stage_items WHERE stage_id = ?", (stage_id,))
    conn.commit()
    conn.close()
