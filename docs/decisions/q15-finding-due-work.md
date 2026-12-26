# Finding due work (Q15)

## What was proposed

- **Ask every 200 ms,** and at once after a change made by the service itself (chosen).
- **Sleep until the next known moment,** 5 s at most, and wake up at every change.

## What we will do

One loop asks PostgreSQL which schedules are due and which occurrences may start. It asks again after 200 ms, or at once when something has changed that can allow a start: a due time was accepted, a result was saved, a place became free, or a schedule was resumed.

- **There is one loop, and it does one pass at a time.** Any number of wake-ups during a pass lead to one more pass. A change during a pass is never lost.
- **Work that is due but can't start causes no extra passes.** It waits for a change or for the next 200 ms.
- **The loop doesn't search finished runs.** Unfinished work has its own small index. Only the end of the run before is looked up, because the order depends on it.
- Once the service has noticed that the database is away or ownership is uncertain, nothing is accepted or started. Once the service begins to stop, the loop ends (Q08-2).
- **200 ms is how often the service asks. It is no promise about when a command starts.**

Rules about accepting, order, skipping, retries, recovery and overlap stay as they are. The loop only decides when to look, and every decision is made again in the database.

## Why

The lead engineer approved the simple loop and required that wake-ups are neither lost nor turned into a busy loop.

The team's analysis:

| | Every 200 ms | Until the next known moment |
|---|---|---|
| CPU at rest, 1,000 schedules: PostgreSQL / service | 1.18 % / 1.35 % of a core | **0.29 % / 0.36 %** |
| CPU with 20 starts per second | **6.3 % / 12.1 %** | 8.1 % / 15.8 % |
| Start after the due time, median / longest | 116 / 226 ms | **9 / 21 ms** |
| If a wake-up is forgotten in the code | **Up to 200 ms late** | Up to 5 s late |

- The second option saves about 1 % of a core at rest, and costs about 75 more lines and a kind of mistake that is hard to notice.
- 200,000 finished runs raise the load of PostgreSQL from 1.14 to 1.31 %.
- The 47 % of the prototype in Q06 came from asking every 50 ms with a new connection each time.

Details: [evidence](../evidence/q15-finding-work/README.md).

**Limitations we accept:** a start is typically 0.1 s late. Measured with up to 1,000 schedules, on one machine with Docker Desktop.

## How it will be checked

| Check | Defect it must catch |
|---|---|
| All places are taken and more work is due. The number of transactions in PostgreSQL stays near that of an idle service | A loop that asks again at once as long as something is due |
| A place becomes free while others wait. The next command starts clearly before the next regular look, again and again | A forgotten wake-up |
