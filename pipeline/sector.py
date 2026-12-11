#!/usr/bin/env python3
"""The home sector: the kind of employer where the candidate's experience counts most.

Experience in one industry (a law firm, a hospital system, a school district,
a credit union) is worth more to an employer in the same industry. The
profile's optional `sector` block names that industry, and this module gives
the lanes three things from it:

  titles      sector job titles that a generic keep list misses ("Litigation
              Support Specialist" at a law firm, "Clinical Applications
              Analyst" at a hospital). jobprofile.title_re("keep") adds them,
              so every lane keeps them.
  in_sector   a hint from the employer name, for a tag in lane output and for
              the employer-type funnel in `runlog.py yield`. A hint only:
              name patterns cannot be complete, and `not_employers` removes
              the known false matches ("LLP" also covers accounting firms).
  jd_signals  sector words in JD text, for lanes that read the JD body.

A listing note can settle the question with `home_sector: true` or `false` in
its frontmatter. The funnel reads that field first.

With no `sector` block, every function returns the empty answer and the lanes
print no tag.

INVARIANTS
  * No employer name and no title is hardcoded here; all come from profile.yaml.
  * in_sector never raises on None or an empty name.
"""

from __future__ import annotations

import functools
import re

import jobprofile as P


@functools.lru_cache(maxsize=None)
def _re(key: str) -> re.Pattern[str]:
    return P.alternation(list(P.get(f"sector.{key}", [])), bounded=False)


def configured() -> bool:
    return bool(P.get("sector.employers", []) or P.get("sector.jd_signals", []))


def name() -> str:
    return str(P.get("sector.name", "home sector"))


def in_sector(company: str | None) -> bool:
    """True when the employer name looks like a home-sector employer (a hint, not a fact)."""
    text = company or ""
    return bool(_re("employers").search(text)) and not _re("not_employers").search(text)


def tag(company: str | None, jd: str = "") -> str:
    """' [LAW FIRM]' (the profile's `sector.tag`) for lane output, else ''."""
    label = str(P.get("sector.tag", name().upper()))
    if in_sector(company):
        return f" [{label}]"
    if jd and len(_re("jd_signals").findall(jd)) >= 2:
        return f" [{label}? JD]"
    return ""
