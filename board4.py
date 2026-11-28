import sqlite3
db = "/home/c03rad0r/.hermes/kanban/boards/hermes-for-friends/kanban.db"
conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
conn.row_factory = sqlite3.Row
r = conn.execute("select * from tasks where id='t_f3100972'").fetchone()
for k in r.keys():
    v = r[k]
    if k in ("body","result") and v:
        print(f"--- {k} ---")
        print(v)
        print()
    elif k not in ("body","result"):
        print(f"{k} = {v}")
print("="*80)
print("COMMENTS:")
for c in conn.execute("select author,created_at,body from task_comments where task_id='t_f3100972' order by created_at").fetchall():
    print(f"[{c['created_at']}] {c['author']}: {c['body'][:1500]}")
    print()
print("EVENTS:")
for e in conn.execute("select kind,created_at,substr(coalesce(data,''),1,300) as d from task_events where task_id='t_f3100972' order by created_at desc limit 15").fetchall():
    print(f"[{e['created_at']}] {e['kind']}: {e['d']}")
