import sqlite3, json, sys
db = "/home/c03rad0r/.hermes/kanban/boards/hermes-for-friends/kanban.db"
conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
conn.row_factory = sqlite3.Row
rows = conn.execute("select id,title,status,assignee,substr(coalesce(result,''),1,300) as res from tasks where title like '%T2.%' or title like '%T1.%' or title like '%hermes%' order by id").fetchall()
for r in rows:
    print(f"{r['id']} | {r['status']:9s} | {r['assignee']} | {r['title'][:95]}")
    if r['res']:
        print(f"    result: {r['res'][:200]!r}")
