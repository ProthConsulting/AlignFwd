import sqlite3
from pathlib import Path

import click
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        # WAL mode so concurrent writers (e.g. several board members
        # submitting from their phones during a live meeting) don't hit
        # "database is locked" errors under the default rollback journal.
        g.db.execute("PRAGMA journal_mode = WAL")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db_command():
    """Drop and recreate all tables from schema.sql."""
    init_db()
    click.echo("Initialized the database.")


def init_app(app):
    app.config.setdefault("DATABASE", str(Path(app.instance_path) / "governance.sqlite3"))
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
