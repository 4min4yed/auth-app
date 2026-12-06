#!/usr/bin/env bash
set -euo pipefail



# uncomment when using github secrets instead of args
#: "${API_USER:?API_USER is required}"
#: "${API_PASS:?API_PASS is required}"


login() {
    if [ "$#" -lt 2 ]; then
        echo "Usage: $0 USER PASS" >&2
        exit 1
    fi
    user="$1"
    pass="$2"
    resp=$(curl -sS -X POST "http://127.0.0.1:8000/auth/login" -H "Content-Type: application/json" -d "{\"username\": \"$user\", \"password\": \"$pass\"}")

    token=$(printf '%s' "$resp" | sed -n 's/.*"access_token"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | tr -d '\r')
    tid=$(printf '%s' "$resp" | sed -n 's/.*"tenant_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | tr -d '\r')
    role=$(printf '%s' "$resp" | sed -n 's/.*"role"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | tr -d '\r')

        # echo "token=$token"
        # echo "tid=$tid"
        # echo "role=$role"
    printf '%s\n%s\n%s\n' "$token" "$tid" "$role"
}

mapfile -t response < <(login amin amin)

echo "_________________________RESULTS________________________"
token="${response[0]:-}"
tid="${response[1]:-}"
role="${response[2]:-}"
echo $token
echo $tid
echo $role

resp=$(curl -sS "http://127.0.0.1:8000/promotions/promo203" -H "Authorization: Bearer $token")
echo "$resp"
