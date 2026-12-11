# job-pipeline

A job-search pipeline that runs inside [Claude Code](https://claude.com/claude-code). Scripts query a broad set of job boards and ATS APIs every day. They apply your rules (location, employment type, pay floor, title level) as code. Claude reads the JDs that pass and scores each one against a capability table. Then it keeps one markdown note per posting and builds resumes and cover letters. A fact check compares each document with your real resume data before the PDF is made.

One person used it for a daily job search from June to December 2026. Every lane note and every rule in it records a failure that occurred. All personal values are in one gitignored file, `profile.yaml`, so the same code serves a search in any field: `profile.example.yaml` is an IT and security search near one metro, and `examples/profile.accounting-remote.yaml` is a remote-only accounting search. The test suite runs every lane under both.

## What it does

- Finds postings in many places. There are 13 scripted lanes, plus two regional examples and a nearby-jobs sweep. Together they cover freehire.me, hiring.cafe, Dice, Indeed, Himalayas, Remotive, WeWorkRemotely, BuiltIn, SimplyHired, SmartRecruiters, Workable, ClearanceJobs, Working Nomads, Jobicy, RemoteOK, HigherEdJobs, HN "Who is hiring", Jooble, Adzuna, Glassdoor and ZipRecruiter through JobSpy, an open dataset of approximately 1.4M ATS postings, USAJOBS, and direct diffs of Greenhouse, Lever, Ashby, Workday and Oracle Recruiting Cloud boards. `boards.py` reads employers whose only board is the careers module of an HR suite (UKG UltiPro, iCIMS, ADP, Paycor, UKG Ready, SuccessFactors, Paylocity, viRecruit), which the aggregators seldom carry. Claude adds email job alerts, LinkedIn, ATS searches and the 80,000 Hours board when those tools are connected.
- Applies the gates in code. Remote or home metro, full-time, and a pay **band rule**: a range passes when your floor falls inside it. Unlisted pay fails unless `comp-infer.py` finds evidence from the employer's own other postings. The fit check (gate 4) is a verb-level scorecard that `fit-gate.py` scores. A role is not a fit because a paragraph says so.
- Checks that a posting is open before you spend time on it. `liveness.py` asks the ATS API first: Greenhouse and Lever 404s, Ashby board membership, and Workday `canApply` and its `403 S22` "withdrawn" code. It uses a browser only when the API cannot answer.
- Keeps one folder per posting, with the full JD archived in the note. A near-miss keeps no note: its full text goes into a ledger that dedup reads, so the next scan does not read the same JD again and the tracker holds only real candidates. Dedup knows the status of each note: a rejected role that is posted again comes back as a re-apply candidate, and the boards of those employers print first.
- Knows your home sector, if you have one. Name the industry where your experience counts most (`sector` in the profile). The lanes then keep its job titles, tag its employers, and `runlog.py yield` measures your screen rate inside and outside it, so the claim is tested, not assumed.
- Answers "what is hiring near me". `nearby.py` sweeps every posting with a work site inside a circle around your home point, any title, with a measured distance. `nearby_fit.py` then sorts that list by the same fit scorecard, with a model that has no tools and reads each posting as untrusted data.
- Builds documents without invented facts. `resume/build.py` makes clean, parseable PDFs from your JSON resume data. `resume/factcheck.py` stops a build when a number is in neither your data nor the JD, and lists JD acronyms that your data never mentions.
- Measures itself. `runlog.py` records every lane run. `runlog.py yield` shows which lanes find the postings that you apply to.

## Quick start

```bash
git clone https://github.com/BaesTheorem/job-pipeline && cd job-pipeline
uv sync                                     # or: pip install pyyaml curl_cffi pypdf playwright
cp profile.example.yaml profile.yaml        # then edit every value in it
mkdir -p profile
cp templates/profile/capabilities.example.md profile/capabilities.md   # your verb-level skill table
cp templates/profile/rules.example.md profile/rules.md                 # your own standing rules
cp resume/data/resume_data.example.json resume/data/resume_data.json
python3 pipeline/doctor.py --live           # every line OK or WARN, no FAIL
```

Then open Claude Code in the repo and install the skill:

```bash
mkdir -p .claude/skills && ln -s ../../skill/job-search .claude/skills/job-search
claude
> /job-search audit https://job-boards.greenhouse.io/acme/jobs/123
```

Run one lane by hand to see what the output looks like:

```bash
python3 pipeline/angles.py next                       # today's keyword angles, as ready command lines
python3 pipeline/freehire.py "security analyst" --days 3
python3 pipeline/boards.py                            # after you pin boards in state/boards.json
python3 pipeline/nearby.py all --miles 3              # after HOME_LAT / HOME_LON are in .env
```

For a daily unattended scan, see `scheduler/` (launchd and cron templates).

[CUSTOMIZE.md](CUSTOMIZE.md) is the full set-up and tuning guide: the profile, the capability table, your own lanes, regional boards, and the tracker.

## Layout

| Path | What is in it |
|---|---|
| `profile.example.yaml` | Every personal value: floors, metro, title filters, home sector, knockouts, keyword angles, paths. Copy it to `profile.yaml`. |
| `examples/` | A second worked profile from a different field (remote-only accounting, nonprofit sector). |
| `pipeline/` | Lanes (one script per source), gates (`fit-gate.py`, `comp-infer.py`), `liveness.py`, `dedup-lookup.py`, `listings.py` (folders and the near-miss ledger), `sector.py`, `contact-check.py`, `jd-snapshot.py`, `runlog.py`, `untrusted.py` (frames posting text for a model), `doctor.py`. |
| `pipeline/nearby*.py` | The nearby-jobs sweep, its report, and the fit sort. |
| `pipeline/regional/` | Two worked examples of a local lane: a city PeopleSoft board and a state job board. |
| `skill/job-search/SKILL.md` | The Claude Code skill: gates, lanes, verification, notes, modes. |
| `resume/` | The PDF builder and the fact check. |
| `tracker/reconcile.py` | Keeps note frontmatter consistent (applied, rejected dates). |
| `scheduler/` | The daily scan runner, its prompt, and launchd and cron templates. |
| `docs/` | Prior art, lessons, the fit scorecard, the tracker, the ATS playbook. |

## Requirements

- Python 3.11 or later, and [uv](https://docs.astral.sh/uv/) for the lanes that run a headless browser (Indeed, JobSpy, the regional examples)
- Claude Code for the skill and the daily scan
- Optional: `qpdf` (PDF rewrite), free API keys for USAJOBS, Jooble and Adzuna (`.env.example`), a Gmail and a LinkedIn tool in Claude Code

## Limits

- A lane can stop when a board changes its site. On 2026-12-11 one lane is in that state: hiring.cafe has answered its search routes with a Cloudflare challenge since 2026-11-21, and `hiringcafe.py` prints `NOT RUN` until it gets a browser data path. Each lane prints `NOT RUN`, `TRUNCATED` or `COVERAGE` lines when it does not fully run, and `runlog.py` records failed runs. A failed run is a tooling problem, and the record keeps it apart from a lane that found nothing.
- The pipeline does not apply for you, send messages, or touch LinkedIn Easy Apply. You submit every application.
- The fact check catches invented numbers and lists keywords for review. It does not prove that a document is true. Read everything before you send it.
- The lanes read US boards, and the two regional examples are one city and one state. The title lists, the keyword angles, the board categories and the sector come from your profile; Dice, ClearanceJobs and the HN thread serve tech roles only (CUSTOMIZE.md step 6 says which lanes to drop for other fields).
- The fit sort of the nearby lane was measured on IT and security postings (rank correlation 0.75 to 0.84 with hand scores). Run `nearby_fit.py calibrate` on your own notes before you trust it in a different field.

## Related projects

[docs/prior-art.md](docs/prior-art.md) compares this pipeline with career-ops, Seekter, idotsuk/claude-job-search, OfferOS and others. It records what each one does better, and which ideas came from them: the API-first liveness check (career-ops), the output fact check (career-ops, Seekter), the per-lane yield record (idotsuk, Seekter) and the freehire.me lane (Seekter's source notes).

## License

MIT. The lanes read public endpoints. You are responsible for following each site's terms.
