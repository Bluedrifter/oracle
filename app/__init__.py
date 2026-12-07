from flask import Flask, app, render_template

from .config import Config
from .core.history import init_db, recent_all
from .modules.dancability.routes import bp as dancability_bp

app.register_blueprint(dancability_bp)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    init_db(app.config["DB_PATH"])

    from .modules.hero_villain.routes import bp as hero_villain_bp

    app.register_blueprint(hero_villain_bp)

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.route("/history")
    def history():
        rows = recent_all(app.config["DB_PATH"], limit=50)
        return render_template("history.html", rows=rows)

    return app
