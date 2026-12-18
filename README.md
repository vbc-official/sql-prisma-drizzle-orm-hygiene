# Preventing ORM N+1 Queries and Connection Bloat in Prisma/Drizzle (Ngăn chặn Truy vấn N+1 và Phình Kết nối trong Prisma và Drizzle ORM)

> **Category / Danh mục:** Database & SQL Engineering | **Repository:** `vbc-official/sql-prisma-drizzle-orm-hygiene` | **License:** MIT

- **EN:** Audits and refactors Prisma and Drizzle ORM data-access layers to eliminate N+1 query loops, over-fetching, and serverless connection pool exhaustion.
- **VI:** **Ngăn chặn Truy vấn N+1 và Phình Kết nối trong Prisma và Drizzle ORM** - Kiểm tra và tái cấu trúc tầng truy cập dữ liệu Prisma và Drizzle ORM để loại bỏ vòng lặp truy vấn N+1, lấy thừa cột và cạn kiệt connection pool trên serverless.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Preventing ORM N+1 Queries and Connection Bloat in Prisma/Drizzle** (**Ngăn chặn Truy vấn N+1 và Phình Kết nối trong Prisma và Drizzle ORM**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- API endpoints trigger dozens or hundreds of sequential SQL queries per HTTP request.
- Serverless or Node.js services exhaust PostgreSQL connections under moderate concurrency.
- Refactoring slow ORM code that fetches entire rows/relations when only 2-3 columns are needed.

**Sample Prompts (EN / VI):**
- *"Use `sql-prisma-drizzle-orm-hygiene` to execute Preventing ORM N+1 Queries and Connection Bloat in Prisma/Drizzle for my current project."*
- *"Áp dụng skill `sql-prisma-drizzle-orm-hygiene` (Ngăn chặn Truy vấn N+1 và Phình Kết nối trong Prisma và Drizzle ORM) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Preventing ORM N+1 Queries and Connection Bloat in Prisma/Drizzle."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never execute ORM queries inside a JavaScript/TypeScript loop; batch with WHERE id IN (...), SQL joins, or DataLoader.
- Explicitly project only required columns (select) instead of fetching full models and wide text/JSONB blobs.
- Instantiate a single shared ORM/pool client per process (and pair with PgBouncer or Accelerate/HTTP pooling in serverless).

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **ORM Stack** | Prisma (version, adapter) or Drizzle ORM (node-postgres, postgres.js, Neon/HTTP). |
| **Slow Endpoint or Query Logs** | ORM query logs showing repeated queries or high latency. |
| **Schema Relations** | Prisma schema.prisma or Drizzle schema.ts relation definitions. |
| **Runtime Topology** | Long-lived Node/Bun server vs AWS Lambda/Vercel serverless functions. |

**Sample JSON Payload (`input.json`):**
```json
{
  "ORM Stack": "<Prisma (version, adapter) or Drizzle ORM (node-p>",
  "Slow Endpoint or Query Logs": "<ORM query logs showing repeated queries or high >",
  "Schema Relations": "<Prisma schema.prisma or Drizzle schema.ts relati>",
  "Runtime Topology": "<Long-lived Node/Bun server vs AWS Lambda/Vercel >"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Enable Query Logging and Count Queries per Request
  - Enable Prisma query event logging or Drizzle logger: true in staging to count SQL statements per API call.
  - Flag any endpoint executing > 5-10 queries or repeating the same parameterized query.

### Step 2: Eliminate N+1 Queries and Over-Fetching
  - In Prisma, use relationLoadStrategy: 'join' (Prisma 5.8+) or batched include/select, and avoid nested include on unbounded lists.
  - In Drizzle, use SQL-first db.select({ id: ..., name: ... }).from(...).innerJoin(...) or relational query with explicit columns and limits.

### Step 3: Fix Transaction and Batch Write Patterns
  - Replace looped await prisma.item.create(...) with createMany() or Drizzle multi-row .values([...]).
  - Keep interactive transactions (prisma.$transaction(async tx => ...)) short and set explicit timeout/maxWait.

### Step 4: Harden Connection Pool and Singleton Lifecycle
  - Store the PrismaClient / Pool instance on globalThis in dev to prevent hot-reload pool leaks.
  - Configure connection_limit and pool_timeout in DATABASE_URL (or PgBouncer) so total connections stay within DB limits.

### Step 5: Drop to Raw SQL for Complex Analytics
  - Use parameterized $queryRaw (Prisma) or sql`` tagged templates (Drizzle) for window functions, CTEs, and bulk upserts.
  - Verify zero string interpolation ($queryRawUnsafe) is used with user input.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Query Budget Rule: An OLTP list endpoint should execute O(1) queries (typically 1-3) regardless of page size N.
- Projection Rule: Always specify select: { ... } on tables with wide columns (JSONB, vectors, large text).
- SQL Injection Rule: Always use tagged template literals (Prisma.$queryRaw`...` / Drizzle sql`...`), never string concatenation.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Calling await db.user.findUnique(...) inside a .map() loop over 100 orders (101 round trips).
- [!] Creating new PrismaClient() or new Pool() inside request handlers or Next.js route modules without singleton reuse.
- [!] Using Prisma include: { items: true } without take/limit on a relation that can grow to thousands of rows.

### Verification Checklist
- [ ] Refactored Prisma/Drizzle queries with O(1) query count and explicit column projections.
- [ ] Singleton pool and PgBouncer/serverless connection configuration.
- [ ] Before/after query-count and latency comparison per endpoint.
- [ ] Verification that all raw SQL uses parameterized tagged templates.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/sql-prisma-drizzle-orm-hygiene.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\sql-prisma-drizzle-orm-hygiene` (Windows) or `~/.gemini/config/plugins/sql-prisma-drizzle-orm-hygiene` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/sql-prisma-drizzle-orm-hygiene/` into `.agents/skills/sql-prisma-drizzle-orm-hygiene` or `.claude/skills/sql-prisma-drizzle-orm-hygiene`.

### Repository Layout / Cấu trúc tệp
```text
sql-prisma-drizzle-orm-hygiene/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/sql-prisma-drizzle-orm-hygiene/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
