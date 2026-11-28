import sqlite3
db = "/home/c03rad0r/.hermes/kanban/boards/hermes-for-friends/kanban.db"
conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
conn.row_factory = sqlite3.Row
for tid in ["t_b83c56d0", "t_edc435ec", "t_fed0231f"]:
    r = conn.execute("select id,title,status,assignee,body from tasks where id=?", (tid,)).fetchone()
    print("="*100)
    if not r:
        print(tid, "NOT FOUND"); continue
    print(f"{r['id']} | {r['status']} | {r['assignee']} | {r['title']}")
    print(r['body'] or "(no body)")
    print()
