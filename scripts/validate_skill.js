#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
