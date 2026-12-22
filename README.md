# Sharvil Sagalgile | AccuKnox programming exercises

These three command-line programs correspond to Assignment 1, questions 1–3.
The assessment PDF includes the full text of each program.

## Run the demo

Use Python 3.10 or newer with SQLite 3.35 or newer. Only the chart needs a
third-party library. From the directory containing this file, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
python -m unittest -v
```

The demo starts a temporary HTTP server on the loopback interface, serves the
two JSON samples, runs all three scripts, and shuts down the server. It needs
no network connection after installation. It writes to demo_output/. Running
it again updates the same records. The tests use temporary databases.

| Sample run | Expected result |
| --- | --- |
| books.db | Three works by Jane Austen, printed to the terminal |
| scores.png | Six bars and an arithmetic mean of 81.00 out of 100 |
| users.db | Three input rows and two saved users, including Asha R. |

The book IDs are fixtures. The scores, names and email addresses are illustrative.
The sample is separate from the live service.

## Run individual tasks

1. Run `python books.py` to search the [Open Library API](https://openlibrary.org/dev/docs/api/search)
   for up to five works by Jane Austen. Optionally pass another URL that returns
   the same JSON structure. The program expects one page of distinct works in
   a docs array. Each work has a key and a title. The author names and first
   publication year may be absent. SQLite stores an unknown year as NULL.
   The script prints rows from the current response after the transaction
   commits. It retains earlier works when they are absent from a later result.
2. Run `python scores.py URL` with a trusted HTTP(S) URL returning a JSON array
   like sample/scores.json. For a local example, serve the sample directory in
   one terminal with `python -m http.server 8000 --bind 127.0.0.1 --directory sample`.
   In a second terminal with the environment active, run
   `python scores.py http://127.0.0.1:8000/scores.json`. Stop the server with
   Ctrl+C. Names identify students in this small class. Each student has one
   score from 0 to 100, with equal weight. A missing score is an error and a
   zero counts. For a real class I would use a student ID to handle namesakes.
3. Run `python users.py sample/users.csv`. The UTF-8 CSV must have exactly
   the columns name and email in either order. Emails are case-insensitive
   by assumption. The last row for an email sets its display name. The basic
   syntax check does not establish mailbox ownership. A malformed row rolls
   back all the changes in that import.

Individual commands write books.db, scores.png or users.db to the current
working directory. The scripts assume small trusted input sources. A failed
fetch or invalid input surfaces as an error, with no automatic fallback to
sample data.

## Tests

The seven tests check book updates and identity, coauthors and absent years,
missing identifiers, invalid score batches, zero scores and chart output,
quoted CSV fields and repeat imports, and rollback after a late CSV error.
