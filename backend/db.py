"""SQLite data layer. Stdlib only. DB path from ADSOS_DB env or data/adsos.db"""
import os, sqlite3, threading
_lock = threading.Lock()
SCHEMA = """
CREATE TABLE IF NOT EXISTS leads(
 id INTEGER PRIMARY KEY, client_id TEXT DEFAULT 'default', name TEXT, phone TEXT,
 service_match TEXT, price_accepted TEXT, area_match TEXT, time_ready TEXT,
 notes TEXT, score INTEGER, stage TEXT, reason TEXT, status TEXT DEFAULT 'new',
 booked INTEGER DEFAULT 0, amount REAL DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS spend(
 id INTEGER PRIMARY KEY, client_id TEXT DEFAULT 'default', date TEXT, amount REAL,
 channel TEXT DEFAULT 'google', platform TEXT DEFAULT 'google',
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS approvals(
 id INTEGER PRIMARY KEY, client_id TEXT DEFAULT 'default', title TEXT, detail TEXT,
 status TEXT DEFAULT 'pending', created_at TEXT DEFAULT CURRENT_TIMESTAMP, decided_at TEXT);
CREATE TABLE IF NOT EXISTS competitors(
 id INTEGER PRIMARY KEY, client_id TEXT DEFAULT 'default', name TEXT, price REAL,
 rating REAL, reviews INTEGER, offer TEXT, seen_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS audit_log(
 id INTEGER PRIMARY KEY, actor TEXT, action TEXT, detail TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""
def connect(path=None):
    path = path or os.environ.get("ADSOS_DB", "data/adsos.db")
    if path != ":memory:":
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    # Safe migration: purani DB mein spend.platform nahi hota. Column jodo
    # aur channel se backfill karo; koi row delete/overwrite nahi hoti.
    cols = {r[1] for r in conn.execute("PRAGMA table_info(spend)")}
    if cols and "platform" not in cols:
        conn.execute("ALTER TABLE spend ADD COLUMN platform TEXT")
        cols.add("platform")
    if "platform" in cols:
        conn.execute(
            "UPDATE spend SET platform = CASE "
            "WHEN lower(COALESCE(channel,'')) IN ('google','google_ads','googleads','gads','adwords','search') THEN 'google' "
            "WHEN lower(COALESCE(channel,'')) IN ('meta','meta_ads','facebook','fb','instagram','ig') THEN 'meta' "
            "ELSE 'other' END "
            "WHERE platform IS NULL OR platform = ''")
    conn.commit()
    return conn
class DB:
    def __init__(self, path=None): self.conn = connect(path)
    def q(self, sql, args=()):
        with _lock:
            cur = self.conn.execute(sql, args); self.conn.commit(); return cur
    def rows(self, sql, args=()):
        with _lock: return [dict(r) for r in self.conn.execute(sql, args).fetchall()]
    def log(self, actor, action, detail=""):
        self.q("INSERT INTO audit_log(actor,action,detail) VALUES(?,?,?)",(actor,action,str(detail)[:500]))
