"""Claims small enough to time by hand."""
import sys
from pathlib import Path
import pandas as pd, pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build

S, A, F, P = "Declaration SUBMITTED by EMPLOYEE", "Declaration APPROVED by ADMINISTRATION", "Declaration FINAL_APPROVED by SUPERVISOR", "Payment Handled"
R1, R2 = "Declaration REJECTED by ADMINISTRATION", "Declaration REJECTED by EMPLOYEE"


def case(cid, *steps):
    return [(cid, i, a, None, pd.Timestamp("2018-01-01") + pd.Timedelta(days=d)) for i, (a, d) in enumerate(steps)]


@pytest.fixture
def con():
    rows = case("clean", ("End trip", 0), (S, 2), (A, 3), (F, 5), (P, 9)) \
        + case("bounced", ("End trip", 0), (S, 20), (R1, 21), (R2, 22), (S, 25), (A, 26), (F, 30), (P, 31)) \
        + case("two payments", ("End trip", 0), (S, 1), (F, 2), (P, 3), (P, 4)) \
        + case("never paid", ("End trip", 0), (S, 1))
    return build.build(pd.DataFrame(rows, columns=["case_id", "seq", "activity", "role", "ts"]))


def test_stages_add_up(con):
    got = {r[0]: r[1:] for r in con.execute("SELECT case_id, d_traveller, d_rework, d_approval, d_payment FROM timed").fetchall()}
    assert got == {"clean": (2, 0, 3, 4), "bounced": (20, 5, 5, 1)}


def test_a_bounce_counts_once(con):
    assert con.execute("SELECT rejections FROM claims WHERE case_id = 'bounced'").fetchone()[0] == 1


def test_whatif_by_hand(con):
    got = dict(con.execute("SELECT change, days_saved_per_claim FROM whatif").fetchall())
    assert got["File within 14 days of getting home"] == pytest.approx(3)     # (0 + 6) / 2
    assert got["Pay within 1 day of approval"] == pytest.approx(1.5)          # (3 + 0) / 2
    assert got["Catch mistakes before submitting"] == pytest.approx(2.5)      # (0 + 5) / 2
