import json
import shutil
from pathlib import Path

import pytest

report = pytest.importorskip("btb.report")
SAMPLE = Path(__file__).parent / "sample_results"
NOT_OPENED = "The unseen years have not been opened yet."


@pytest.fixture
def results(tmp_path):
    shutil.copytree(SAMPLE, tmp_path / "results")
    return tmp_path / "results"


def test_the_page_has_everything_the_brief_asks_for(results, cfg):
    page = report.build_report(results).read_text(encoding="utf-8").lower()
    for needed in ("profit by year", "win rate", "largest drawdown", "target", "loss limit", "trading costs"):
        assert needed in page, needed
    assert all(name in page for name in cfg["factors"])
    assert all(country.lower() in page for country in cfg["data"]["countries"])


def test_the_page_works_offline(results):
    page = report.build_report(results).read_text(encoding="utf-8").lower()
    for outside in ("<script src", "<link ", "@import", 'src="http', "url(http"):
        assert outside not in page, outside


def test_the_page_says_when_the_unseen_years_are_closed(results):
    assert NOT_OPENED not in report.build_report(results).read_text(encoding="utf-8")
    for path in results.glob("unseen*"):
        path.unlink()
    assert NOT_OPENED in report.build_report(results).read_text(encoding="utf-8")


def test_the_page_admits_the_versions_tried_in_planning(results):
    page = report.build_report(results).read_text(encoding="utf-8")
    assert "about a dozen versions" in page and "Sharpe" not in page


def test_the_crash_table_names_the_countries_that_did_worse(results):
    page = report.build_report(results).read_text(encoding="utf-8")
    assert "equal exposure in Japan (−31.1% against −22.2%)." in page and "about 7 events, not 70" in page


def test_numbers_come_from_the_files(results):
    path = results / "train.json"
    data = json.loads(path.read_text())
    data["trades"]["win_rate"] = 0.1234
    path.write_text(json.dumps(data))
    assert "12.3%" in report.build_report(results).read_text(encoding="utf-8")
