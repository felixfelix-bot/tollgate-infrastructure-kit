import sqlite3
db = "/home/c03rad0r/.hermes/kanban/boards/hermes-for-friends/kanban.db"
conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
conn.row_factory = sqlite3.Row
for tid in ["t_f75e5030","t_b83c56d0","t_edc435ec","t_b4866a20","t_73e4b7fe","t_151f8a0a"]:
    r = conn.execute("select id,title,status,assignee,result from tasks where id=?", (tid,)).fetchone()
    if not r:
        print(tid, "NOT FOUND"); continue
    print("="*100)
    print(f"{r['id']} | {r['status']} | {r['assignee']}")
    print("TITLE:", r['title'])
    print("RESULT:")
    print(r['result'] or "(empty)")
    print()
