# Triage queue design

## Data structure

`TriageQueue` uses three `collections.deque` instances, one for each fixed triage level. Enqueue appends to the tail of the corresponding deque, and dequeue/peek inspect levels in priority order (1, then 2, then 3) and operate on the head of the first nonempty deque. This gives constant-time append and head removal while keeping FIFO order naturally within each priority level. A newly enqueued level-1 patient therefore goes before any waiting level-2 or level-3 patient without re-sorting existing entries.

A single deque cannot directly provide priority ordering while retaining FIFO within each level. A sorted list could express the ordering, but inserting patients requires shifting/repositioning entries and can take linear time. Separate deques match the three fixed priority classes and avoid that cost. `list_queue()` traverses the deques in priority order and returns a new list; `stats()` reports each deque's length, including zero counts.

## Concurrent workers

The current CLI is single-threaded and does not claim thread safety. In a multi-worker service, enqueue and dequeue must synchronize access to the shared queue using the same lock (or equivalent atomic transaction). For dequeue, the worker must hold that lock while it checks priority levels and removes the head of the first nonempty deque as one indivisible operation. The patient is removed before the worker reports or hands off that patient. Thus a second worker cannot observe and remove the same head, and a concurrent critical-patient enqueue cannot interleave between choosing a level and removing its patient. The enqueue append must also occur under the synchronization mechanism so the shared state remains consistent.
