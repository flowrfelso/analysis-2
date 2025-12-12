from flask import Blueprint, request, jsonify
import models.stages as models
import models.months as month_models

stages_bp = Blueprint("stages", __name__, url_prefix="/api/stages")

# ----- Lấy tất cả giai đoạn + tháng + tuần -----
@stages_bp.get("/")
def get_stages():
    stages = models.get_all_stages()
    result = []

    for s in stages:
        months = month_models.get_months_by_stage(s["id"])
        result.append({
            "id": s["id"],
            "name": s["name"],
            "months": months   # <-- TRẢ VỀ MONTHS Ở ĐÂY
        })

    return jsonify(result)


# ----- Lấy chi tiết 1 giai đoạn -----
@stages_bp.get("/<int:id>")
def get_stage(id):
    stage = models.get_stage(id)
    if not stage:
        return jsonify({"error": "Not found"}), 404

    months = month_models.get_months_by_stage(stage["id"])
    for m in months:
        m["weeks"] = month_models.get_month_weeks(m["id"])
    stage["months"] = months
    return jsonify(stage)

# ----- Tạo giai đoạn -----
@stages_bp.post("/create")
def create_stage():
    data = request.json
    if "name" not in data:
        return jsonify({"error": "Name required"}), 400
    sid = models.create_stage(data["name"])
    return jsonify({"id": sid, "message": "Created"}), 201

# ----- Cập nhật giai đoạn (tên + tháng) -----
@stages_bp.put("/update/<int:id>")
def update_stage(id):
    stage = models.get_stage(id)
    if not stage:
        return jsonify({"error": "Not found"}), 404

    data = request.json
    name = data.get("name")
    month_ids = data.get("month_ids", [])

    # Cập nhật tên và gán các tháng
    models.update_stage(id, name, month_ids)

    return jsonify({"message": "Updated"}), 200

# ----- Xóa giai đoạn -----
@stages_bp.delete("/delete/<int:id>")
def delete_stage(id):
    stage = models.get_stage(id)
    if not stage:
        return jsonify({"error": "Not found"}), 404

    models.delete_stage(id)
    return jsonify({"message": "Deleted"}), 200
