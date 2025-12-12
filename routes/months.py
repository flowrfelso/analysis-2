from flask import Blueprint, request, jsonify
import models.months as models

months_bp = Blueprint("months", __name__, url_prefix="/api/months")

# ----- Lấy tất cả tháng -----
@months_bp.get("/")
def get_months():
    months = models.get_all_months()
    # Gán danh sách tuần cho từng tháng
    for m in months:
        m["weeks"] = models.get_month_weeks(m["id"])  # đổi get_month_items → get_month_weeks
    return jsonify(months)

# ----- Lấy chi tiết tháng (kèm tuần) -----
@months_bp.get("/<int:id>")
def get_month(id):
    month = models.get_month(id)
    if not month:
        return jsonify({"error": "Not found"}), 404
    month["weeks"] = models.get_month_weeks(id)  # đổi get_month_items → get_month_weeks
    return jsonify(month)

# ----- Tạo tháng -----
@months_bp.post("/create")
def create_month():
    data = request.json
    if "name" not in data:
        return jsonify({"error": "Name is required"}), 400
    new_id = models.create_month(data["name"])
    return jsonify({"id": new_id, "message": "Created"}), 201

# ----- Sửa tháng (tên + chọn tuần) -----
@months_bp.put("/update/<int:id>")
def update_month(id):
    month = models.get_month(id)
    if not month:
        return jsonify({"error": "Not found"}), 404

    data = request.json
    name = data.get("name")
    week_ids = data.get("weeks", [])  # danh sách id tuần mới

    if name:
        models.update_month(id, name)
    if week_ids is not None:
        models.update_month_weeks(id, week_ids)

    return jsonify({"message": "Updated"}), 200

# ----- Xóa tháng -----
@months_bp.delete("/delete/<int:id>")
def delete_month(id):
    if not models.get_month(id):
        return jsonify({"error": "Not found"}), 404
    models.delete_month(id)
    return jsonify({"message": "Deleted"}), 200

@months_bp.get("/unassigned")
def unassigned_months():
    months = models.get_unassigned_months()
    return jsonify(months)
