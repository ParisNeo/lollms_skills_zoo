---
name: sql-optimization-mastery
description: Comprehensive guide to analyzing and optimizing SQL query performance. Use when debugging slow queries, designing database schemas, or establishing performance standards.
---

# SQL Optimization Mastery

Transform slow queries into fast ones through systematic analysis and proven optimization techniques.

## The Optimization Mindset

1. **Measure first** - Never optimize without baseline metrics
2. **Understand the data** - Cardinality, distribution, and growth patterns matter
3. **Think in sets** - Avoid row-by-row processing
4. **Index strategically** - Indexes are not free
5. **Question assumptions** - The obvious fix isn't always the right one

## Performance Analysis Toolkit

### Execution Plan Analysis

```sql
-- PostgreSQL
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT * FROM orders WHERE customer_id = 123;

-- MySQL
EXPLAIN ANALYZE
SELECT * FROM orders WHERE customer_id = 123;

-- SQL Server
SET STATISTICS IO, TIME ON;
SELECT * FROM orders WHERE customer_id = 123;
```

### Key Metrics to Examine

| Metric | What It Tells You |
|--------|-------------------|
| **Seq Scan vs Index Scan** | Whether indexes are being used |
| **Rows examined vs returned** | Selectivity efficiency |
| **Buffers hit vs read** | Cache effectiveness |
| **Execution time** | Actual performance |
| **Rows estimated vs actual** | Statistics accuracy |

### Finding Slow Queries

```sql
-- PostgreSQL: Enable pg_stat_statements
SELECT query, calls, mean_time, total_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;

-- MySQL: Slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1; -- seconds

-- SQL Server: Query Store
SELECT TOP 10 
    qs.avg_duration / 1000 as avg_ms,
    qt.text
FROM sys.query_store_query_text qt
JOIN sys.query_store_query q ON qt.query_text_id = q.query_text_id
JOIN sys.query_store_plan p ON q.query_id = p.query_id
JOIN sys.query_store_runtime_stats qs ON p.plan_id = qs.plan_id
ORDER BY qs.avg_duration DESC;
```

## Index Optimization

### Index Types & When to Use

| Type | Best For | Avoid When |
|------|----------|------------|
| B-Tree | Equality, range queries | Low cardinality columns |
| Hash | Exact equality only | Range queries needed |
| GIN/GiST | Full-text, arrays, JSON | Simple equality |
| Partial | Subset of rows | Full table queries |
| Covering | Index-only scans | Wide tables, many columns |

### Composite Index Column Order

```sql
-- Rule: Equality columns first, then range columns
-- Query: WHERE status = 'active' AND created_at > '2024-01-01'

-- GOOD
CREATE INDEX idx_orders_status_created ON orders(status, created_at);

-- BAD (range column first)
CREATE INDEX idx_orders_created_status ON orders(created_at, status);
```

### Index Selectivity

```sql
-- Check column cardinality
SELECT 
    COUNT(DISTINCT status) as status_count,
    COUNT(*) as total_rows,
    COUNT(DISTINCT status)::float / COUNT(*) as selectivity
FROM orders;

-- Selectivity < 5% usually benefits from index
-- Selectivity > 20% often better with seq scan
```

### Covering Indexes

```sql
-- Query needs: id, name, email
-- Instead of fetching from table:

CREATE INDEX idx_users_covering 
ON users(status) 
INCLUDE (id, name, email);

-- Now index-only scan possible
```

## Query Rewriting Patterns

### Avoid SELECT *

```sql
-- BAD: Fetches unnecessary columns
SELECT * FROM orders WHERE customer_id = 123;

-- GOOD: Fetch only what you need
SELECT id, total, status FROM orders WHERE customer_id = 123;
```

### Optimize JOINs

```sql
-- BAD: Implicit join (harder to read/optimize)
SELECT * FROM orders o, customers c
WHERE o.customer_id = c.id;

-- GOOD: Explicit join
SELECT o.*, c.name 
FROM orders o
JOIN customers c ON o.customer_id = c.id;

-- BETTER: Join order matters (smaller table first in some DBs)
SELECT o.*, c.name
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE c.status = 'active';
```

### Subquery vs JOIN

```sql
-- Often equivalent, but JOIN usually faster
-- Subquery version
SELECT * FROM orders
WHERE customer_id IN (SELECT id FROM customers WHERE status = 'active');

-- JOIN version (usually preferred)
SELECT o.* FROM orders o
JOIN customers c ON o.customer_id = c.id
WHERE c.status = 'active';

-- EXISTS for existence checks (stops at first match)
SELECT * FROM customers c
WHERE EXISTS (
    SELECT 1 FROM orders o 
    WHERE o.customer_id = c.id 
    AND o.total > 1000
);
```

