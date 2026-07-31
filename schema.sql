PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS action_item;
DROP TABLE IF EXISTS response;
DROP TABLE IF EXISTS respondent;
DROP TABLE IF EXISTS cycle;
DROP TABLE IF EXISTS organization;

CREATE TABLE organization (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL
);

CREATE TABLE cycle (
  id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL REFERENCES organization(id),
  participant_code TEXT NOT NULL UNIQUE,
  facilitator_code TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- role is one of: board_member | board_collective | ceo_ed
CREATE TABLE respondent (
  id INTEGER PRIMARY KEY,
  cycle_id INTEGER NOT NULL REFERENCES cycle(id),
  role TEXT NOT NULL CHECK (role IN ('board_member', 'board_collective', 'ceo_ed')),
  name TEXT NOT NULL DEFAULT '',
  access_token TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  submitted_at TEXT
);

-- board_collective and ceo_ed are singular per cycle by design (one
-- facilitated group session, one CEO/ED) — board_member is not restricted
-- since many board members each complete their own instrument.
CREATE UNIQUE INDEX uq_singleton_role ON respondent(cycle_id, role)
  WHERE role IN ('board_collective', 'ceo_ed');

CREATE TABLE response (
  id INTEGER PRIMARY KEY,
  respondent_id INTEGER NOT NULL REFERENCES respondent(id),
  statement_id TEXT NOT NULL,
  rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
  note TEXT,
  UNIQUE (respondent_id, statement_id)
);

CREATE TABLE action_item (
  id INTEGER PRIMARY KEY,
  cycle_id INTEGER NOT NULL REFERENCES cycle(id),
  priority_area TEXT NOT NULL,
  score TEXT,
  action_step TEXT NOT NULL DEFAULT '',
  owner TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'not_started' CHECK (status IN ('not_started', 'in_progress', 'done'))
);
