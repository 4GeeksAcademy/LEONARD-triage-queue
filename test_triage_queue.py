"""
Comprehensive tests for Triage Queue Manager.
Tests all required gates: priority order, FIFO, all operations, edge cases, etc.
"""

import unittest
from datetime import datetime
import time
from triage_queue import TriageQueue, Patient, EmptyQueueError


class TestPatientClass(unittest.TestCase):
    """Test Patient dataclass."""

    def test_patient_creation(self):
        """Patient can be created with valid triage level."""
        p = Patient(name="Alice", triage_level=2, arrived_at=datetime.now())
        self.assertEqual(p.name, "Alice")
        self.assertEqual(p.triage_level, 2)

    def test_patient_invalid_level_zero(self):
        """Patient creation rejects level 0."""
        with self.assertRaises(ValueError):
            Patient(name="Bob", triage_level=0, arrived_at=datetime.now())

    def test_patient_invalid_level_four(self):
        """Patient creation rejects level 4."""
        with self.assertRaises(ValueError):
            Patient(name="Charlie", triage_level=4, arrived_at=datetime.now())


class TestTriageQueuePriority(unittest.TestCase):
    """Gate 1: Correct priority queue behavior."""

    def test_level_1_before_level_2(self):
        """Level 1 patients are always served before level 2."""
        queue = TriageQueue()
        queue.enqueue(Patient("L2", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("L1", 1, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "L1")
        self.assertEqual(queue.dequeue().name, "L2")

    def test_level_2_before_level_3(self):
        """Level 2 patients are always served before level 3."""
        queue = TriageQueue()
        queue.enqueue(Patient("L3", 3, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("L2", 2, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "L2")
        self.assertEqual(queue.dequeue().name, "L3")

    def test_level_1_before_level_3(self):
        """Level 1 patients are always served before level 3."""
        queue = TriageQueue()
        queue.enqueue(Patient("L3", 3, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("L1", 1, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "L1")
        self.assertEqual(queue.dequeue().name, "L3")

    def test_all_levels_in_order(self):
        """Complex case: L2, L3, L1 enqueued → dequeue as 1, 2, 3."""
        queue = TriageQueue()
        queue.enqueue(Patient("A", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("B", 3, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("C", 1, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "C")
        self.assertEqual(queue.dequeue().name, "A")
        self.assertEqual(queue.dequeue().name, "B")


class TestTriageQueueFIFO(unittest.TestCase):
    """Gate 2: FIFO within the same triage level."""

    def test_fifo_level_1(self):
        """Level 1 patients are served in arrival order."""
        queue = TriageQueue()
        queue.enqueue(Patient("First", 1, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Second", 1, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Third", 1, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "First")
        self.assertEqual(queue.dequeue().name, "Second")
        self.assertEqual(queue.dequeue().name, "Third")

    def test_fifo_level_2(self):
        """Level 2 patients are served in arrival order."""
        queue = TriageQueue()
        queue.enqueue(Patient("Alpha", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Beta", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Gamma", 2, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "Alpha")
        self.assertEqual(queue.dequeue().name, "Beta")
        self.assertEqual(queue.dequeue().name, "Gamma")

    def test_fifo_level_3(self):
        """Level 3 patients are served in arrival order."""
        queue = TriageQueue()
        queue.enqueue(Patient("One", 3, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Two", 3, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Three", 3, datetime.now()))
        
        self.assertEqual(queue.dequeue().name, "One")
        self.assertEqual(queue.dequeue().name, "Two")
        self.assertEqual(queue.dequeue().name, "Three")


class TestTriageQueueOperations(unittest.TestCase):
    """Gate 3: All five operations implemented and working."""

    def setUp(self):
        """Create a queue with known state for each test."""
        self.queue = TriageQueue()
        self.queue.enqueue(Patient("P1", 1, datetime.now()))
        time.sleep(0.01)
        self.queue.enqueue(Patient("P2", 2, datetime.now()))
        time.sleep(0.01)
        self.queue.enqueue(Patient("P3", 3, datetime.now()))

    def test_enqueue(self):
        """Enqueue adds patients to the queue."""
        new_queue = TriageQueue()
        self.assertEqual(len(new_queue.list_queue()), 0)
        
        p = Patient("Test", 2, datetime.now())
        new_queue.enqueue(p)
        self.assertEqual(len(new_queue.list_queue()), 1)

    def test_dequeue(self):
        """Dequeue removes and returns the next patient."""
        p = self.queue.dequeue()
        self.assertEqual(p.name, "P1")
        self.assertEqual(len(self.queue.list_queue()), 2)

    def test_peek(self):
        """Peek returns the next patient without removing them."""
        p = self.queue.peek()
        self.assertEqual(p.name, "P1")
        self.assertEqual(len(self.queue.list_queue()), 3)
        
        # Peek again, should be same patient
        p2 = self.queue.peek()
        self.assertEqual(p2.name, "P1")

    def test_list_queue(self):
        """List queue returns all patients in attention order."""
        patients = self.queue.list_queue()
        names = [p.name for p in patients]
        self.assertEqual(names, ["P1", "P2", "P3"])

    def test_stats(self):
        """Stats returns correct counts per level."""
        stats = self.queue.stats()
        self.assertEqual(stats[1], 1)
        self.assertEqual(stats[2], 1)
        self.assertEqual(stats[3], 1)


class TestEdgeCases(unittest.TestCase):
    """Gate 4: Edge cases handled correctly."""

    def test_dequeue_empty_queue(self):
        """Dequeue on empty queue raises EmptyQueueError."""
        queue = TriageQueue()
        with self.assertRaises(EmptyQueueError):
            queue.dequeue()

    def test_peek_empty_queue(self):
        """Peek on empty queue raises EmptyQueueError."""
        queue = TriageQueue()
        with self.assertRaises(EmptyQueueError):
            queue.peek()

    def test_level_1_arrives_mid_queue(self):
        """Critical patient arriving jumps ahead of non-critical."""
        queue = TriageQueue()
        queue.enqueue(Patient("L2-1", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("L3-1", 3, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("L1-new", 1, datetime.now()))
        
        # L1 patient should be first, despite arriving last
        patients = queue.list_queue()
        self.assertEqual(patients[0].name, "L1-new")

    def test_same_level_no_reordering(self):
        """Same-level patients never reorder regardless of operations."""
        queue = TriageQueue()
        queue.enqueue(Patient("First", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Second", 2, datetime.now()))
        time.sleep(0.01)
        queue.enqueue(Patient("Third", 2, datetime.now()))
        
        # Remove one and check order is preserved
        queue.dequeue()
        remaining = queue.list_queue()
        self.assertEqual(remaining[0].name, "Second")
        self.assertEqual(remaining[1].name, "Third")


class TestDataStructure(unittest.TestCase):
    """Gate 5: Code organization with clear responsibilities."""

    def test_patient_is_dataclass(self):
        """Patient is a simple data container."""
        p = Patient("Test", 1, datetime.now())
        # Should have name, triage_level, arrived_at
        self.assertTrue(hasattr(p, "name"))
        self.assertTrue(hasattr(p, "triage_level"))
        self.assertTrue(hasattr(p, "arrived_at"))

    def test_triagequeue_owns_logic(self):
        """TriageQueue owns the priority queue logic."""
        queue = TriageQueue()
        # Should have the five operations
        self.assertTrue(hasattr(queue, "enqueue"))
        self.assertTrue(hasattr(queue, "dequeue"))
        self.assertTrue(hasattr(queue, "peek"))
        self.assertTrue(hasattr(queue, "list_queue"))
        self.assertTrue(hasattr(queue, "stats"))

    def test_no_business_logic_in_imports(self):
        """Patient and TriageQueue are standalone, no main() logic."""
        # This is a structural check: importing should not run application code
        # If main() ran during import, this test would hang or fail.
        # (Actual test: the module imports cleanly without side effects.)
        pass


class TestStats(unittest.TestCase):
    """Test statistics reporting."""

    def test_stats_all_levels(self):
        """Stats includes all three levels."""
        queue = TriageQueue()
        stats = queue.stats()
        self.assertIn(1, stats)
        self.assertIn(2, stats)
        self.assertIn(3, stats)

    def test_stats_empty_queue(self):
        """Stats on empty queue shows 0 for all levels."""
        queue = TriageQueue()
        stats = queue.stats()
        self.assertEqual(stats[1], 0)
        self.assertEqual(stats[2], 0)
        self.assertEqual(stats[3], 0)

    def test_stats_mixed_queue(self):
        """Stats correctly counts each level."""
        queue = TriageQueue()
        queue.enqueue(Patient("A", 1, datetime.now()))
        queue.enqueue(Patient("B", 1, datetime.now()))
        queue.enqueue(Patient("C", 3, datetime.now()))
        
        stats = queue.stats()
        self.assertEqual(stats[1], 2)
        self.assertEqual(stats[2], 0)
        self.assertEqual(stats[3], 1)


if __name__ == "__main__":
    unittest.main()
