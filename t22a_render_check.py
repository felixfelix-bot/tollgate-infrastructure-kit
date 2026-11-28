#!/usr/bin/env python3
"""Render the tenant compose template in both sidecar modes and validate the
resulting YAML with `docker compose config`, proving it parses as a real
compose file in each branch."""
import subprocess, sys, tempfile, os, json
from pathlib import Path

import jinja2
import yaml

WT = Path("/home/c03rad0r/worktrees/t_f3100972")
TPL = WT / "ansible/roles/hermes_tenants/templates/docker-compose.tenant.yml.j2"
DEFAULTS = WT / "ansible/roles/hermes_tenants/defaults/main.yml"

# Minimal flattening of the role defaults (nested dicts become dotted lookups)
def load_defaults():
    raw = yaml.safe_load(DEFAULTS.read_text())
    return raw

def render(vars_):
    env = jinja2.Environment(undefined=jinja2.StrictUndefined,
                             keep_trailing_newline=True)
    tpl = env.from_string(TPL.read_text())
    # resolve dotted keys for the template's nested accesses
    ctx = dict(vars_)
    for k, v in list(ctx.items()):
        pass
    return tpl.render(**ctx)

def validate(name, text, outdir):
    p = Path(outdir) / f"{name}.yml"
    p.write_text(text)
    # parse with PyYAML first (structure)
    doc = yaml.safe_load(text)
    services = sorted(doc.get("services", {}))
    volumes = sorted(doc.get("volumes", {}))
    r = subprocess.run(["docker", "compose", "-f", str(p), "config", "--quiet"],
                       capture_output=True, text=True)
    return doc, services, volumes, r.returncode, r.stderr.strip()

def main():
    d = load_defaults()
    base = dict(d)
    base.update({
        "tenant_name": "alice",
        "tenant_npub": "",
        "tenant_nsec": "",
        "tenant_zai_api_key": "test-key",
        "tenant_gateway_port": 9000,
        "tenant_health_port": 9100,
    })
    ws = os.environ.get("HERMES_KANBAN_WORKSPACE", "/tmp")
    out = Path(ws) / "evidence-render"
    out.mkdir(parents=True, exist_ok=True)
    # compose needs the env_file to exist to validate
    (out / ".env").write_text("HERMES_NPUB=\nHERMES_NSEC=\nZAI_API_KEY=test\n")
    results = {}
    for mode, enabled in (("sidecar_off_default", False), ("sidecar_on", True)):
        v = dict(base)
        v["hermes_tenants_routstrd_enabled"] = enabled
        v["hermes_tenants_llm_proxy_url"] = "http://routstr:8000"
        text = render(v)
        doc, services, volumes, rc, err = validate(mode, text, out)
        proxy = doc["services"]["hermes-alice"]["environment"]["LLM_PROXY_URL"]
        depends = "depends_on" in doc["services"]["hermes-alice"]
        results[mode] = {
            "services": services,
            "volumes": volumes,
            "llm_proxy_url": proxy,
            "hermes_depends_on": depends,
            "compose_config_rc": rc,
            "compose_config_err": err.splitlines()[:3],
            "sidecar_service_present": any(s.startswith("routstrd-") for s in services),
            "sidecar_volume_present": any(x.startswith("routstrd-") for x in volumes),
        }
        print(f"=== {mode} ===")
        print(json.dumps(results[mode], indent=2))
        print(f"--- rendered file: {out/f'{mode}.yml'}")
    print()
    print("RENDER_DIR:", out)

if __name__ == "__main__":
    main()
