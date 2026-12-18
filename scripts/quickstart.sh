#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="066"
SKILL_SLUG="sql-prisma-drizzle-orm-hygiene"
REPO_URL="https://github.com/vbc-official/sql-prisma-drizzle-orm-hygiene.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "ORM Stack" "Prisma (version, adapter) or Drizzle ORM (node-postgres, postgres.js, Neon/HTTP)."
  printf '  - %s: %s\n' "Slow Endpoint or Query Logs" "ORM query logs showing repeated queries or high latency."
  printf '  - %s: %s\n' "Schema Relations" "Prisma schema.prisma or Drizzle schema.ts relation definitions."
  printf '  - %s: %s\n' "Runtime Topology" "Long-lived Node/Bun server vs AWS Lambda/Vercel serverless functions."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Refactored Prisma/Drizzle queries with O(1) query count and explicit column projections."
  printf '%s\n' "2. [ ] Singleton pool and PgBouncer/serverless connection configuration."
  printf '%s\n' "3. [ ] Before/after query-count and latency comparison per endpoint."
  printf '%s\n' "4. [ ] Verification that all raw SQL uses parameterized tagged templates."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
