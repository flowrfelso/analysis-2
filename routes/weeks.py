from flask import Blueprint, request, jsonify
import models.weeks as models
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
import models.weeks as week_model
from models.parse_docx import parse_docx_file  # hàm parse file Word Python đã viết
from datetime import datetime

weeks_bp = Blueprint("weeks", __name__, url_prefix="/api/weeks")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@weeks_bp.get("/")
def get_weeks():
    return jsonify(models.get_all_weeks())


@weeks_bp.get("/<int:id>")
def get_week(id):
    week = models.get_week(id)
    if not week:
        return jsonify({"error": "Not found"}), 404
    # tự động trả luôn danh sách item trong tuần
    items = models.get_week_items(id)
    week["items"] = items
    return jsonify(week)


@weeks_bp.post("/create")
def create_week():
    data = request.json
    if "name" not in data:
        return jsonify({"error": "Name is required"}), 400

    new_id = models.create_week(data["name"])
    return jsonify({"id": new_id, "message": "Created"}), 201


@weeks_bp.put("/update/<int:id>")
def update_week(id):
    if not models.get_week(id):
        return jsonify({"error": "Not found"}), 404

    name = request.json.get("name")
    models.update_week(id, name)
    return jsonify({"message": "Updated"})


@weeks_bp.delete("/delete/<int:id>")
def delete_week(id):
    if not models.get_week(id):
        return jsonify({"error": "Not found"}), 404

    models.delete_week(id)
    return jsonify({"message": "Deleted"})


@weeks_bp.route("/upload/<int:week_id>", methods=["POST"])
def upload_week_file(week_id):
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files['file']
    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)
    
    # Parse file
    parsed = parse_docx_file(file_path)
    
    # Lưu vào DB
    week_model.save_week_file(week_id, parsed)
    
    return jsonify({"message": f"Đã lưu {len(parsed)} bản ghi"}), 201

@weeks_bp.get("/data/<int:week_id>")
def get_week_data(week_id):
    data = week_model.get_week_data(week_id)
    return jsonify(data)
