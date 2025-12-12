from docx import Document
import re
from datetime import datetime
from dateutil.parser import parse as parse_date

# ===================== UTILITY =====================
HEADER_KEYWORDS = [
    "thứ/",
    "thứ /",
    "thứ/ngày",
    "thứ / ngày",
    "nội dung",
    "tổng thời gian",
    "thời gian huấn luyện",
    "địa điểm",
    "b6",
    "b7",
    "b8",
    "cb",
]


def clean_text(s):
    if not s:
        return ""
    s = s.replace("\xa0", " ").replace("\r", "")
    lines = [l.strip() for l in s.split("\n") if l.strip()]
    return "\n".join(lines)


def row_looks_like_header(texts):
    for t in texts:
        if not t:
            continue
        lt = t.lower()
        for h in HEADER_KEYWORDS:
            if h in lt:
                return True
    return False


def normalize_target(raw):
    if not raw:
        return ""
    s = raw.lower().replace(" ", " ").replace(" / ", "/").strip()
    if "phân đội 16 n/t" in s or "16n/t" in s or "16nt" in s:
        return "Huấn luyện phân đội 16 N/T"
    if "at, nvcmkt 4n/t" in s:
        return "Huấn luyện at, NVCMKT 4n/t"
    if "hsq-bs 4n/t" in s or "4n/t" in s or "4 n/t" in s:
        return "Huấn luyện HSQ-BS 4N/T"
    return raw.strip()


def is_day_pattern(text):
    if not text:
        return False
    text = text.strip()
    if re.match(r"^\d{1,2}/\d{1,2}$", text):
        return True
    if re.match(r"^(thứ|cn|chủ nhật)", text, re.I):
        return True
    return False


def parse_day(text):
    if not text:
        return None
    m = re.search(r"(\d{1,2})/(\d{1,2})$", text)
    if m:
        day, month = int(m.group(1)), int(m.group(2))
        return datetime(2023, month, day)
    # map Thứ → ngày giả định tháng 1
    s = text.lower()
    mapping = {
        "thứ hai": 2,
        "thứ 2": 2,
        "thứ ba": 3,
        "thứ 3": 3,
        "thứ tư": 4,
        "thứ 4": 4,
        "thứ năm": 5,
        "thứ 5": 5,
        "thứ sáu": 6,
        "thứ 6": 6,
        "thứ bảy": 7,
        "thứ 7": 7,
        "chủ nhật": 1,
        "cn": 1,
    }
    for k, v in mapping.items():
        if k in s:
            return datetime(2023, 1, v)
    return None


# ===================== PROCESS LINE =====================
def is_skippable_target(target):
    if not target:
        return False
    s = target.lower()
    return "sĩ quan" in s or "huấn luyện sĩ quan" in s


