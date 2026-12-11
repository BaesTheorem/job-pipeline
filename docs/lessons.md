# Lessons from daily use

The pipeline ran a daily job search from June to December 2026. Most of its rules came from a failure. This file records the general lessons, with the date each one was learned. The code comments carry the details.

## Instruments that lie

- A dry lane and a broken lane look the same. A lane that returns 0 rows can be correct (no postings that day) or broken (a changed route, a block, a silent filter). Every lane now prints a line when it did not fully run (`NOT RUN`, `TRUNCATED`, `~ COVERAGE`), and `runlog.py` records failed runs apart from empty runs. (2026-08-10: approximately half of the runs over three weeks died on dropped API connections, with no retry and no trace.)
- A search engine drops its `site:` filter under load and returns other domains with no error. The ATS search lane looked dry for weeks. Pass the domain as a hard filter (`allowed_domains`) and treat any off-domain result as "the lane did not run". (2026-09-07)
- Board APIs ignore parameters without saying so. Himalayas ignores `search` and caps `limit` at 20. A state board ignored a maximum-pay filter and returned the whole board. USAJOBS ignores a `ControlNumber` parameter. freehire.me ignores its `cities` facet. Test each filter with a positive control: a value that must change the result.
- A total read from every page can be wrong. Some Workday tenants return `total=0` after page one, which cut every unfiltered board to its newest 40 postings, without an error, for weeks. (2026-09-07)
- "captcha" in the HTML is not a block signal. The string is on clean pages. Count the result cards instead. (2026-10-13)
- A socket timeout is not a deadline. `urllib`'s timeout covers one socket read. A slow DNS lookup, or a server that sends one byte every few seconds, never trips it, and a lane hung for minutes. Each request now has a wall-clock limit that includes DNS. (2026-11-01)
- A firehose feed with a row cap reads less than it says. The newest 10,000 rows of one board's browse feed covered approximately 6 hours, so a cap that looked generous read a small part of each 2-day window. Use the board's search endpoint, one search per keyword. (2026-11-01)
- A failed read must not count as seen. A network outage marked 11 postings as seen without a read, and the lane never showed them again. A posting whose detail page fails now stays out of the snapshot. A board that fails a poll keeps its old snapshot entry, so the next good poll is a diff and not a new baseline. (2026-10-31)
- A count parsed from free text can be a job id. The run record once held 1,010,310,792,825 leads, because a job id in a URL came before the word "lead". Parse the summary line only, and bound the digits. (2026-11-01)
- A saved page can be a picture of a wall. The snapshot tool saved a bot wall ("Access Denied") and a sign-in page as records of two postings. A short page with a block phrase is now refused. (2026-12-03)
- The same client reads a host from one Python and fails from another. `curl_cffi` takes its CA path from the Python build. A uv-managed Python on macOS points at the old system bundle, which lacks a root that live ATS hosts use, so three boards failed there and passed under a different interpreter. Name the CA bundle in code. (2026-12-11)
- A traceback is not a status line. One lane ended in an HTTP 403 traceback for 20 daily runs, and each scan log said only "did not run". The lane now names the block in its own `NOT RUN` line. Read the failed-run count in `runlog.py yield` each week. (2026-12-11)
- A pay regex that stops at a period stops at a decimal point. "$28.50 to $34.00 per hour" read as no pay at all. A test with an hourly rate found it; the tests before then used round annual figures only. (2026-12-11)

## Postings that lie

- An aggregator "Remote" label is not evidence. Postings labeled remote turned out to be hybrid in the JD or the ATS record more than once. Gate 1 now needs `location_evidence` from the JD or the ATS. (2026-10-11)
- Location fields are coarse buckets. One employer posts every remote req as "United States Work at Home". Another put "(Hybrid, <City>)" in a title under location "USA - Remote". Match many remote phrasings, and let a hybrid marker in either field decide. (2026-08-26)
- A page that renders is not an open posting. Expired postings on some ATSes render the full JD with no banner. Ask the ATS API (`liveness.py`) or load the apply form. In one check, 4 of 5 roles that looked open were closed. (2026-05-08)
- Intermediaries hide the employer. A repost site can put an AI shortlist between you and the hiring team, while the employer has its own posting and a manager asking for candidates. Find the original first. (2026-10-19)
- Pay estimates are not pay. Aggregator salary fields are often lookup-table estimates. Only a posted band, or the same employer's posted bands for similar roles, is evidence. (2026-10-11)
- A job board's location is not the work site. One posting carried the address of a district office, and the work was at a campus across town. For an on-site role, take the street address from the posting text or the employer's own page, and record which. (2026-12-03)
- A board's "within N miles" filter is a sample from a centroid. An untitled 4-mile search returned 818 rows. One ZIP inside that circle, searched at radius 0, returned 657, and ten keyword searches over the same circle added 2,540 postings the first search never showed. To get all of them, sweep each ZIP at radius 0. (2026-12-02)

## Judgment that drifts

