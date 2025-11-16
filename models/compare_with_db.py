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
    week_ids: list[int] hoặc None (so sánh toàn bộ)
    """
    conn = get_connection()
    cur = conn.cursor()

    new_records = []
    duplicates = []

    for r in parsed_records:
        if week_ids:
            cur.execute("""
                SELECT * FROM training_items 
                WHERE day=? AND target=? AND type=? AND lesson=? AND week_id IN ({})
            """.format(",".join("?"*len(week_ids))),
            (*[r["day"], r["target"], r["type"], r["lesson"]], *week_ids))
        else:
            cur.execute("""
                SELECT * FROM training_items 
                WHERE day=? AND target=? AND type=? AND lesson=?
            """, (r["day"], r["target"], r["type"], r["lesson"]))

        existing = cur.fetchone()
        if existing:
            r_dup = r.copy()
            r_dup["file"] = r["file"]
            r_dup["existingFile"] = existing["file"]
            duplicates.append(r_dup)
        else:
            new_records.append(r)

    conn.close()
    return new_records, duplicates
