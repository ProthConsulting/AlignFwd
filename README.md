# Non-Profit Governance Assessment

A working Flask app for the multi-rater board governance assessment (Board
Member self-assessment, Full Board collective session, CEO/ED evaluation)
that feeds one facilitator dashboard. Built from the Figma prototype
`Align Fwd — Non-Profit Governance Assessment`.

## Running it locally

From this folder, in Terminal:

```bash
python3 -m venv venv          # first time only
source venv/bin/activate
pip install -r requirements.txt   # first time only

flask --app app init-db       # first time only — creates instance/governance.sqlite3
flask --app app seed          # creates a demo organization + cycle, prints two URLs

flask --app app --debug run --port 5050
```

Then open the participant URL (printed by `seed`) in a browser to try it as
a board member, and the facilitator URL to see the dashboard.

`flask --app app seed` can be re-run any time — it deletes and recreates
the demo organization so you always get a clean starting point.

## The two links, and why there are two

Every assessment "cycle" has **two separate codes**:

- **Participant link** (`/c/<code>`) — hand this to board members and the
  CEO/ED. It only ever leads to the rating flow and that person's own
  private results.
- **Facilitator link** (`/c/<code>/dashboard`) — keep this one to yourself
  (or whoever runs the process). It's a different code on purpose: anyone
  with the participant link should never be able to see the combined
  scores or the Action Planning notes before you're ready to share them.

## What this is (and isn't) yet

This is a working local prototype, not a deployed product. There's no
login system — anyone with a link can use it, which is the same trust
model as a shared Google Form link. See the plan file this was built from
for the full list of what's deliberately out of scope for v1 (accounts,
hosting, PDF export, editing after submission, etc.).

## Project layout

- `content.py` — the 8 categories / 48 statements (edit here if the
  questions ever change)
- `scoring.py` — pure scoring math, no Flask/DB involved
- `schema.sql` / `db.py` — the SQLite schema and connection handling
- `routes.py` — every page and form in the app
- `templates/`, `static/` — HTML and CSS
- `seed.py` — demo data generator
