from .db import get_connection

# --- Lấy tất cả tháng ---
def get_all_months():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM months ORDER BY id DESC")
        months = [dict(row) for row in cur.fetchall()]
    return months

# --- Lấy thông tin tháng theo id ---
def get_month(month_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM months WHERE id = ?", (month_id,))
        row = cur.fetchone()
    return dict(row) if row else None

# --- Lấy tuần của tháng ---
def get_month_weeks(month_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, name
            FROM weeks
            WHERE month_id = ?
            ORDER BY id
        """, (month_id,))
        weeks = [dict(r) for r in cur.fetchall()]
    return weeks

# --- Lấy tuần chưa thuộc tháng nào ---
def get_unassigned_weeks():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, name
            FROM weeks
            WHERE month_id IS NULL
            ORDER BY id
        """)
        weeks = [dict(r) for r in cur.fetchall()]
    return weeks

# --- Tạo tháng mới ---
def create_month(name):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO months (name) VALUES (?)", (name,))
        month_id = cur.lastrowid
        conn.commit()
    return month_id

# --- Cập nhật tên tháng ---
def update_month(month_id, name):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE months SET name = ? WHERE id = ?", (name, month_id))
        conn.commit()

# --- Cập nhật tuần của tháng ---
def update_month_weeks(month_id, week_ids):
    with get_connection() as conn:
        cur = conn.cursor()
        # Gán tháng cho các tuần mới
        cur.execute("UPDATE weeks SET month_id = NULL WHERE month_id = ?", (month_id,))
        for wid in week_ids:
            cur.execute("UPDATE weeks SET month_id = ? WHERE id = ?", (month_id, wid))
        conn.commit()

# --- Xóa tháng ---
def delete_month(month_id):
    with get_connection() as conn:
        cur = conn.cursor()
        # Bỏ tháng của tất cả tuần trước khi xóa tháng
        cur.execute("UPDATE weeks SET month_id = NULL WHERE month_id = ?", (month_id,))
        cur.execute("DELETE FROM months WHERE id = ?", (month_id,))
        conn.commit()

# --- Lấy tất cả tháng theo stage_id ---
def get_months_by_stage(stage_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM months 
            WHERE stage_id = ?
            ORDER BY id
        """, (stage_id,))
        months = [dict(r) for r in cur.fetchall()]
    return months

# Lấy danh sách tháng chưa gán stage
def get_unassigned_months():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM months WHERE stage_id IS NULL ORDER BY id")
        months = [dict(r) for r in cur.fetchall()]
    return months