def process_line(
    line,
    currentDay,
    currentTarget,
    currentType,
    skipCurrentTarget,
    currentEnlistYear,
    results,
    filename,
):
    line = line.strip()
    if not line:
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 1) Target đặc biệt
    if re.search(r"huấn luyện sĩ quan", line, re.I) and not re.match(
        r"^[IVXLCDM]+\.", line
    ):
        currentTarget = normalize_target(line)
        skipCurrentTarget = True
        currentType = ""
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 2) Target La Mã
    m = re.match(r"^[IVXLCDM]+\.\s*(.+)", line)
    if m:
        raw = m.group(1).strip()
        currentTarget = normalize_target(raw)
        skipCurrentTarget = is_skippable_target(currentTarget)
        currentType = ""
        currentEnlistYear = None
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    if skipCurrentTarget:
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 4) Nhập ngũ năm
    m_nhap_ngu = re.match(r"^\*\s*Nhập ngũ năm (\d{4})", line, re.I)
    if (
        re.search(r"(Huấn luyện HSQ-BS|Huấn luyện phân đội 16 N/T)", currentTarget)
        and m_nhap_ngu
    ):
        currentEnlistYear = m_nhap_ngu.group(1)
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 5) Type + Lesson
    m_type_lesson = re.match(r"^(\d+)[.)]\s*([^:]+):\s*(.+)$", line)
    if m_type_lesson:
        # currentType = m_type_lesson.group(2).strip()
        l_type = m_type_lesson.group(2).strip()
        currentType = normalize_type_text(l_type)
        results.append(
            {
                "day": currentDay,
                "target": currentTarget,
                "type": currentType,
                "lesson": m_type_lesson.group(3).strip(),
                "enlistYear": currentEnlistYear or "",
                "file": filename,
                "dayObj": parse_day(currentDay).isoformat() if currentDay else None,
                "normalizedTarget": currentTarget,
                "firstDuplicate": False,
                "duplicateFiles": [],
            }
        )
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 6) Type only
    m_type_only = re.match(r"^(\d+)[.)]\s*(.+)$", line)
    if m_type_only:
        # currentType = m_type_only.group(2).strip()
        l_type = m_type_only.group(2).strip()
        currentType = normalize_type_text(l_type)
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 7) Bài N
    if re.match(r"^(B|b)ài\s*\d+", line):
        results.append(
            {
                "day": currentDay,
                "target": currentTarget,
                "type": currentType,
                "lesson": line,
                "enlistYear": currentEnlistYear or "",
                "file": filename,
                "dayObj": parse_day(currentDay).isoformat() if currentDay else None,
                "normalizedTarget": currentTarget,
                "firstDuplicate": False,
                "duplicateFiles": [],
            }
        )
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 8) Gạch đầu dòng
    m_dash = re.match(r"^[-–—]\s*(.+)$", line)
    if m_dash:
        results.append(
            {
                "day": currentDay,
                "target": currentTarget,
                "type": currentType,
                "lesson": m_dash.group(1).strip(),
                "enlistYear": currentEnlistYear or "",
                "file": filename,
                "dayObj": parse_day(currentDay).isoformat() if currentDay else None,
                "normalizedTarget": currentTarget,
                "firstDuplicate": False,
                "duplicateFiles": [],
            }
        )
        return currentTarget, currentType, skipCurrentTarget, currentEnlistYear

    # 9) Default → lesson
    if currentTarget:
        results.append(
            {
                "day": currentDay,
                "target": currentTarget,
                "type": currentType,
                "lesson": line,
                "enlistYear": currentEnlistYear or "",
                "file": filename,
                "dayObj": parse_day(currentDay).isoformat() if currentDay else None,
                "normalizedTarget": currentTarget,
                "firstDuplicate": False,
                "duplicateFiles": [],
            }
        )

    return currentTarget, currentType, skipCurrentTarget, currentEnlistYear


# ====================================================


def normalize_type_text(s):
    if not s:
        return ""
    s = s.strip().rstrip(":")  # bỏ dấu : cuối
    s = re.sub(r"\s+", " ", s)  # xoá dư khoảng trắng
    return s.upper()  # UPPERCASE toàn bộ


# ===================== PARSE DOCX =====================
def parse_docx_file(file_path):
    doc = Document(file_path)
    results = []

    currentDay = ""
    currentTarget = ""
    currentType = ""
    skipCurrentTarget = False
    currentEnlistYear = None

    for table in doc.tables:
        for row in table.rows:
            cells = [clean_text(c.text) for c in row.cells]
            if not cells or row_looks_like_header(cells):
                continue

            dayCell = ""
            contentCell = ""
            if len(cells) >= 2:
                dayCell = cells[0]
                contentCell = cells[1]
            else:
                v = cells[0]
                if is_day_pattern(v):
                    dayCell = v
                else:
                    contentCell = v

            if dayCell and is_day_pattern(dayCell):
                currentDay = dayCell
            if not contentCell:
                continue

            lines = [l.strip() for l in contentCell.split("\n") if l.strip()]
            for line in lines:
                currentTarget, currentType, skipCurrentTarget, currentEnlistYear = (
                    process_line(
                        line,
                        currentDay,
                        currentTarget,
                        currentType,
                        skipCurrentTarget,
                        currentEnlistYear,
                        results,
                        file_path,
                    )
                )
    return results
