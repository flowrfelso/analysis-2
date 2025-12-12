from .db import get_connection


def get_all_weeks():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM weeks ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_week(id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM weeks WHERE id=?", (id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def create_week(name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO weeks (name) VALUES (?)", (name,))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update_week(id, name):
    conn = get_connection()
    conn.execute("UPDATE weeks SET name=? WHERE id=?", (name, id))
    conn.commit()
    conn.close()


def delete_week(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM training_items WHERE week_id=?", (id,))
    cur.execute("DELETE FROM weeks WHERE id=?", (id,))
    conn.commit()
    conn.close()


def delete_multi_week(week_ids):
    if not week_ids:
        return

    placeholders = ",".join("?" for _ in week_ids)
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        f"DELETE FROM training_items WHERE week_id IN ({placeholders})", week_ids
    )

    cur.execute(f"DELETE FROM weeks WHERE id IN ({placeholders})", week_ids)

    conn.commit()
    conn.close()


def create_week_auto(name):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO weeks (name, month_id, created_at)
        VALUES (?, NULL, datetime('now'))
    """,
        (name,),
    )

    week_id = cur.lastrowid
    conn.commit()
    conn.close()
    return week_id


def delete_all_weeks():
    conn = get_connection()
    cur = conn.cursor()

    # Xoá toàn bộ training_items trước
    cur.execute("DELETE FROM training_items")

    # Xoá toàn bộ weeks
    cur.execute("DELETE FROM weeks")

    deleted = cur.rowcount  # số tuần đã xoá

    conn.commit()
    conn.close()

    return deleted


# ------------------------
# Week Items
# ------------------------


def get_week_items(week_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM week_items WHERE week_id=? ORDER BY id ASC", (week_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_week_item(week_id, data):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO week_items
        (week_id, day, dayObj, target, normalizedTarget, type, lesson, file)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            week_id,
            data.get("day"),
            data.get("dayObj"),
            data.get("target"),
            data.get("normalizedTarget"),
            data.get("type"),
            data.get("lesson"),
            data.get("file"),
        ),
    )

    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update_week_item(id, data):
    conn = get_connection()
    conn.execute(
        """
        UPDATE week_items SET
            day=?, dayObj=?, target=?, normalizedTarget=?, type=?, lesson=?, file=?
        WHERE id=?
    """,
        (
            data.get("day"),
            data.get("dayObj"),
            data.get("target"),
            data.get("normalizedTarget"),
            data.get("type"),
            data.get("lesson"),
            data.get("file"),
            id,
        ),
    )
    conn.commit()
    conn.close()


def delete_week_item(week_item_id):
    conn = get_connection()
    cur = conn.cursor()

    # 1) Lấy week_id từ week_items
    cur.execute("SELECT week_id FROM week_items WHERE id=?", (week_item_id,))
    row = cur.fetchone()
    if row:
        week_id = row["week_id"]
        # 2) Xóa tất cả training_items thuộc tuần
        cur.execute("DELETE FROM training_items WHERE week_id=?", (week_id,))

    # 3) Xóa week_items
    cur.execute("DELETE FROM week_items WHERE id=?", (week_item_id,))
    conn.commit()
    conn.close()


# Data


from .db import get_connection
from datetime import datetime
import json


def save_week_file(week_id, parsed_data):
    """Lưu dữ liệu tuần vào DB"""
    conn = get_connection()
    cur = conn.cursor()

    # Xóa dữ liệu cũ của tuần này
    cur.execute("DELETE FROM training_items WHERE week_id=?", (week_id,))

    # Chèn dữ liệu mới
    for item in parsed_data:
        cur.execute(
            """
            INSERT INTO training_items
            (week_id, day, target, type, lesson, enlistYear, file, dayObj, normalizedTarget, firstDuplicate, duplicateFiles)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                week_id,
                item.get("day"),
                item.get("target"),
                item.get("type"),
                item.get("lesson"),
                item.get("enlistYear"),
                item.get("file"),
                item.get("dayObj"),
                item.get("normalizedTarget"),
                int(item.get("firstDuplicate", False)),
                json.dumps(item.get("duplicateFiles", [])),
            ),
        )

    conn.commit()
    conn.close()


def get_week_data(week_id):
    """Lấy dữ liệu tuần từ DB"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM training_items WHERE week_id=? ORDER BY dayObj, id", (week_id,)
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# Lấy danh sách tuần chưa gán tháng
def get_unassigned_weeks():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM weeks WHERE month_id IS NULL ORDER BY id")
        weeks = [dict(r) for r in cur.fetchall()]
    return weeks
