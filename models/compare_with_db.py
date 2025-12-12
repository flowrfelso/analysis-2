from models.db import get_connection

# def compare_with_db(parsed_records):
#     """
#     parsed_records: list of dicts từ parse_docx_file
#     return: new_records, duplicates
#     """
#     conn = get_connection()
#     cur = conn.cursor()

#     new_records = []
#     duplicates = []

#     for r in parsed_records:
#         # Kiểm tra trùng với training_items
#         cur.execute("""
#             SELECT * FROM training_items
#             WHERE day=? AND target=? AND type=? AND lesson=?
#         """, (r["day"], r["target"], r["type"], r["lesson"]))
#         existing = cur.fetchone()
#         if existing:
#             r_dup = r.copy()
#             r_dup["file"] = r["file"]
#             r_dup["existingFile"] = existing["file"]
#             duplicates.append(r_dup)
#         else:
#             new_records.append(r)

#     conn.close()
#     return new_records, duplicates


def compare_with_db(parsed_records, week_ids=None):
    """
    parsed_records: list[dict], dữ liệu parsed từ file
    week_ids: list[int] tuần cần so sánh, None = tất cả tuần
    """
    conn = get_connection()
    cur = conn.cursor()

    new_records = []
    duplicates = []

    for r in parsed_records:
        if week_ids:
            placeholders = ",".join("?" for _ in week_ids)
            # Sửa đổi: Bỏ 'day=?' khỏi mệnh đề WHERE
            query = f"""
            SELECT * FROM training_items
            WHERE target=? AND type=? AND lesson=? AND week_id IN ({placeholders})
            """
            # Sửa đổi: Bỏ r["day"] khỏi danh sách tham số
            cur.execute(query, (*[r["target"], r["type"], r["lesson"]], *week_ids))
        else:
            # Sửa đổi: Bỏ 'day=?' khỏi mệnh đề WHERE
            query = """
            SELECT * FROM training_items
            WHERE target=? AND type=? AND lesson=?
            """
            # Sửa đổi: Bỏ r["day"] khỏi danh sách tham số
            cur.execute(query, (r["target"], r["type"], r["lesson"]))

        existing = cur.fetchone()
        if existing:
            r_dup = r.copy()
            r_dup["file"] = r.get("file")
            r_dup["existingFile"] = existing["file"]
            duplicates.append(r_dup)
        else:
            new_records.append(r)

    conn.close()
    return new_records, duplicates
