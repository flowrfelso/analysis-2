from flask import Blueprint, request, jsonify
import os
from werkzeug.utils import secure_filename
from models.compare_with_db import compare_with_db
from models.parse_docx import parse_docx_file
from models.stages import get_all_stages, get_stage_items

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

analysis_bp = Blueprint("analysis", __name__, url_prefix="/api/analysis")

@analysis_bp.route("/upload", methods=["POST"])
def upload_analysis_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Parse file Word
    parsed = parse_docx_file(filepath)

    # So sánh với DB
    new_records, duplicates = compare_with_db(parsed)

    return jsonify({
        "newRecords": new_records,
        "duplicates": duplicates
    })

@analysis_bp.route("/options", methods=["GET"])
def analyze_options():
    """
    Trả về tree cho checkbox:
    [
        {
            "stage_id": 1,
            "stage_name": "Giai đoạn A",
            "months": [
                {
                    "month_id": 1,
                    "month_name": "Tháng 1",
                    "weeks": [
                        {"week_id": 1, "week_name": "Tuần 1"},
                        {"week_id": 2, "week_name": "Tuần 2"}
                    ]
                },
                ...
            ],
            "weeks_only": [  # nếu có tuần không thuộc tháng
                {"week_id": 3, "week_name": "Tuần lẻ"}
            ]
        },
        ...
    ]
    """
    stages = get_all_stages()
    result = []

    for stage in stages:
        tree = get_stage_items(stage["id"])
        stage_entry = {
            "stage_id": stage["id"],
            "stage_name": stage["name"],
            "months": [],
            "weeks_only": tree.get("weeks_only", [])
        }
        for month_id, month_data in tree.items():
            if month_id == "weeks_only":
                continue
            stage_entry["months"].append({
                "month_id": month_id,
                "month_name": month_data["month_name"],
                "weeks": month_data["weeks"]
            })
        result.append(stage_entry)
    
    return jsonify(result)