### Pagination Optimization

```sql
-- BAD: OFFSET gets slower as you go deeper
SELECT * FROM products ORDER BY id LIMIT 20 OFFSET 10000;

-- GOOD: Keyset pagination (cursor-based)
SELECT * FROM products 
WHERE id > 10000  -- last ID from previous page
ORDER BY id 
LIMIT 20;
```

### Aggregation Optimization

```sql
-- BAD: COUNT(*) on large table
SELECT COUNT(*) FROM events;  -- Scans entire table

-- GOOD: Use approximate count for large tables
SELECT reltuples::bigint 
FROM pg_class 
WHERE relname = 'events';

-- BAD: DISTINCT in aggregation
SELECT COUNT(DISTINCT user_id) FROM events;

-- GOOD: Pre-aggregate if possible
CREATE MATERIALIZED VIEW daily_unique_users AS
SELECT date, COUNT(DISTINCT user_id) as unique_users
FROM events
GROUP BY date;
```

## N+1 Query Problem

### Detection

```python
# ORM code that causes N+1
users = User.query.all()  # 1 query
for user in users:
    print(user.orders.count())  # N queries!
```

### Solutions

```python
# Eager loading (SQLAlchemy)
users = User.query.options(joinedload(User.orders)).all()

# Or select_related (Django)
users = User.objects.prefetch_related('orders').all()

# Raw SQL with JOIN
SELECT u.*, COUNT(o.id) as order_count
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id;
```

## Schema Design for Performance

### Normalization vs Denormalization

| Approach | When to Use |
|----------|-------------|
| **Normalized** | OLTP, data integrity critical, frequent updates |
| **Denormalized** | OLAP, read-heavy, reporting queries |

### Partitioning

```sql
-- Range partitioning by date
CREATE TABLE events (
    id SERIAL,
    created_at TIMESTAMP,
    data JSONB
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2024 PARTITION OF events
    FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

CREATE TABLE events_2025 PARTITION OF events
    FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');
```

### Appropriate Data Types

```sql
-- BAD: Using TEXT for everything
CREATE TABLE users (
    id TEXT,           -- Should be INTEGER or UUID
    age TEXT,          -- Should be SMALLINT
    balance TEXT,      -- Should be DECIMAL
    created_at TEXT    -- Should be TIMESTAMP
);

-- GOOD: Right-sized types
CREATE TABLE users (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    age SMALLINT CHECK (age >= 0 AND age <= 150),
    balance DECIMAL(19,4),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Database-Specific Optimizations

### PostgreSQL

```sql
-- Analyze table statistics
ANALYZE orders;

-- Vacuum to reclaim space
VACUUM ANALYZE orders;

-- Parallel query tuning
SET max_parallel_workers_per_gather = 4;

-- Work memory for sorts/hashes
SET work_mem = '256MB';
```

### MySQL

```sql
-- Update table statistics
ANALYZE TABLE orders;

-- InnoDB buffer pool (most important setting)
SET GLOBAL innodb_buffer_pool_size = 4294967296; -- 4GB

-- Query cache (MySQL 5.7, removed in 8.0)
SET GLOBAL query_cache_size = 268435456;
```

### SQL Server

```sql
-- Update statistics
UPDATE STATISTICS orders;

-- Rebuild fragmented indexes
ALTER INDEX idx_orders_customer ON orders REBUILD;

-- Query hints (use sparingly)
SELECT * FROM orders WITH (INDEX(idx_orders_customer))
WHERE customer_id = 123;
```

## Monitoring & Maintenance

### Regular Maintenance Tasks

```sql
-- Weekly: Update statistics
ANALYZE;

-- Monthly: Check index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan;

-- Quarterly: Find unused indexes
SELECT * FROM pg_stat_user_indexes
WHERE idx_scan = 0
AND schemaname = 'public';
```

### Key Metrics to Monitor

- Query latency (p50, p95, p99)
- Slow query count
- Cache hit ratio
- Index usage statistics
- Table bloat
- Lock contention

## Optimization Checklist

Before optimizing:
- [ ] Baseline performance measured
- [ ] Execution plan analyzed
- [ ] Data distribution understood
- [ ] Indexes reviewed

During optimization:
- [ ] One change at a time
- [ ] Measure after each change
- [ ] Document what worked

After optimization:
- [ ] Performance verified in production
- [ ] Monitoring alerts updated
- [ ] Runbook updated
- [ ] Team informed of changes