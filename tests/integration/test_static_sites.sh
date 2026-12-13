#!/usr/bin/env bash
set -euo pipefail

VPS="${1:?Usage: $0 <user@host> <base_domain>}"
DOMAIN="${2:?Usage: $0 <user@host> <base_domain> [static_dir]}"
STATIC_DIR="${3:-/srv/tollgate}"

echo "Testing static site deployments on $VPS ($DOMAIN)..."
PASS=0
FAIL=0
SKIP=0

pass() { echo "OK ($1)"; PASS=$((PASS + 1)); }
fail() { echo "FAIL ($1)"; FAIL=$((FAIL + 1)); }
skip() { echo "SKIP ($1)"; SKIP=$((SKIP + 1)); }

http_code() {
    curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$1" || echo "000"
}

test_static_site() {
    local name="$1" url="$2" response
    echo -n "  [$name] $url ... "
    response=$(http_code "$url")
    if [[ "$response" == "200" ]]; then pass "HTTP $response"; else fail "HTTP $response, expected 200"; fi
}

test_spa_fallback() {
    local name="$1" url="$2" response
    echo -n "  [$name] SPA fallback $url ... "
    response=$(http_code "$url")
    if [[ "$response" == "200" ]]; then pass "HTTP $response"; else fail "HTTP $response, expected 200"; fi
}

test_path_serving() {
    local name="$1" base="$2" path="$3" response
    echo -n "  [$name] path $path ... "
    response=$(http_code "$base$path")
    if [[ "$response" == "200" ]]; then pass "HTTP $response"; else fail "HTTP $response, expected 200"; fi
}

test_bundle_freshness() {
    local name="$1" url="$2" subdir="$3" html bundle served newest
    echo -n "  [$name] bundle freshness $url ... "
    html=$(curl -s --max-time 20 "$url" || true)
    bundle=$(grep -o '/static/js/main\.[a-f0-9]*\.js' <<<"$html" | head -n1 || true)
    if [[ -z "$bundle" ]]; then
        fail "no /static/js/main.<hash>.js reference in served index"
        return
    fi
    served=$(basename "$bundle")
    newest=$(ssh -o ConnectTimeout=15 "$VPS" \
        "ls -1t '$STATIC_DIR/$subdir/static/js/' 2>/dev/null | grep -E '^main\.[a-f0-9]+\.js$' | head -n1" || true)
    if [[ -z "$newest" ]]; then
        fail "no built main.*.js on host under $STATIC_DIR/$subdir"
    elif [[ "$served" == "$newest" ]]; then
        pass "served $served is newest on host"
    else
        fail "served $served but newest on host is $newest"
    fi
}

test_mirror() {
    local name="$1" url="$2" subdir="$3" meta
    echo -n "  [$name] mirror $url ... "
    meta=$(ssh -o ConnectTimeout=15 "$VPS" \
        "test -f '$STATIC_DIR/$subdir/MIRROR.meta.json' && echo yes || echo no" 2>/dev/null || echo no)
    if [[ "$meta" != "yes" ]]; then
        skip "mirror not deployed (MIRROR.meta.json absent) — not enabled"
        return
    fi
    local response
    response=$(http_code "$url")
    if [[ "$response" == "200" ]]; then
        pass "HTTP $response, MIRROR.meta.json present"
    else
        fail "HTTP $response, expected 200 (mirror is deployed)"
    fi
}

test_static_site "release-explorer" "https://releases.$DOMAIN/"
test_static_site "awesome-tollgate" "https://awesome.$DOMAIN/"
test_spa_fallback "release-explorer" "https://releases.$DOMAIN/nonexistent-route"
test_spa_fallback "awesome-tollgate" "https://awesome.$DOMAIN/nonexistent-route"
test_path_serving "release-explorer" "https://$DOMAIN" "/releases/"
test_path_serving "awesome-tollgate" "https://$DOMAIN" "/awesome/"
test_bundle_freshness "release-explorer" "https://releases.$DOMAIN/" "releases"
test_mirror "tollgate-landing" "https://$DOMAIN/tollgate/" "tollgate"

echo
echo "Result: $PASS passed, $FAIL failed, $SKIP skipped"
[[ $FAIL -eq 0 ]]
