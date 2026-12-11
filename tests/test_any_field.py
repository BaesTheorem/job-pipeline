"""The pipeline must serve a search in any field, with or without a home metro.

Each case runs a fresh interpreter under examples/profile.accounting-remote.yaml:
a non-IT candidate, remote only, with a different home sector. A lane that
holds an IT assumption or needs a metro fails here.
"""

import os
import subprocess
import sys

import pytest
from conftest import REPO

PROFILE = REPO / "examples" / "profile.accounting-remote.yaml"
ENV = {**os.environ, "JOB_PIPELINE_PROFILE": str(PROFILE), "JOB_COMP_FLOOR": "", "JOB_ONSITE_FLOOR": ""}


def run(code: str) -> str:
    p = subprocess.run([sys.executable, "-c", code], cwd=REPO / "pipeline", env=ENV,
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-2000:]
    return p.stdout


@pytest.mark.parametrize("module", [
    "aggregator", "angles", "boards", "comp_floors", "dice", "freehire", "hiringcafe", "indeed",
    "jobspy_lane", "listings", "liveness", "moreboards", "nearby", "nearby_report", "nicheboards",
    "note_link", "oraclehcm", "runlog", "sector", "untrusted", "usajobs", "workday"])
def test_lane_imports_under_a_remote_only_non_it_profile(module):
    run(f"import {module}")


def test_title_filter_follows_the_profile():
    out = run("import jobprofile as P\n"
              "k, d = P.title_re('keep'), P.title_re('drop')\n"
              "print(bool(k.search('Staff Accountant')), bool(k.search('Fund Accountant II')),\n"
              "      bool(k.search('Security Analyst')), bool(d.search('Senior Accountant')), P.has_metro())")
    assert out.split() == ["True", "True", "False", "True", "False"]


def test_sector_follows_the_profile():
    out = run("import sector\n"
              "print(sector.name(), sector.in_sector('Riverbend Community Foundation'),\n"
              "      sector.in_sector('Acme Staffing Association'), sector.tag('Riverbend Community Foundation'))")
    assert out.split(maxsplit=3) == ["nonprofit", "True", "False", "[NONPROFIT]\n"]


def test_angles_print_commands_for_this_field():
    out = run("import sys, tempfile, jobprofile as P\n"
              "P.state_dir = lambda: __import__('pathlib').Path(tempfile.mkdtemp())\n"
              "import angles\n"
              "angles.STATE = P.state_dir() / 'angles-used.json'\n"
              "sys.argv = ['angles.py', 'next']\n"
              "angles.main()")
    assert "accountant" in out.lower() or "bookkeeper" in out.lower() or "payroll" in out.lower()


def test_doctor_passes():
    p = subprocess.run([sys.executable, "doctor.py"], cwd=REPO / "pipeline", env=ENV, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout[-2000:]
