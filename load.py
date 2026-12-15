import sqlite3
from pathlib import Path

from fetch import fetch_trials
from parse import parse_study

FOLDER = Path(__file__).parent


def connect(db_path=FOLDER / "trials.db"):
    """Open the database, creating the tables the first time."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    has_tables = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'trials'"
    ).fetchone()
    if not has_tables:
        conn.executescript((FOLDER / "schema.sql").read_text())
    return conn


def save_sponsor(conn, sponsor):
    """Insert or update a sponsor and return its sponsor_id."""
    if sponsor is None:
        return None
    conn.execute(
        """INSERT INTO sponsors (name, class) VALUES (?, ?)
           ON CONFLICT(name) DO UPDATE SET class = excluded.class""",
        (sponsor["name"], sponsor.get("class")),
    )
    row = conn.execute(
        "SELECT sponsor_id FROM sponsors WHERE name = ?", (sponsor["name"],)
    ).fetchone()
    return row[0]


def save_trial(conn, trial):
    """Save one trial. Return 'new', 'updated' or 'unchanged'."""
    nct_id = trial["nct_id"]
    stored = conn.execute(
        "SELECT last_update_date FROM trials WHERE nct_id = ?", (nct_id,)
    ).fetchone()
    if stored and stored[0] == trial["last_update_date"]:
        return "unchanged"

    conn.execute(
        """INSERT INTO trials (nct_id, brief_title, overall_status, enrollment,
                               start_date, last_update_date, lead_sponsor_id)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(nct_id) DO UPDATE SET
               brief_title = excluded.brief_title,
               overall_status = excluded.overall_status,
               enrollment = excluded.enrollment,
               start_date = excluded.start_date,
               last_update_date = excluded.last_update_date,
               lead_sponsor_id = excluded.lead_sponsor_id""",
        (
            nct_id,
            trial["brief_title"],
            trial["overall_status"],
            trial["enrollment"],
            trial["start_date"],
            trial["last_update_date"],
            save_sponsor(conn, trial["lead_sponsor"]),
        ),
    )

    for table in ("trial_phases", "trial_conditions", "trial_collaborators"):
        conn.execute(f"DELETE FROM {table} WHERE nct_id = ?", (nct_id,))
    for phase in trial["phases"]:
        conn.execute("INSERT INTO trial_phases VALUES (?, ?)", (nct_id, phase))
    for condition in trial["conditions"]:
        conn.execute("INSERT INTO trial_conditions VALUES (?, ?)", (nct_id, condition))
    for sponsor in trial["collaborators"]:
        conn.execute(
            "INSERT INTO trial_collaborators VALUES (?, ?)",
            (nct_id, save_sponsor(conn, sponsor)),
        )

    return "updated" if stored else "new"


def load(condition, phase):
    """Fetch, parse and save every matching trial. Return the counts."""
    counts = {"new": 0, "updated": 0, "unchanged": 0}
    conn = connect()
    with conn:
        for study in fetch_trials(condition, phase):
            counts[save_trial(conn, parse_study(study))] += 1
    conn.close()
    return counts


if __name__ == "__main__":
    print(load("ulcerative colitis", "PHASE2"))