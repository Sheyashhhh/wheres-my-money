"""Real travel-claim event log -> where the time goes, and what each fix would be worth.

Data: BPI Challenge 2020, "Travel Permit Data", TU Eindhoven, CC BY-NC 4.0, doi 10.4121/uuid:db35afac-2133-40f3-a565-2dc77a9329a3
"""
import gzip, json, os, sys
import xml.etree.ElementTree as ET
from pathlib import Path
import duckdb, pandas as pd

HERE = Path(__file__).parent
LOG = Path(os.environ.get("CLAIMS_LOG", HERE / "data/PermitLog.xes.gz"))


def read(path):
    rows = []
    for _, el in ET.iterparse(gzip.open(path)):
        if not el.tag.endswith("trace"):
            continue
        case = next(a.get("value") for a in el if a.get("key") == "concept:name")
        for i, ev in enumerate(e for e in el if e.tag.endswith("event")):
            d = {a.get("key"): a.get("value") for a in ev}
            rows.append((case, i, d["concept:name"], d.get("org:role"), d["time:timestamp"]))
        el.clear()
    df = pd.DataFrame(rows, columns=["case_id", "seq", "activity", "role", "ts"])
    df["ts"] = pd.to_datetime(df.ts, utc=True).dt.tz_localize(None)
    return df


def build(events):
    con = duckdb.connect()
    con.register("raw_events", events)
    con.execute((HERE / "model.sql").read_text())
    return con


def main():
    con = build(read(LOG))
    q = lambda s: con.execute(s).df().to_dict("records")
    out = {"totals": q("SELECT * FROM totals")[0], "waits": q("SELECT * FROM waits"), "rework": q("SELECT * FROM rework"),
           "reminders": q("SELECT * FROM late_paperwork")[0], "whatif": q("SELECT * FROM whatif ORDER BY days_saved_per_claim DESC"),
           "paths": q("SELECT * FROM paths LIMIT 12"), "weekday": q("SELECT * FROM payday")}
    (HERE / "results/results.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    sys.exit(main())
