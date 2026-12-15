PRAGMA foreign_keys = ON;

CREATE TABLE sponsors (
    sponsor_id  INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    class       TEXT
);

CREATE TABLE trials (
    nct_id            TEXT PRIMARY KEY,
    brief_title       TEXT NOT NULL,
    overall_status    TEXT,
    enrollment        INTEGER,
    start_date        TEXT,
    last_update_date  TEXT,
    lead_sponsor_id   INTEGER REFERENCES sponsors(sponsor_id)
);

CREATE TABLE trial_phases (
    nct_id  TEXT NOT NULL REFERENCES trials(nct_id) ON DELETE CASCADE,
    phase   TEXT NOT NULL,
    PRIMARY KEY (nct_id, phase)
);

CREATE TABLE trial_conditions (
    nct_id     TEXT NOT NULL REFERENCES trials(nct_id) ON DELETE CASCADE,
    condition  TEXT NOT NULL,
    PRIMARY KEY (nct_id, condition)
);

CREATE TABLE trial_collaborators (
    nct_id      TEXT NOT NULL REFERENCES trials(nct_id) ON DELETE CASCADE,
    sponsor_id  INTEGER NOT NULL REFERENCES sponsors(sponsor_id),
    PRIMARY KEY (nct_id, sponsor_id)
);

CREATE INDEX idx_phases_phase         ON trial_phases(phase);
CREATE INDEX idx_conditions_condition ON trial_conditions(condition);
CREATE INDEX idx_trials_status        ON trials(overall_status);
CREATE INDEX idx_trials_lead_sponsor  ON trials(lead_sponsor_id);