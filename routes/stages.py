from flask import Blueprint, request, jsonify
import models.stages as models

stages_bp = Blueprint("stages", __name__, url_prefix="/api/stages")

@stages_bp.get("/")
def get_stages():
    stages = models.get_all_stages()
    for s in stages:
        s["items"] = models.get_stage_items(s["id"])
    return jsonify(stages)

@stages_bp.get("/<int:id>")
def get_stage(id):
    stage = models.get_stage(id)
    if not stage:
        return jsonify({"error": "Not found"}), 404
    stage["items"] = models.get_stage_items(id)
    return jsonify(stage)

@stages_bp.post("/create")
def create_stage():
    data = request.json
    if "name" not in data:
        return jsonify({"error": "Name required"}), 400
    sid = models.create_stage(data["name"])
    return jsonify({"id": sid, "message": "Created"}), 201

@stages_bp.put("/update/<int:id>")
def update_stage(id):
    stage = models.get_stage(id)
    if not stage:
        return jsonify({"error": "Not found"}), 404

    data = request.json
    name = data.get("name")
    month_week_map = data.get("month_week_map", {})
    week_only_ids = data.get("week_only_ids", [])

    month_ids = list(map(int, month_week_map.keys()))

    # Cập nhật tên + gán các tháng
    models.update_stage(id, name, month_ids)

    # Cập nhật tuần cho các tháng
    models.update_stage_items(id, month_week_map, week_only_ids)

    return jsonify({"message": "Updated"}), 200

@stages_bp.delete("/delete/<int:id>")
def delete_stage(id):
    stage = models.get_stage(id)
    if not stage:
        return jsonify({"error": "Not found"}), 404
    models.delete_stage(id)
    return jsonify({"message": "Deleted"}), 200
