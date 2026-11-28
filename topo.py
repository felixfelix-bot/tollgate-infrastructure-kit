import subprocess
def g(*a):
    return subprocess.run(["git","-C","/home/c03rad0r/tollgate-infrastructure-kit"]+list(a),capture_output=True,text=True).stdout.strip()
for ref in ["784c078","9785ede","362cd9d","c31a92c","86dc4ff","7f8de60","feat/wot-sync-retarget","b7f4d58","origin/feat/wot-sync-retarget"]:
    out = g("rev-parse","--verify",ref+"^{commit}") or "MISSING"
    print(f"{ref:34s} -> {out}")
print()
print("ancestor tests (rc==0 means is-ancestor):")
pairs = [("86dc4ff","784c078"),("9785ede","784c078"),("9785ede","feat/wot-sync-retarget"),
         ("784c078","feat/wot-sync-retarget"),("7f8de60","784c078"),("362cd9d","feat/wot-sync-retarget")]
for a,b in pairs:
    r = subprocess.run(["git","-C","/home/c03rad0r/tollgate-infrastructure-kit","merge-base","--is-ancestor",a,b],capture_output=True,text=True)
    print(f"  {a} ⊂ {b}: rc={r.returncode}")
print()
print("branches containing 9785ede:", g("branch","-a","--contains","9785ede"))
print("branches containing 784c078:", g("branch","-a","--contains","784c078"))
print()
print("local branches (primary):")
print(g("branch","-vv"))
