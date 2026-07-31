"""Creates one demo Organization + Cycle so the app can be tried immediately
without building an org-onboarding admin UI (deliberately out of scope for
v1 — see the plan). Prints both URLs to the console.

Run with:  flask --app app seed
"""

import os

import click
from flask import current_app

from db import get_db
from routes import new_code


@click.command("seed")
def seed_command():
    db = get_db()

    existing = db.execute("SELECT id FROM organization WHERE name = ?", ("Demo Nonprofit",)).fetchone()
    if existing:
        click.echo("Demo organization already exists — deleting it and its cycles first.")
        db.execute(
            "DELETE FROM response WHERE respondent_id IN "
            "(SELECT id FROM respondent WHERE cycle_id IN (SELECT id FROM cycle WHERE org_id = ?))",
            (existing["id"],),
        )
        db.execute(
            "DELETE FROM respondent WHERE cycle_id IN (SELECT id FROM cycle WHERE org_id = ?)",
            (existing["id"],),
        )
        db.execute(
            "DELETE FROM action_item WHERE cycle_id IN (SELECT id FROM cycle WHERE org_id = ?)",
            (existing["id"],),
        )
        db.execute("DELETE FROM cycle WHERE org_id = ?", (existing["id"],))
        db.execute("DELETE FROM organization WHERE id = ?", (existing["id"],))
        db.commit()

    cur = db.execute("INSERT INTO organization (name) VALUES (?)", ("Demo Nonprofit",))
    org_id = cur.lastrowid

    participant_code = new_code()
    facilitator_code = new_code()
    cur = db.execute(
        "INSERT INTO cycle (org_id, participant_code, facilitator_code) VALUES (?, ?, ?)",
        (org_id, participant_code, facilitator_code),
    )
    db.commit()

    # RENDER_EXTERNAL_URL is set automatically by Render on every web
    # service — falls back to localhost when running on your own machine.
    base = os.environ.get("RENDER_EXTERNAL_URL", "http://localhost:5050")
    click.echo("")
    click.echo("Demo organization + cycle created.")
    click.echo(f"  Participant link (share with board members / CEO-ED):")
    click.echo(f"    {base}/c/{participant_code}")
    click.echo(f"  Facilitator dashboard (keep private):")
    click.echo(f"    {base}/c/{facilitator_code}/dashboard")
    click.echo("")


def init_app(app):
    app.cli.add_command(seed_command)
