from flask import Blueprint, request, jsonify
import models

week_items_bp = Blueprint("week_items", __name__, url_prefix="/api/week-items")


@week_items_bp.get("/<int:week_id>")
def get_items_by_week(week_id):
    return jsonify(models.get_week_items(week_id))


@week_items_bp.post("/<int:week_id>")
def add_item(week_id):
    data = request.json
    new_id = models.add_week_item(week_id, data)
    return jsonify({"id": new_id, "message": "Created"}), 201


@week_items_bp.put("/item/<int:id>")
def update_item(id):
    data = request.json
    models.update_week_item(id, data)
    return jsonify({"message": "Updated"})


@week_items_bp.delete("/item/<int:id>")
def delete_item(id):
    models.delete_week_item(id)
    return jsonify({"message": "Deleted"})
