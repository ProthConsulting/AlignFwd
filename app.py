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

    # On a hosting platform the SQLite file won't exist on first boot (no
    # one can SSH in to run `flask init-db` by hand there the way you can
    # locally) — create the schema automatically the first time the app
    # starts if it's missing. Safe to run on every boot: schema.sql only
    # gets executed when there's no database file yet, so it never wipes
    # real data on a restart.
    with app.app_context():
        if not os.path.exists(app.config["DATABASE"]):
            db.init_db()

    return app


app = create_app()
