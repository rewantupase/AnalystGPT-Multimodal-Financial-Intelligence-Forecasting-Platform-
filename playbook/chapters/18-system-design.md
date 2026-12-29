# System design
part: Software
blurb: A repeatable 45-minute method, the numbers to remember, and the trade-offs behind each box.

There is no single right answer. They are watching how you handle an unclear problem: do you ask, estimate, choose, and admit the cost of your choice?

## The method

| Minutes | Do | Say something like |
|---|---|---|
| 0 to 7 | Requirements | "Who uses it, what must it do, what can we leave out?" |
| 7 to 11 | Estimate | "That's 1,200 requests a second at peak" |
| 11 to 15 | API and data | "Two endpoints, three tables" |
| 15 to 25 | Draw the simple version | "This works for the first 10,000 users" |
| 25 to 40 | Go deep on two hard parts | "The bottleneck is the feed read" |
| 40 to 45 | Failure, monitoring, next steps | "If the cache dies, here's what happens" |

## Numbers to remember

A day has 86,400 seconds; use 100,000. So **1 million requests a day is about 12 a second**. Peak is perhaps three to five times that.

| Operation | Roughly |
|---|---|
| Read from memory | 100 ns |
| Read from SSD | 100 µs |
| Round trip in one data centre | 0.5 ms |
| Indexed database query | 1 to 10 ms |
| India to US round trip | 200 to 250 ms |
| Embedding call | 20 to 100 ms |
| LLM first token | 0.3 to 2 s |
| LLM full answer | 2 to 30 s |

Look at the last two rows. In AI systems the model is slower than everything else put together, so stream and cache before you fine-tune the database.

**Storage**: 10 million chunks × 768 numbers × 4 bytes = 31 GB of vectors, before the index. That fits on one machine. Doing this sum stops you from designing a cluster you do not need.

## The growth path

```dia
a 0 1 Users
b 1 1 Load balancer
c 2 0 App server
d 2 1 App server
q 2 2 Queue
r 3 0 *Cache
p 3 1 Database|+ read copies
w 3 2 Workers
a > b
b > c
b > d
c > r
d > p
d > q
q > w
w > p
```
caption: Start with one server and one database. Add each other box only when you can name the problem it solves.

| Box | Solves | Costs |
|---|---|---|
| Load balancer | One server is not enough | Servers must hold no state |
| Cache | Same reads repeated | Stale data |
| Read copies | Too many reads | Copies lag behind |
| Queue | Slow work, sudden spikes | Later, not now; duplicates |
| Sharding | Too much data for one machine | Cross-shard queries hurt |
| CDN | Users are far away | Clearing old files |

## Trade-offs you must be able to argue

**Consistency or availability (CAP).** When the network splits, you either refuse some requests or risk giving old answers. Bank balance: refuse. Like count: old is fine.

**Cache-aside**: check cache, otherwise read the database and fill the cache. On write, update the database and then *delete* the cache entry. Guard against a **stampede**, where a popular key expires and thousands hit the database, by letting one request refill it.

**SQL or NoSQL.** Start with SQL. Move when you can name the limit you hit.

**Queue delivery** is usually *at least once*, so messages can repeat. Make the handler idempotent.

**Monolith or microservices.** Start with one well-organised app. Split when separate teams or very different scaling needs force you to. GPU inference is a common first split.

**Push or pull feeds.** Prepare every follower's feed on write (fast reads, terrible for someone with 50 million followers) or build it on read. Real systems do both: push for most, pull for celebrities.

## Worked example: URL shortener

- **Scale**: 100 million new links a month is about 40 a second. Reads at 100 to 1 are about 4,000 a second. Five years is 6 billion links; at 500 bytes each, 3 TB.
- **Key**: 7 characters from 62 symbols gives 3.5 trillion. Use a counter handed out in ranges, then encode it, so there are no collisions. Scramble it if guessable links are a problem.
- **Read path**: cache, then database, then redirect. Use 302 if you want to count clicks, as 301 is cached by browsers.
- **Clicks**: put on a queue and count later. Never slow the redirect.
- **Failure**: if the cache dies, can the database take 4,000 reads a second? With read copies, yes.

> [!say] "How would you scale this to 100 times the traffic?"
> I'd first ask what breaks first. Here reads dominate, so cache hit rate comes before anything else, then read copies. Writes would still be only 4,000 a second, which needs sharding by key at some point, and a random-looking key spreads evenly. I'd load-test to find the real limit before building any of it.
