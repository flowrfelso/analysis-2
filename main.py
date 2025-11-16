from flask import Flask, request, jsonify
from flask_cors import CORS
from models.db import init_db

# import blueprint
from routes.stages import stages_bp
from routes.months import months_bp
from routes.home import home
from routes.weeks import weeks_bp
from routes.training import training_bp
from routes.week_items import week_items_bp
from routes.analysis import analysis_bp


def create_app():
    app = Flask(__name__)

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
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
