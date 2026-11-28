import subprocess, json, os
R = "/home/c03rad0r/tollgate-infrastructure-kit"
def g(*a):
    p = subprocess.run(["git","-C",R]+list(a),capture_output=True,text=True)
    return (p.stdout or p.stderr).strip()

print("### origin/main defaults image lines:")
print(g("show","origin/main:ansible/roles/hermes_tenants/defaults/main.yml").split("\n")[:4])
print()
print("### diff --stat origin/main..local main (role dir):")
print(g("diff","--stat","origin/main","main","--","ansible/roles/hermes_tenants"))
print()
print("### origin/main role file list count:", len(g("ls-tree","-r","--name-only","origin/main","--","ansible/roles/hermes_tenants").split("\n")))
print("### local main role file list count:", len(g("ls-tree","-r","--name-only","main","--","ansible/roles/hermes_tenants").split("\n")))
print()
print("### playbook 45 image pin on origin/main:")
print([l for l in g("show","origin/main:ansible/playbooks/45-multi-tenant-hermes.yml").split("\n") if "hermes_tenants_image" in l or "name:" in l][:12])
print()
print("### origin/main last 8 commits:")
print(g("log","--oneline","-8","origin/main"))
print()
# repo registry
for p in ["/home/c03rad0r/.hermes/state/fleet/repo_registry.json","/home/c03rad0r/.hermes/state/repo_registry.json"]:
    if os.path.exists(p):
        print("### registry:", p)
        d = json.load(open(p))
        s = json.dumps(d)
        for k in (d.keys() if isinstance(d,dict) else []):
            pass
        import re
        # find entries mentioning tollgate-infrastructure-kit
        def walk(o, path=""):
            if isinstance(o, dict):
                j = json.dumps(o)
                if "tollgate-infrastructure-kit" in j and len(j) < 4000:
                    print(path, j[:1200]); return
                for k2,v in o.items():
                    walk(v, path+"/"+str(k2))
            elif isinstance(o, list):
                for i,v in enumerate(o):
                    walk(v, path+f"[{i}]")
        walk(d)
