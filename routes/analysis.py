from flask import Blueprint, request, jsonify
from models.compare_with_db import compare_with_db
from models.parse_docx import parse_docx_file
import models.stages as stage_models
import models.months as month_models
import models.weeks as week_models
import models.training_items as training_models
from werkzeug.utils import secure_filename
import os, json

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

analysis_bp = Blueprint("analysis", __name__, url_prefix="/api/analysis")

# ----- Lấy options để chọn giai đoạn/tháng/tuần -----
@analysis_bp.get("/options")
def get_options():
    stages = stage_models.get_all_stages()
    result = []
    for s in stages:
        # dùng get_months_by_stage để lấy danh sách tháng
        months = month_models.get_months_by_stage(s["id"])
        for m in months:
            # dùng get_month_weeks thay cho get_month_items
            m["weeks"] = month_models.get_month_weeks(m["id"])
        s["months"] = months
        result.append(s)
    # Thêm danh sách tuần chưa gán tháng
    unassigned_weeks = week_models.get_unassigned_weeks()
    return jsonify({"stages": result, "unassigned_weeks": unassigned_weeks})

# ----- Phân tích giáo án -----
@analysis_bp.route("/analyze", methods=["POST"])
def analyze_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # --- Lấy các mảng id từ FormData ---
    stage_ids = json.loads(request.form.get("stage_ids", "[]"))
    month_ids = json.loads(request.form.get("month_ids", "[]"))
    week_ids = json.loads(request.form.get("week_ids", "[]"))

    # --- Xác định tất cả tuần cần so sánh ---
    selected_week_ids = set(week_ids)

    # từ month_ids
    for mid in month_ids:
        weeks = month_models.get_month_weeks(mid)
        selected_week_ids.update(w["id"] for w in weeks)

    # từ stage_ids
    for sid in stage_ids:
        months = month_models.get_months_by_stage(sid)
        for m in months:
            weeks = month_models.get_month_weeks(m["id"])
            selected_week_ids.update(w["id"] for w in weeks)

    # Nếu không chọn gì, lấy tất cả tuần
    if not selected_week_ids:
        all_weeks = week_models.get_all_weeks()
        selected_week_ids.update(w["id"] for w in all_weeks)

    # --- Parse file Word ---
    parsed_records = parse_docx_file(filepath)

    # --- So sánh với DB theo tuần đã chọn ---
    new_records, duplicates = compare_with_db(parsed_records, list(selected_week_ids))

    return jsonify({
        "newRecords": new_records,
        "duplicates": duplicates
    })

