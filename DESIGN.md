# Design Notes: Triage Queue Manager

## Data Structure Choice: Three Separate Deques

### Why Three Deques?

The implementation uses one `deque` per triage level (1, 2, 3), rejecting the other candidates:

**Rejected: Single Deque**
- A single `deque` offers only FIFO, with no notion of priority levels.
- To preserve priority, every insertion would require scanning for the correct position, or the data structure would need external sorting.
- Operation costs: O(n) enqueue (find position), O(1) dequeue, O(1) peek, O(n) list.
- Not defensible for a queue that explicitly must reorder on critical arrivals.

**Rejected: Fully Sorted List**
- Keeping a single list sorted by (level, arrival_time) is correct but wasteful.
- Every insertion triggers a re-sort or linear scan to find the slot: O(n).
- Dequeue becomes O(n) if implemented with `list.pop()` on arbitrary indices.
- If re-sorting on every insertion, peak operation costs O(n log n).

**Rejected: Heapq with (Level, Counter, Patient)**
- Technically correct: use `heapq` on tuples (triage_level, insertion_counter, patient_object).
- Heaps correctly prioritize by level and break ties by insertion order.
- Operation costs: O(log n) enqueue, O(log n) dequeue, O(1) peek (but doesn't modify heap), O(n log n) list (must heapify a copy).
- Drawback: The heap itself is not iterable in priority order. `list_queue()` requires extracting all items (breaking the heap) or copying and heapifying, then restoring.
- More memory overhead per patient (heap internal structure vs. simple deque).

**Three Deques: Chosen**
- **Enqueue**: O(1). Append to the deque for the patient's triage level. No scanning or sorting.
- **Dequeue**: O(1) amortized. Check level 1, then 2, then 3 for the first non-empty deque, then `popleft()`. The check sequence is constant-time (3 comparisons).
- **Peek**: O(1). Check level 1, then 2, then 3, return `deque[0]` without removal.
- **List**: O(n). Concatenate all three deques in order. No reordering or heap operations needed.
- **Stats**: O(1). Sizes are maintained automatically by the deques.

### Semantic Clarity
Three deques naturally express the domain model: "level 1 is completely separate from level 2, which is separate from level 3." The iteration order through the levels is deterministic and matches the medical priority scheme. Code readers immediately understand why level 1 is checked first.

### Handling Priority Arrivals
When a critical patient (level 1) arrives while level-2 and level-3 patients wait:
1. `enqueue()` appends them to `deques[1]`.
2. `dequeue()` checks `deques[1]` first on the next call and finds them.
3. No re-sorting of level-2 or level-3 patients occurs.
4. FIFO within level 1 is preserved: level-1 patients are called in arrival order.

This is O(1) and atomic at the data-structure level (no secondary passes needed).

---

## Concurrent Mutation

### The Problem
Two workers operate the queue simultaneously:
- Worker A reads the queue, sees a patient at the front, and prepares to call their name.
- At the same instant, Worker B enqueues a critical patient.
- Worker A then removes the patient they read.

**Naive approach (broken):** Worker A calls `peek()`, gets the patient, then later calls `dequeue()`. Between those calls, Worker B enqueues a level-1 patient. Worker A's `dequeue()` still removes the patient A peeked at (which is no longer correct to remove next). Result: a level-2 or level-3 patient is called before the level-1 patient.

### The Fix: Make Removal Atomic
The solution is to never separate "read the next patient" from "claim them for processing." Instead:
1. `dequeue()` performs both the read and removal in a single atomic operation on the data structure.
2. Worker A calls `dequeue()`, which atomically removes the patient from the queue and returns them.
3. If Worker B enqueues a critical patient *before* `dequeue()` completes, the critical patient is added after the previous queue state is captured, so they will be next.
4. If Worker B enqueues *after* `dequeue()` completes, the critical patient joins the queue, and the next `dequeue()` will find them first (they are level 1).

### Implementation in Three Deques
In Python's GIL-bound single-threaded context, `deques[1].popleft()` is atomic at the bytecode level. In a true multithreaded system (without the GIL, or in another language), you would protect the entire `dequeue()` method with a lock:

```python
def dequeue(self) -> Patient:
    with self._lock:
        for level in [1, 2, 3]:
            if self._queues[level]:
                return self._queues[level].popleft()
        raise EmptyQueueError(...)
```

The lock ensures that the "check which level has a patient" and the "remove them" steps happen without interruption. No other worker can call `enqueue()` or `dequeue()` between the check and the removal.

**Why this works:**
- If Worker B tries to `enqueue()` while Worker A holds the lock in `dequeue()`, Worker B waits.
- Worker A completes the atomic removal.
- Worker B acquires the lock and `enqueue()` the critical patient.
- The next `dequeue()` will find them first because they are level 1.

There is no "read then remove" gap; the removal itself is the atomic claim, and no other worker can interfere.
