# Triage Queue Manager

A terminal-based priority queue system for hospital emergency intake, correctly modeling triage levels and arrival order.

## Features

- **Priority Queue Logic**: Patients are served by triage level (1=critical, 2=urgent, 3=standard), with FIFO ordering within each level
- **Five Core Operations**:
  - Enqueue a patient (name + triage level)
  - Dequeue next patient to be attended
  - Peek at next patient without removing
  - List all waiting patients in attendance order
  - Report current statistics (counts per level)
- **Robust Error Handling**: CLI gracefully handles invalid input and edge cases
- **Clear Architecture**: Patient data class and TriageQueue logic class with clean separation of concerns

## Project Structure

```
triage-queue/
├── triage_queue.py      # Core data model (Patient, TriageQueue)
├── main.py              # CLI interface
├── test_triage_queue.py # Comprehensive test suite (25 tests)
├── DESIGN.md            # Design decisions and concurrency notes
└── README.md            # This file
```

## Running the Program

```bash
python3 main.py
```

The menu allows you to:
1. Add a patient with a name and triage level
2. Call the next patient (dequeue)
3. See who's next without calling them (peek)
4. View everyone waiting in order
5. See statistics (count per level)
6. Exit

## Example Usage

```
=== Triage Queue Manager ===
1. Enqueue a patient
2. Dequeue next patient
3. Peek at next patient
4. List all waiting patients
5. Show queue statistics
6. Exit
===========================
Choose an option (1-6): 1
Patient name: Alice
Triage level (1=critical, 2=urgent, 3=standard): 2
✓ Enqueued Alice (Level 2) at 10:30:45

Choose an option (1-6): 1
Patient name: Bob
Triage level (1=critical, 2=urgent, 3=standard): 3
✓ Enqueued Bob (Level 3) at 10:30:50

Choose an option (1-6): 1
Patient name: Charlie
Triage level (1=critical, 2=urgent, 3=standard): 1
✓ Enqueued Charlie (Level 1) at 10:30:55

Choose an option (1-6): 4

Waiting patients (in order of attention):
  1. Charlie (Level 1, arrived 10:30:55)
  2. Alice (Level 2, arrived 10:30:45)
  3. Bob (Level 3, arrived 10:30:50)
```

## Running Tests

```bash
python3 -m unittest test_triage_queue -v
```

All 25 tests pass, covering:
- Priority queue correctness (level 1 before 2 before 3)
- FIFO ordering within each level
- All five operations
- Edge cases (empty queue, same-level patients, critical arrivals)
- Data structure design and clear responsibilities
- Statistics reporting

## Design Decisions

See [DESIGN.md](DESIGN.md) for:
- Why three separate deques were chosen over alternatives
- Detailed cost analysis (O(1) enqueue/dequeue/peek, O(n) list)
- Concurrency mutation safety and atomic claims
- Thread-safety patterns with locks

## Key Design: Three Deques

The implementation uses one deque per triage level (1, 2, 3):
- **Enqueue**: O(1) — append to the deque for the patient's level
- **Dequeue**: O(1) — check level 1, then 2, then 3, popleft from first non-empty
- **Peek**: O(1) — same check sequence, return first element without removal
- **List Queue**: O(n) — concatenate all three deques in level order
- **Stats**: O(1) — deque lengths

This provides perfect FIFO within each level and natural semantic separation of priorities.

## Edge Cases Handled

✓ Level-1 patient arriving while level-2 and level-3 wait jumps to the front  
✓ Same-level patients preserve strict FIFO order  
✓ Empty queue `dequeue()` and `peek()` raise `EmptyQueueError` (caught in CLI, doesn't crash)  
✓ Invalid input (non-numeric level, level 0/9, empty name, bad menu choice) handled gracefully  

## Requirements Met

1. ✓ Priority queue correctness (level 1 → 2 → 3)
2. ✓ FIFO within same level
3. ✓ All five operations implemented and working
4. ✓ Edge cases handled without crashes
5. ✓ Clear class organization (Patient, TriageQueue, no business logic in main)
6. ✓ Design notes explain data structure choice
7. ✓ Design notes address concurrent mutation
8. ✓ CLI functional and handles bad input

## Author Notes

This project prioritizes correctness and clarity over micro-optimizations. The three-deque design is easy to understand, inherently safe from priority inversions, and matches the domain model (three priority tiers). The CLI never crashes on invalid input, catching all exceptions at the boundary and returning the user to the menu.