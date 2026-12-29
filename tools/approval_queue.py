#!/usr/bin/env python3
"""Approval queue: propose -> approve/reject -> log. Dry-run default.
Koi live account change nahi hota; ye sirf record + gate hai. Stdlib only.
Usage:
  python3 tools/approval_queue.py --file queue.json propose "Pause keyword X" --reason "0 lead"
  python3 tools/approval_queue.py --file queue.json list
  python3 tools/approval_queue.py --file queue.json approve 1 --by owner
  python3 tools/approval_queue.py --file queue.json reject 1 --by owner --reason "abhi nahi"
"""
import argparse, json, os, sys
from datetime import datetime, timezone

def _load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f: data = json.load(f)
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError("queue file kharab hai (items list nahi mili)")
        return data
    return {"items": []}

def _save(path, data):
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)

def _now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")

def propose(path, title, reason=""):
    if not title.strip(): raise ValueError("title khaali nahi ho sakta")
    d = _load(path)
    item = {"id": len(d["items"]) + 1, "title": title, "reason": reason,
            "status": "pending", "created_at": _now(), "decided_by": None,
            "decided_at": None, "decision_reason": ""}
    d["items"].append(item); _save(path, d); return item

def decide(path, item_id, decision, by, reason=""):
    if decision not in ("approved", "rejected"): raise ValueError(decision)
    d = _load(path)
    for it in d["items"]:
        if it["id"] == item_id:
            if it["status"] != "pending":
                raise ValueError(f"item {item_id} pehle se {it['status']} hai")
            it.update(status=decision, decided_by=by, decided_at=_now(),
                      decision_reason=reason)
            _save(path, d); return it
    raise ValueError(f"item {item_id} nahi mila")

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file", default="approval-queue.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("propose"); pr.add_argument("title"); pr.add_argument("--reason", default="")
    sub.add_parser("list")
    for name in ("approve", "reject"):
        s = sub.add_parser(name); s.add_argument("id", type=int)
        s.add_argument("--by", required=True); s.add_argument("--reason", default="")
    a = p.parse_args(argv)
    try:
        if a.cmd == "propose":
            it = propose(a.file, a.title, a.reason)
            print(f"Proposed #{it['id']}: {it['title']} [pending — dry run, kuch live nahi hua]")
        elif a.cmd == "list":
            for it in _load(a.file)["items"]:
                print(f"#{it['id']} [{it['status']}] {it['title']} — {it['reason']}")
        else:
            it = decide(a.file, a.id, "approved" if a.cmd == "approve" else "rejected",
                        a.by, a.reason)
            print(f"#{it['id']} {it['status']} by {it['decided_by']}")
    except (ValueError, json.JSONDecodeError) as e:
        print("Error:", e); return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
