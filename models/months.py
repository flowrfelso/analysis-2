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

# --- Lấy tuần đã gán cho tháng ---
def get_month_items(month_id):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT w.id, w.name
            FROM month_items mi
            JOIN weeks w ON mi.week_id = w.id
            WHERE mi.month_id = ?
            ORDER BY w.id
        """, (month_id,))
        items = [dict(r) for r in cur.fetchall()]
    return items

# --- Lấy tuần chưa thuộc tháng nào (cột bên phải) ---
def get_unassigned_weeks():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT w.id, w.name
            FROM weeks w
            WHERE w.id NOT IN (SELECT week_id FROM month_items)
            ORDER BY w.id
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

# --- Cập nhật danh sách tuần của tháng ---
def update_month_weeks(month_id, week_ids):
    with get_connection() as conn:
        cur = conn.cursor()
        # Xóa tuần cũ
        cur.execute("DELETE FROM month_items WHERE month_id = ?", (month_id,))
        # Thêm tuần mới
        for wid in week_ids:
            cur.execute(
                "INSERT INTO month_items (month_id, week_id) VALUES (?, ?)",
                (month_id, wid)
            )
        conn.commit()

# --- Xóa tháng ---
def delete_month(month_id):
    with get_connection() as conn:
        cur = conn.cursor()
        # Xóa tuần trước khi xóa tháng
        cur.execute("DELETE FROM month_items WHERE month_id = ?", (month_id,))
        cur.execute("DELETE FROM months WHERE id = ?", (month_id,))
        conn.commit()
