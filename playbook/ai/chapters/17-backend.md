# Backend and data
part: Software
blurb: Python, SQL, APIs, concurrency and the small building blocks every AI service needs.

## Python questions that come up

- **GIL**: in standard Python only one thread runs Python code at a time. Threads still help while waiting on the network. For CPU work use processes, or NumPy and friends, which release the lock. Free-threaded builds exist, but many libraries are still catching up.
- **async**: one thread juggling many waits. Ideal for LLM calls. One blocking call inside it freezes everybody.
- **Mutable default argument**: `def f(x=[])` shares one list across calls. Use `None`.
- **Generator**: produces items one by one, so a 50 GB file fits in memory. It is also how you stream tokens.
- **is versus ==**: same object versus same value.

Calling 1,000 LLM requests without melting the provider:

```python
import asyncio

async def map_limited(fn, items, limit=20):
    gate = asyncio.Semaphore(limit)            # at most 20 in flight
    async def one(x):
        async with gate:
            return await asyncio.wait_for(fn(x), timeout=60)
    return await asyncio.gather(*(one(x) for x in items), return_exceptions=True)
```

`return_exceptions=True` means one failure does not destroy the other 999 results.

## SQL

You will be asked for "top N per group". The answer is a window function:

```sql
-- Latest filing per company, as known on a given date
SELECT * FROM (
  SELECT f.*, ROW_NUMBER() OVER (
           PARTITION BY company_id ORDER BY accepted_at DESC) AS rn
  FROM filings f
  WHERE accepted_at <= DATE '2025-06-30'      -- no peeking at the future
) t WHERE rn = 1;
```

**Index**: a sorted lookup (usually a B-tree) that turns a full scan into a few steps. It speeds reads and slows writes. An index on (a, b) helps filters on `a` or on `a and b`, but not on `b` alone. Use `EXPLAIN ANALYZE` to see what really happens.

**N+1 problem**: one query for a list, then one more per row. Fix with a join or a batch.

**ACID**: all or nothing, always valid, transactions do not trip over each other, and saved means saved.

| Need | Choose |
|---|---|
| Almost everything at first | PostgreSQL |
| Very fast lookups, counters, sessions | Redis |
| Huge write volume with simple keys | Cassandra, DynamoDB |
| Text search | Elasticsearch, OpenSearch, Postgres full text |
| Analytics over billions of rows | BigQuery, Snowflake, ClickHouse |
| Vectors | pgvector first, then a dedicated store |

## Four building blocks

**Rate limiter.** For LLM services, charge by tokens and not only by requests.

{{code:software.py#bucket}}

**Retry with jitter.** Without the randomness, all clients retry at the same moment and knock the service over again. Retry only errors that can pass (timeouts, 429, 503), never a 400, and only if repeating is safe.

{{code:software.py#retry}}

**LRU cache.** Throw away what was used longest ago.

{{code:software.py#lru}}

**Consistent hashing.** Spread keys across servers so that adding one moves few keys. In the lab, going from 4 to 5 servers moved **19%** of keys, against **79%** for plain `hash % n`.

{{code:software.py#ring}}

## APIs

- `GET` reads, `POST` creates, `PUT` replaces, `PATCH` edits, `DELETE` removes.
- 400 your request is bad, 401 who are you, 403 not allowed, 404 not here, 409 conflict, 429 slow down, 500 our fault, 503 try later.
- **Idempotency key**: the client sends a unique ID, so a retried payment happens once.
- **Page with a cursor**, not an offset, for large or changing lists.
- **Stream LLM output** with server-sent events. It is simple, one-way and plain HTTP. Use WebSockets when both sides talk, as with voice.
- **Long jobs**: return 202 and a job ID, do the work in a queue, then poll or send a webhook.

## Testing and shipping

Many fast unit tests, some integration tests, a few end-to-end. For LLM code, test everything around the model with a fake (see Agents) and the model's behaviour with evals.

**Docker**: package the app with its environment. Copy dependency files before source code so rebuilds are quick, run as a non-root user, and pin versions. **Kubernetes** keeps many containers running and replaces dead ones. You rarely need it for a first project.

**Git you must know**: branch, rebase versus merge, `git bisect` to find the commit that broke things, and small pull requests with a clear reason.
