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


@weeks_bp.route("/delete_multiple", methods=["POST"])
def delete_multiple_weeks():
    data = request.json or {}
    week_ids = data.get("week_ids", [])
    if not week_ids:
        return jsonify({"error": "No week_ids provided"}), 400

    # Xoá tuần và tất cả training_items thuộc nó
    models.delete_multi_week(week_ids)

    return (
        jsonify({"message": f"Đã xoá {len(week_ids)} tuần", "deletedWeeks": week_ids}),
        200,
    )


@weeks_bp.route("/delete_all", methods=["DELETE"])
def delete_all_weeks():
    try:
        deleted_count = models.delete_all_weeks()
        return (
            jsonify(
                {
                    "message": f"Đã xoá toàn bộ dữ liệu ({deleted_count} tuần)",
                    "deleted": deleted_count,
                }
            ),
            200,
        )
    except Exception as e:
        print("delete_all_weeks error:", e)
        return jsonify({"error": str(e)}), 500


@weeks_bp.route("/upload/<int:week_id>", methods=["POST"])
def upload_week_file(week_id):
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["file"]
    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    # Parse file
    parsed = parse_docx_file(file_path)

    # Lưu vào DB
    week_model.save_week_file(week_id, parsed)

    return jsonify({"message": f"Đã lưu {len(parsed)} bản ghi"}), 201


@weeks_bp.route("/upload_multi", methods=["POST"])
def upload_weeks_multi():
    if "files" not in request.files:
        return jsonify({"error": "No files uploaded"}), 400

    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "Empty file list"}), 400

    created_weeks = []
    total_items = 0

    for file in files:
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        # Tên tuần = tên file không extension
        week_name = os.path.splitext(filename)[0]

        # Tạo tuần mới trong DB
        week_id = models.create_week_auto(week_name)

        # Parse file Word
        parsed = parse_docx_file(file_path)

        # Lưu training_items
        models.save_week_file(week_id, parsed)

        # Ghi lại thông tin tuần
        created_weeks.append(
            {"week_id": week_id, "name": week_name, "records": len(parsed)}
        )

        total_items += len(parsed)

    return (
        jsonify(
            {
                "message": f"Uploaded {len(files)} file(s)",
                "weeks": created_weeks,
                "totalWeeks": len(created_weeks),
                "totalItems": total_items,
            }
        ),
        201,
    )


@weeks_bp.get("/data/<int:week_id>")
def get_week_data(week_id):
    data = week_model.get_week_data(week_id)
    return jsonify(data)


@weeks_bp.get("/unassigned")
def unassigned_weeks():
    weeks = week_model.get_unassigned_weeks()
    return jsonify(weeks)
