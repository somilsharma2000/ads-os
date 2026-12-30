"""Scheduler jobs: daily budget check, daily report snapshot, follow-up due,
review due, weekly backup. Run manually or from cron:
  ADSOS_TOKEN=... python3 -m backend.scheduler run-due
  python3 -m backend.scheduler list
Jobs sirf notification/draft banate hain — message khud nahi bhejte.
"""
import json, os, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import budget_guard_x, events, ops
from backend.db import DB

DEFAULT_JOBS = [("budget_check", "daily"), ("daily_report", "daily"),
                ("followup_due", "daily"), ("weekly_backup", "weekly")]

def ensure_jobs(db):
    ops.ensure_tables(db)
    for name, sched in DEFAULT_JOBS:
        db.q("INSERT OR IGNORE INTO jobs(name,schedule) VALUES(?,?)", (name, sched))

def _budget_check(db, cap):
    spent = db.rows("SELECT COALESCE(SUM(amount),0) s FROM spend WHERE date=date('now','localtime')")[0]["s"]
    state, nid = ops.budget_alert(db, spent, cap)
    return {"spent": spent, "cap": cap, "state": state, "notification_id": nid,
            "cross_platform": budget_guard_x.status_from_db(db, cap=cap)}

def _daily_report(db):
    leads = db.rows("SELECT * FROM leads")
    spend = db.rows("SELECT COALESCE(SUM(amount),0) s FROM spend")[0]["s"]
    booked = [l for l in leads if l["booked"]]
    summary = {"leads": len(leads), "qualified": sum(1 for l in leads if (l["score"] or 0) >= 45),
               "bookings": len(booked), "revenue": sum(l["amount"] or 0 for l in booked),
               "spend": spend, "quality": ops.data_quality(db),
               "reconciled": False,
               "source_of_truth": events.metric_labels(reconciled=False),
               "labels": {k: v["label"] for k, v in events.metric_labels().items()}}
    day = datetime.now().date().isoformat()
    ops.notify(db, "report", f"Daily report {day}",
               json.dumps(summary, ensure_ascii=False), "info", f"report-{day}")
    return summary

def _followup_due(db):
    due = ops.due_followups(db)
    if due:
        ops.notify(db, "followup", f"{len(due)} follow-up draft due hain",
                   "Owner approval ke baad hi bhejo. Opt-in bina reactivation nahi.",
                   "info", f"followup-{datetime.now().date().isoformat()}")
    return {"due": len(due)}

def _weekly_backup(db, backup_dir=None):
    backup_dir = backup_dir or os.environ.get("ADSOS_BACKUP_DIR", "data/backups")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = os.path.join(backup_dir, f"adsos-{stamp}.db")
    manifest = ops.backup(db, dest)
    check = ops.verify_backup(dest)
    return {"backup": dest, "sha256": manifest["sha256"][:16], "verify_ok": check["ok"]}

HANDLERS = {"budget_check": lambda db: _budget_check(db, float(os.environ.get("ADSOS_DAILY_CAP", "5000"))),
            "daily_report": _daily_report, "followup_due": _followup_due,
            "weekly_backup": _weekly_backup}

def run_job(db, name):
    ensure_jobs(db)
    if name not in HANDLERS:
        raise ValueError(f"unknown job {name}")
    result = HANDLERS[name](db)
    days = 7 if name == "weekly_backup" else 1
    db.q("UPDATE jobs SET last_run_at=CURRENT_TIMESTAMP,last_result=?,next_run_at=? WHERE name=?",
         (json.dumps(result, ensure_ascii=False)[:1000],
          (datetime.now(timezone.utc) + timedelta(days=days)).isoformat(), name))
    db.log("scheduler", f"job.{name}", json.dumps(result)[:300])
    return result

def run_due(db, now=None):
    ensure_jobs(db)
    now = (now or datetime.now(timezone.utc)).isoformat()
    due = db.rows("SELECT name FROM jobs WHERE enabled=1 AND (next_run_at IS NULL OR next_run_at<=?)", (now,))
    return {j["name"]: run_job(db, j["name"]) for j in due}

if __name__ == "__main__":
    db = DB()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "run-due":
        print(json.dumps(run_due(db), ensure_ascii=False, indent=1))
    elif cmd == "run" and len(sys.argv) > 2:
        print(json.dumps(run_job(db, sys.argv[2]), ensure_ascii=False, indent=1))
    else:
        ensure_jobs(db)
        for j in db.rows("SELECT name,schedule,enabled,last_run_at,next_run_at FROM jobs"):
            print(j)
