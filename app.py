import os

from flask import Flask


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    import db
    db.init_app(app)

    import routes
    app.register_blueprint(routes.bp)

    import seed
    seed.init_app(app)

    return app


app = create_app()
