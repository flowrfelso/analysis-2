import sqlite3
import os

DB_PATH = "database.sqlite3"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # trả dict thay vì tuple
    return conn

def init_db(delete_existing=False):
    # Xoá file db cũ nếu cần
    if delete_existing and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Đã xoá file database cũ: {DB_PATH}")

    conn = get_connection()
    cur = conn.cursor()

    # ===== Bảng stages =====
    cur.execute("""
    CREATE TABLE IF NOT EXISTS stages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # ===== Bảng months =====
    cur.execute("""
    CREATE TABLE IF NOT EXISTS months (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        stage_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(stage_id) REFERENCES stages(id) ON DELETE SET NULL
    );
    """)

    # ===== Bảng weeks =====
    cur.execute("""
    CREATE TABLE IF NOT EXISTS weeks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        month_id INTEGER, -- không còn NOT NULL
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(month_id) REFERENCES months(id) ON DELETE CASCADE
    );
    """)

    # ===== Bảng week_items =====
    cur.execute("""
    CREATE TABLE IF NOT EXISTS week_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        week_id INTEGER NOT NULL,
        day TEXT,
        dayObj TEXT,
        target TEXT,
        normalizedTarget TEXT,
        type TEXT,
        lesson TEXT,
        file TEXT,
        FOREIGN KEY (week_id) REFERENCES weeks(id) ON DELETE CASCADE
    );
    """)

    # ===== Bảng training_items =====
    cur.execute("""
    CREATE TABLE IF NOT EXISTS training_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        week_id INTEGER NOT NULL,
        day TEXT,
        target TEXT,
        type TEXT,
        lesson TEXT,
        enlistYear TEXT,
        file TEXT,
        dayObj TEXT,
        normalizedTarget TEXT,
        firstDuplicate INTEGER DEFAULT 0,
        duplicateFiles TEXT DEFAULT '[]',
        FOREIGN KEY (week_id) REFERENCES weeks(id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()

# ===== Test khởi tạo =====
if __name__ == "__main__":
    # delete_existing=True để xoá DB cũ nếu muốn
    init_db(delete_existing=False)
