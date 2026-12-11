# state/ (gitignored)

Runtime state for the scripted discovery lanes. Nothing here is tracked because
the contents reveal where you are applying (employer watchlist + posting
snapshots), which is personal data.

To rebuild after a fresh clone: nothing to do. `ats-watchlist.py` regenerates
`ats-snapshot.json` on its first run (that run is a baseline: counts only, the
new-posting diff starts on the second run). `watchlist-extra.json` is optional,
hand-maintained: `{"<ats>:<board>": {"why": "reason"}}` pins boards that have no
listing note yet (e.g. a warm-connection employer we have not audited).

`workday.py` keeps two files here: `workday-snapshot.json` (posting diff, rebuilds
itself on the next run -- that run is a baseline) and `workday-boards.json`, the
hand-pinned board list. The board list is NOT self-rebuilding: tenants already in
the tracker are auto-discovered from `type: job-listing` notes on every run, but a
board pinned with specific filters is only in this file. Re-pin after a fresh clone
with `python3 workday.py --add "<board URL with its filters>" --why "reason"`, then
read back the resolved facet labels it prints to confirm the filters mean what the
URL implied. Schema, one entry per board keyed `"<tenant>/<site>"`:

```json
{"<tenant>/<site>": {"host": "<tenant>.wd1.myworkdayjobs.com", "tenant": "<tenant>",
  "site": "<site>", "facets": {"<facetName>": ["<opaque id>"]}, "search": "",
  "why": "reason", "added": "YYYY-MM-DD", "warm": false}}
```

`ats-blocklist.json` (optional, hand-maintained) holds Greenhouse/Lever/Ashby boards
`ats-watchlist.py` must skip, usually because the employer retired the board and it
404s on every poll. Aggregator boards are blocked in code; this file is only for
employer boards, which is why it is not tracked. Schema:
`{"<ats>:<board>": {"why": "reason"}}`. Missing file = aggregators only.

`boards.json` is the hand-pinned list of `boards.py` (employers on UKG UltiPro, iCIMS, ADP,
Paycor, UKG Ready, SuccessFactors, Paylocity and viRecruit, plus `page` and `manual`
entries). It does not rebuild itself. `boards-seen.json` and `boards-pages.json` do.

`oraclehcm-boards.json` is the pinned list of `oraclehcm.py`. Re-pin after a fresh clone with
`python3 pipeline/oraclehcm.py --add "<careers URL with its filters>" --why "reason"`.
`oraclehcm-snapshot.json` rebuilds itself; the first run is a baseline.

`near-miss-ledger.jsonl` is NOT rebuildable. `listings.py` moves each near-miss note into it
(one JSON object per note, with the full note text) and deletes the note. Dedup, the
watchlists and the funnel read it. Back it up with your listing notes.
`python3 pipeline/listings.py restore "<name>"` turns a row back into a note.

`nearby/` holds the nearby-jobs runs (`<date>/`), the ZIP polygons (`geo/`), and two optional
hand-kept tables, `sites.json` and `boards.json` (shapes: `nearby-sites.example.json` and
`nearby-boards.example.json` in this folder). The distances in a run show where the home
point is, so treat the folder as private.

The `*.example.json` files here are tracked, with fake entries, to show the
shapes. Copy one without the `.example` infix to start a real list.

`regional/kcmo.py` keeps `kcmo-snapshot.json` here (city posting ids with first and last
seen dates). It rebuilds itself; the run after a fresh clone is a baseline.

Other files the lanes and tools keep here: `runs.jsonl` (one line per lane run, read by
`runlog.py yield`), the seen-files of `freehire.py`, `moreboards.py`, `aggregator.py` and
`jobspy_lane.py`, `angles-used.json` (keyword rotation), `adzuna-quota.json`, and the
`.gmail-scan-pending` / `.linkedin-scan-pending` flags from `scheduler/run-scan.sh`.
