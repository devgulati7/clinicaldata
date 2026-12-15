# Clinical trials service

A small service that loads Phase 2 ulcerative colitis trials from the
[ClinicalTrials.gov API](https://clinicaltrials.gov/data-api/api) into a SQLite
database, updates changed trials without creating duplicates, and lets you search
them by condition, phase, recruitment status and sponsor.

## How to run

You need Python 3.9 or later. There is nothing else to install.

```bash
git clone https://github.com/devgulati7/clinicaldata.git
cd clinicaldata
python3 load.py
```

The first run creates `trials.db` and loads every matching trial. Run it again at
any time to pick up changes. It prints how many trials were new, updated or unchanged:

```
{'new': 384, 'updated': 0, 'unchanged': 0}
```

Then search, using any combination of filters:

```bash
python3 search.py --condition "ulcerative colitis" --status RECRUITING
python3 search.py --phase PHASE2 --sponsor pfizer
python3 search.py --help
```

The sponsor filter matches part of a name, and covers both lead sponsors and
collaborators.

## Files

| File | What it does |
|---|---|
| `schema.sql` | Creates the tables |
| `fetch.py` | Downloads every matching trial, page by page |
| `parse.py` | Turns each nested API record into a flat dictionary |
| `load.py` | Saves trials to the database, inserting or updating as needed |
| `search.py` | Searches the stored trials |

## Database schema

| Table | One row for each | Primary key |
|---|---|---|
| `trials` | trial | `nct_id` |
| `sponsors` | company or institution | `sponsor_id` (the name is also unique) |
| `trial_phases` | phase of a trial | `nct_id` + `phase` |
| `trial_conditions` | condition of a trial | `nct_id` + `condition` |
| `trial_collaborators` | collaborator on a trial | `nct_id` + `sponsor_id` |

Each trial points to its lead sponsor through `trials.lead_sponsor_id`.

## Design choices

The numbers below are from 15 December 2026, when the API returned 384 trials.

- **`nct_id` is the primary key.** ClinicalTrials.gov gives every trial a unique ID
  that stays the same, so the database recognises a trial it already has and updates
  it instead of adding a duplicate.
- **Phases and conditions have their own tables.** A trial can have several of each:
  88 of the 384 trials have two phases. One row per value keeps them all and makes
  them easy to search.
- **Sponsors have their own table.** The same organisation can lead one trial and
  collaborate on another, so it is stored once and linked to both.
- **Updates compare dates.** If a trial's last-update date has not changed, it is
  skipped. If it has, its row is updated and its phases, conditions and collaborators
  are replaced. Each load is one transaction, so a failure halfway leaves the database
  as it was.
- **Dates are stored as text.** 125 trials give a start date with only a year and
  month. Text keeps what the registry says without inventing a day.
- **Only one extra index.** The query plans showed that three other indexes were not
  used by the searches, so I removed them.
- **SQLite.** It needs no server, so anyone can run the project immediately. I would
  move to PostgreSQL if several processes needed to write at the same time.
- **Only the needed fields are downloaded.** Asking the API for 12 fields instead of
  full records cut the download from 14.1 MB to 0.2 MB, with an identical database.
  A new field has to be added to `FIELDS` in `fetch.py` as well.

## Limits

- Searching for "ulcerative colitis" finds 359 of the 384 trials. The other 25 only
  list other terms, such as "Inflammatory Bowel Disease". The API's own search is
  broader than this one.
- Unchanged trials are skipped, so a newly added column stays empty for them. The fix
  is to delete `trials.db` and load again.
- Trials that stop matching the API search are not removed from the database.

## What I would improve

- **Incremental fetching.** Every run downloads all matching trials. With far more
  data, I would ask the API only for trials updated since the last successful run.
- **Automated tests**, especially for updates and missing fields.

## Use of AI

I used Claude to explore different ways of doing each part of the task. For each
step, it laid out the options, recommended one and explained what each would lead to,
such as SQLite or PostgreSQL, and separate tables or one text column. Seeing the
trade-offs made it clear which path suited this task.

Claude also wrote most of the code and drafted this README. I typed, ran and tested
each part, checked the results against the API, and committed as I went.