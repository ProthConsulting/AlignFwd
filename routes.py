import secrets
from datetime import datetime, timezone

from flask import Blueprint, abort, redirect, render_template, request, url_for

import content
import scoring
from db import get_db

bp = Blueprint("routes", __name__)

BAND_DESCRIPTIONS = {
    "outstanding": "Exemplary governance. Sustain, celebrate, and share as a model for others.",
    "strong": "Solid governance overall. Continue current practices and look for refinements.",
    "developing": "Room for growth. Address with focused, structured effort and clear ownership.",
    "needs": "Significant gaps. Prioritize and develop a concrete action plan immediately.",
    "critical": "Immediate attention required. Consider bringing in external governance support.",
}


def new_code():
    return secrets.token_urlsafe(12)


def new_token():
    return secrets.token_urlsafe(16)


@bp.route("/")
def overview():
    return render_template("overview.html")


# ---------------------------------------------------------------------------
# Role select + respondent creation/resume
# ---------------------------------------------------------------------------

@bp.route("/c/<participant_code>", methods=["GET", "POST"])
def cycle_start(participant_code):
    db = get_db()
    cycle = db.execute(
        "SELECT cycle.*, organization.name AS org_name FROM cycle "
        "JOIN organization ON organization.id = cycle.org_id "
        "WHERE participant_code = ?",
        (participant_code,),
    ).fetchone()
    if cycle is None:
        abort(404)

    if request.method == "POST":
        role = request.form.get("role")
        name = (request.form.get("name") or "").strip()
        if role not in content.ROLES:
            abort(400)

        respondent = None
        if content.ROLES[role]["singleton"]:
            respondent = db.execute(
                "SELECT * FROM respondent WHERE cycle_id = ? AND role = ?",
                (cycle["id"], role),
            ).fetchone()

        if respondent is None:
            token = new_token()
            db.execute(
                "INSERT INTO respondent (cycle_id, role, name, access_token) VALUES (?, ?, ?, ?)",
                (cycle["id"], role, name, token),
            )
            db.commit()
        else:
            token = respondent["access_token"]

        return redirect(url_for(
            "routes.category_wizard",
            participant_code=participant_code,
            token=token,
            n=1,
        ))

    taken_roles = {
        row["role"]
        for row in db.execute(
            "SELECT DISTINCT role FROM respondent WHERE cycle_id = ?", (cycle["id"],)
        ).fetchall()
    }

    return render_template(
        "cycle_start.html",
        organization_name=cycle["org_name"],
        roles=content.ROLES,
        taken_roles=taken_roles,
    )


# ---------------------------------------------------------------------------
# Rating wizard
# ---------------------------------------------------------------------------

def _get_respondent_or_404(db, participant_code, token):
    respondent = db.execute(
        "SELECT respondent.*, cycle.participant_code, cycle.facilitator_code "
        "FROM respondent JOIN cycle ON cycle.id = respondent.cycle_id "
        "WHERE respondent.access_token = ? AND cycle.participant_code = ?",
        (token, participant_code),
    ).fetchone()
    if respondent is None:
        abort(404)
    return respondent


@bp.route("/c/<participant_code>/r/<token>/category/<int:n>", methods=["GET", "POST"])
def category_wizard(participant_code, token, n):
    db = get_db()
    respondent = _get_respondent_or_404(db, participant_code, token)
    category = content.category_by_number(n)
    if category is None:
        abort(404)

    # Submitted respondents can't re-edit in v1 — send them straight to results.
    if respondent["submitted_at"] is not None:
        return redirect(url_for("routes.results", participant_code=participant_code, token=token))

    if request.method == "POST":
        for sid, _text in category["statements"]:
            raw = request.form.get(f"rating_{sid}")
            if raw is None or raw == "":
                continue  # left blank — "leave blank if you can't evaluate"
            rating = int(raw)
            db.execute(
                "INSERT INTO response (respondent_id, statement_id, rating) VALUES (?, ?, ?) "
                "ON CONFLICT(respondent_id, statement_id) DO UPDATE SET rating = excluded.rating",
                (respondent["id"], sid, rating),
            )

        if n < content.TOTAL_CATEGORIES:
            db.commit()
            return redirect(url_for(
                "routes.category_wizard",
                participant_code=participant_code, token=token, n=n + 1,
            ))
        else:
            db.execute(
                "UPDATE respondent SET submitted_at = ? WHERE id = ?",
                (datetime.now(timezone.utc).isoformat(), respondent["id"]),
            )
            db.commit()
            return redirect(url_for("routes.results", participant_code=participant_code, token=token))

    existing = {
        row["statement_id"]: row["rating"]
        for row in db.execute(
            "SELECT statement_id, rating FROM response WHERE respondent_id = ?",
            (respondent["id"],),
        ).fetchall()
    }

    if n > 1:
        back_url = url_for("routes.category_wizard", participant_code=participant_code, token=token, n=n - 1)
    else:
        back_url = url_for("routes.cycle_start", participant_code=participant_code)

    return render_template(
        "assessment_category.html",
        category=category,
        total=content.TOTAL_CATEGORIES,
        rating_scale=content.RATING_SCALE,
        existing_ratings=existing,
        back_url=back_url,
    )


