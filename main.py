# import threading
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from models.db import init_db
import webbrowser

# import blueprint
from routes.stages import stages_bp
from routes.months import months_bp
from routes.home import home
from routes.weeks import weeks_bp
from routes.training import training_bp
from routes.week_items import week_items_bp
from routes.analysis import analysis_bp

# from flask import Flask, send_from_directory


def create_app():
    app = Flask(__name__, static_folder="frontend", static_url_path="")

    CORS(app, resources={r"/*": {"origins": "*"}})

    init_db()

    # đăng ký blueprint
    app.register_blueprint(home)
    app.register_blueprint(weeks_bp)
    app.register_blueprint(training_bp)
    app.register_blueprint(stages_bp)
    app.register_blueprint(months_bp)
    app.register_blueprint(week_items_bp)
    app.register_blueprint(analysis_bp)

    @app.route("/")
    def serve_index():
        return send_from_directory(app.static_folder, "index.html")

    return app


# def open_browser():
#     webbrowser.open("http://localhost:5000")


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
    # threading.Timer(1, open_browser).start()