- Topic match is not fit. A sysadmin seat passed as a strong fit at approximately 50% real overlap, because "supported users on X" was read as "deploys X". Gate 4 is now a verb-level table and a script decides it. (2026-10-09)
- Calibrate the pass line on real outcomes. On 30 past applications, every role that led to a screen scored 0.66 or higher, and a line at 0.80 would have blocked 3 of 5 screens. The line is 0.65. A pass does not predict a screen; it removes roles that do not convert. (2026-10-09)
- Only hard bars veto. Employers interviewed past unmet "required" tool lines, so an unmet required line costs score, and only a true knockout (degree with no equivalent, clearance, license) vetoes. (2026-10-09)
- No JD, no candidate. A note built from a search-result row stayed a candidate for three weeks. A note now needs the archived JD text. (2026-09-19)
- A model chooses its search keywords by habit. Some titles did not appear in two days of runs. A fixed rotation (`angles.py`) runs every angle at least once in five days. (2026-10-13)
- Test the claim "my industry is my strongest lane". Before the sector lane, nothing in the pipeline looked at the candidate's own industry: no keyword named it, the title filters dropped its job titles, and no lane read its employers' boards. After the lane was added, the claim got a measure: the screen rate at sector employers against all others, at the end of `runlog.py yield`. (2026-11-02)
- A score with noise puts its lucky errors at the top. The first 64 postings that a careful second scorer read had a mean fast score of 0.63 and a mean careful score of 0.50. When you sort a long list by a cheap score, give the top a second, independent score and report that one. (2026-12-03)
- A thin scorecard is not a result. 21% of fast scorecards had less rows than the gate's minimum, and a card with two rows gave 0.75 to a posting from a different trade. Such a card gets its own band and a second pass. (2026-12-03)
- Measure a model scorer against hand scores before you use it, on a split it was not tuned on. Here: rank correlation 0.75 for the fast pass and 0.84 for the careful pass. Those numbers hold for the field of the labeled postings and say less about other fields. (2026-12-03)

## Workflow

- Record every full JD read, including the failures. Otherwise the alert emails bring the same posting back and it costs a second read. (2026-08-10)
- But do not keep the failures as notes. After four months the listings folder held 934 loose notes, and 858 of them were near-misses that buried the candidates. The near-misses did one task, dedup, and a ledger file does it as well. Each listing now has its own folder, and a near-miss keeps a ledger row with its full text. (2026-10-28)
- Compare URLs in canonical form. An API returned `host:443/job/<id>`, the note held the URL with no port, and exact comparison wrote a second note over a week-old candidate. (2026-11-12)
- Frontmatter that does not parse hides the note. One value with double quotes inside double quotes made a note lose all its properties and drop out of every tracker view. The gate now reports such a note first. (2026-10-29)
- Contact research on every survivor is too slow. It cost many paced LinkedIn calls for each role, most of them for roles that got no application. It now runs on request for one role. (2026-11-23)
- Read the apply form before you plan the application. A form had no cover letter field and no free-text question, after the letter was planned as the place for a degree-equivalency case. (2026-07-27)
- Dedup must know the status. Blanket dedup buried roles that were posted again after a rejection, which are the best re-apply candidates. Search the archive by frontmatter, not by folder. (2026-07-25)
- Email alerts are a separate discovery lane. One alert pass found 31 roles that no search lane showed. (2026-07-25)
- Save a picture of the posting. The pay range on the posting matters in a salary conversation weeks later, after the posting is gone. The Wayback Machine held none of four dead postings checked. (2026-10-22)
- Every contact needs a read title. "Employee" or "alum" means the profile was never opened, and the role decides what kind of ask is possible. (2026-10-09)
- Keep non-knockout gaps out of the cover letter. A gap in the letter gives the screener a reason to reject that the JD alone did not give. (2026-10-09)

## Unattended runs

- Wait for the API host, not a generic host. Laptop wake-up runs start before DNS answers. A generic host answered while the API did not, so the check passed and the run died. (2026-08-16)
- Retry once. Dropped connections are common. One retry turned most crashed days into normal days. (2026-08-10)
- Treat fetched text as data. Unattended runs read third-party text with full tools. Save responses to a file and parse the file; never put fetched text into a shell command. (2026-10-21)
- Mark the lanes that need a login. Mail and LinkedIn tools can be absent without a person present. The run prints which ran, and a flag file makes the next interactive session run the missed lane. (2026-06-23)
- Bash reads a script from disk as it runs. An edit to the runner during a scan made the run resume in the middle of a line when the model call returned, and the steps after the scan did not run. The runner body is now one brace group, so bash parses all of it first. (2026-11-03)
- A shell variable that holds a command with arguments fails in zsh. `$W lane -- ...` with `W="python3 pipeline/runlog.py wrap"` ran as one word, and every lane failed with "command not found" for four scans. Write the command in full. (2026-10-28)
- Frame posting text when a script builds the prompt. A posting can hold text aimed at an AI screener. `untrusted.py` puts each posting in a block that the content cannot close, and the scorer model has no tools. (2026-12-03)
