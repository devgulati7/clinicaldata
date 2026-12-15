import argparse

from load import connect


def search_trials(conn, condition=None, phase=None, status=None, sponsor=None):
    """Return trials matching every filter that was given."""
    where = []
    values = []

    if condition:
        words = condition.split()
        matches = " AND ".join(["c.condition LIKE ?"] * len(words))
        where.append(
            f"""EXISTS (SELECT 1 FROM trial_conditions c
                        WHERE c.nct_id = t.nct_id AND {matches})"""
        )
        values += [f"%{word}%" for word in words]

    if phase:
        where.append(
            """EXISTS (SELECT 1 FROM trial_phases p
                       WHERE p.nct_id = t.nct_id AND p.phase = ?)"""
        )
        values.append(phase.upper())

    if status:
        where.append("t.overall_status = ?")
        values.append(status.upper())

    if sponsor:
        where.append(
            """(s.name LIKE ? OR EXISTS (
                    SELECT 1 FROM trial_collaborators tc
                    JOIN sponsors cs ON cs.sponsor_id = tc.sponsor_id
                    WHERE tc.nct_id = t.nct_id AND cs.name LIKE ?))"""
        )
        values += [f"%{sponsor}%", f"%{sponsor}%"]

    sql = """SELECT t.nct_id, t.overall_status, t.enrollment, s.name, t.brief_title
             FROM trials t
             LEFT JOIN sponsors s ON s.sponsor_id = t.lead_sponsor_id"""
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY t.last_update_date DESC, t.nct_id"

    return conn.execute(sql, values).fetchall()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search the stored clinical trials.")
    parser.add_argument("--condition", help='for example "ulcerative colitis"')
    parser.add_argument("--phase", help="for example PHASE2")
    parser.add_argument("--status", help="for example RECRUITING")
    parser.add_argument("--sponsor", help="part of a lead sponsor or collaborator name")
    args = parser.parse_args()

    results = search_trials(
        connect(), args.condition, args.phase, args.status, args.sponsor
    )
    for nct_id, status, enrollment, sponsor, title in results:
        print(f"{nct_id} | {status} | {enrollment} patients | {sponsor} | {title}")
    print(f"{len(results)} trials found")