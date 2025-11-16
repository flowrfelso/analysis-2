from flask import Blueprint, request, jsonify
import models

training_bp = Blueprint("training", __name__, url_prefix="/api/training")


@training_bp.get("/")
def list_items():
    return jsonify(models.get_all_items())


@training_bp.post("/")
def create_item():
    data = request.json
    new_id = models.create_item(data)
    return jsonify({"id": new_id}), 201
