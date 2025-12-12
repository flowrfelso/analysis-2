from flask import Blueprint, send_from_directory

home = Blueprint("home", __name__, url_prefix="/")

# @home.route("/")
# def get_home():
#     return {"message": "Training API is running"}
