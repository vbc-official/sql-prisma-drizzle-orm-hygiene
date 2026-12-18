#!/usr/bin/env python3
"""Python runner and input validator for sql-prisma-drizzle-orm-hygiene."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "066",
  "slug": "sql-prisma-drizzle-orm-hygiene",
  "title": "Preventing ORM N+1 Queries and Connection Bloat in Prisma/Drizzle",
  "description": "Audits and refactors Prisma and Drizzle ORM data-access layers to eliminate N+1 query loops, over-fetching, and serverless connection pool exhaustion.",
  "category": "Database & SQL Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "ORM Stack",
      "detail": "Prisma (version, adapter) or Drizzle ORM (node-postgres, postgres.js, Neon/HTTP)."
    },
    {
      "field": "Slow Endpoint or Query Logs",
      "detail": "ORM query logs showing repeated queries or high latency."
    },
    {
      "field": "Schema Relations",
      "detail": "Prisma schema.prisma or Drizzle schema.ts relation definitions."
    },
    {
      "field": "Runtime Topology",
      "detail": "Long-lived Node/Bun server vs AWS Lambda/Vercel serverless functions."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Enable Query Logging and Count Queries per Request",
      "actions": [
        "Enable Prisma query event logging or Drizzle logger: true in staging to count SQL statements per API call.",
        "Flag any endpoint executing > 5-10 queries or repeating the same parameterized query."
      ]
    },
    {
      "stepTitle": "Eliminate N+1 Queries and Over-Fetching",
      "actions": [
        "In Prisma, use relationLoadStrategy: 'join' (Prisma 5.8+) or batched include/select, and avoid nested include on unbounded lists.",
        "In Drizzle, use SQL-first db.select({ id: ..., name: ... }).from(...).innerJoin(...) or relational query with explicit columns and limits."
      ]
    },
    {
      "stepTitle": "Fix Transaction and Batch Write Patterns",
      "actions": [
        "Replace looped await prisma.item.create(...) with createMany() or Drizzle multi-row .values([...]).",
        "Keep interactive transactions (prisma.$transaction(async tx => ...)) short and set explicit timeout/maxWait."
      ]
    },
    {
      "stepTitle": "Harden Connection Pool and Singleton Lifecycle",
      "actions": [
        "Store the PrismaClient / Pool instance on globalThis in dev to prevent hot-reload pool leaks.",
        "Configure connection_limit and pool_timeout in DATABASE_URL (or PgBouncer) so total connections stay within DB limits."
      ]
    },
    {
      "stepTitle": "Drop to Raw SQL for Complex Analytics",
      "actions": [
        "Use parameterized $queryRaw (Prisma) or sql`` tagged templates (Drizzle) for window functions, CTEs, and bulk upserts.",
        "Verify zero string interpolation ($queryRawUnsafe) is used with user input."
      ]
    }
  ],
  "rules": [
    "Query Budget Rule: An OLTP list endpoint should execute O(1) queries (typically 1-3) regardless of page size N.",
    "Projection Rule: Always specify select: { ... } on tables with wide columns (JSONB, vectors, large text).",
    "SQL Injection Rule: Always use tagged template literals (Prisma.$queryRaw`...` / Drizzle sql`...`), never string concatenation."
  ],
  "pitfalls": [
    "Calling await db.user.findUnique(...) inside a .map() loop over 100 orders (101 round trips).",
    "Creating new PrismaClient() or new Pool() inside request handlers or Next.js route modules without singleton reuse.",
    "Using Prisma include: { items: true } without take/limit on a relation that can grow to thousands of rows."
  ],
  "checklist": [
    "Refactored Prisma/Drizzle queries with O(1) query count and explicit column projections.",
    "Singleton pool and PgBouncer/serverless connection configuration.",
    "Before/after query-count and latency comparison per endpoint.",
    "Verification that all raw SQL uses parameterized tagged templates."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