@bp.route("/c/<participant_code>/r/<token>/results")
def results(participant_code, token):
    db = get_db()
    respondent = _get_respondent_or_404(db, participant_code, token)

    ratings = {
        row["statement_id"]: row["rating"]
        for row in db.execute(
            "SELECT statement_id, rating FROM response WHERE respondent_id = ?",
            (respondent["id"],),
        ).fetchall()
    }

    category_averages = scoring.all_category_averages(ratings)
    overall = scoring.overall_average(ratings)
    overall_slug, overall_label = scoring.band_for_score(overall)

    return render_template(
        "results.html",
        overall_score=overall,
        overall_band_slug=overall_slug,
        overall_band_label=overall_label,
        band_description=BAND_DESCRIPTIONS.get(overall_slug, ""),
        category_averages=category_averages,
        band_for_score=scoring.band_for_score,
    )


# ---------------------------------------------------------------------------
# Facilitator dashboard — gated by a SEPARATE code from the participant
# link. This is deliberate: whoever holds the participant link (handed to
# every board member) must never be able to reach aggregate results or the
# Action Planning table's freeform notes about named people. Looking this
# up against `facilitator_code` (not `participant_code`) is the enforcement
# point for that rule — see the plan's privacy discussion.
# ---------------------------------------------------------------------------

def _mean(values):
    values = [v for v in values if v is not None]
    if not values:
        return None
    return sum(values) / len(values)


@bp.route("/c/<facilitator_code>/dashboard", methods=["GET", "POST"])
def dashboard(facilitator_code):
    db = get_db()
    cycle = db.execute(
        "SELECT cycle.*, organization.name AS org_name FROM cycle "
        "JOIN organization ON organization.id = cycle.org_id "
        "WHERE facilitator_code = ?",
        (facilitator_code,),
    ).fetchone()
    if cycle is None:
        abort(404)

    if request.method == "POST":
        form_action = request.form.get("form_action")
        if form_action == "add_item":
            db.execute(
                "INSERT INTO action_item (cycle_id, priority_area, score, action_step, owner) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    cycle["id"],
                    request.form.get("priority_area", "").strip(),
                    request.form.get("score", "").strip(),
                    request.form.get("action_step", "").strip(),
                    request.form.get("owner", "").strip(),
                ),
            )
            db.commit()
        elif form_action == "update_status":
            item_id = request.form.get("item_id")
            status = request.form.get("status")
            if status in ("not_started", "in_progress", "done"):
                db.execute(
                    "UPDATE action_item SET status = ? WHERE id = ? AND cycle_id = ?",
                    (status, item_id, cycle["id"]),
                )
                db.commit()
        return redirect(url_for("routes.dashboard", facilitator_code=facilitator_code))

    respondents = db.execute(
        "SELECT * FROM respondent WHERE cycle_id = ? AND submitted_at IS NOT NULL",
        (cycle["id"],),
    ).fetchall()

    # role -> list of {category_number: avg} dicts, one per submitted respondent
    by_role = {"board_member": [], "board_collective": [], "ceo_ed": []}
    for r in respondents:
        ratings = {
            row["statement_id"]: row["rating"]
            for row in db.execute(
                "SELECT statement_id, rating FROM response WHERE respondent_id = ?",
                (r["id"],),
            ).fetchall()
        }
        cat_avgs = {cat["number"]: avg for cat, avg in scoring.all_category_averages(ratings)}
        by_role[r["role"]].append(cat_avgs)

    submitted_counts = {role: len(rows) for role, rows in by_role.items()}

    def role_avg_for_category(role, cat_number):
        # "Self" is mean-of-means across every submitted respondent of that
        # role for this category — not a pooled mean of every individual
        # rating, which would let a category with more skipped statements
        # from one person distort the group number (see plan).
        return _mean(d.get(cat_number) for d in by_role[role])

    category_rows = []
    for cat in content.CATEGORIES:
        self_avg = role_avg_for_category("board_member", cat["number"])
        collective_avg = role_avg_for_category("board_collective", cat["number"])
        ceo_avg = role_avg_for_category("ceo_ed", cat["number"])
        combined = scoring.combined_average(self_avg, collective_avg, ceo_avg)
        band_slug, band_label = scoring.band_for_score(combined)
        category_rows.append({
            "category": cat,
            "self_avg": self_avg,
            "collective_avg": collective_avg,
            "ceo_avg": ceo_avg,
            "combined": combined,
            "band_slug": band_slug,
            "band_label": band_label if combined is not None else None,
        })

    # Overall row: mean-of-means at every level, consistent with the
    # per-category math above.
    def role_overall(role):
        return _mean(_mean(d.values()) for d in by_role[role])

    overall_self = role_overall("board_member")
    overall_collective = role_overall("board_collective")
    overall_ceo = role_overall("ceo_ed")
    overall_combined = scoring.combined_average(overall_self, overall_collective, overall_ceo)
    overall_band_slug, overall_band_label = scoring.band_for_score(overall_combined)
    overall = {
        "self_avg": overall_self,
        "collective_avg": overall_collective,
        "ceo_avg": overall_ceo,
        "combined": overall_combined,
        "band_slug": overall_band_slug,
        "band_label": overall_band_label if overall_combined is not None else None,
    }

    action_items = db.execute(
        "SELECT * FROM action_item WHERE cycle_id = ? ORDER BY id", (cycle["id"],)
    ).fetchall()

    return render_template(
        "dashboard.html",
        organization_name=cycle["org_name"],
        submitted_counts=submitted_counts,
        category_rows=category_rows,
        overall=overall,
        action_items=action_items,
    )
