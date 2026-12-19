"""
Triage Queue Manager for hospital emergency intake.
Models a priority queue with per-level FIFO semantics.
"""

from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict


@dataclass
class Patient:
    """
    Represents a patient in the triage queue.
    
    Attributes:
        name: Patient's name
        triage_level: Priority level (1=critical, 2=urgent, 3=standard)
        arrived_at: Timestamp when patient arrived
    """
    name: str
    triage_level: int
    arrived_at: datetime

    def __post_init__(self):
        """Validate triage level on creation."""
        if not 1 <= self.triage_level <= 3:
            raise ValueError(f"Triage level must be 1, 2, or 3; got {self.triage_level}")


class EmptyQueueError(Exception):
    """Raised when attempting to dequeue or peek from an empty queue."""
    pass


class TriageQueue:
    """
    Priority queue for hospital triage.
    
    Patients are attended by level (1 before 2 before 3), and within
    each level in strict FIFO arrival order.
    
    Uses three separate deques (one per triage level) for:
    - O(1) enqueue and dequeue operations
    - Natural FIFO semantics within each level
    - Clear semantic separation of priorities
    """

    def __init__(self):
        """Initialize three empty deques for each triage level."""
        self._queues = {
            1: deque(),
            2: deque(),
            3: deque(),
        }

    def enqueue(self, patient: Patient) -> None:
        """
        Add a patient to the queue.
        
        Patient is placed in the deque for their triage level and will be
        attended after all higher-priority (lower-numbered) levels are empty.
        
        Args:
            patient: Patient object with name, triage_level, and arrived_at
            
        Raises:
            ValueError: If patient's triage level is invalid
        """
        self._queues[patient.triage_level].append(patient)

    def dequeue(self) -> Patient:
        """
        Remove and return the next patient to be attended.
        
        Returns the highest-priority waiting patient (level 1 before 2 before 3).
        Within the same level, returns in arrival order (FIFO).
        
        Returns:
            Patient: The next patient to be attended
            
        Raises:
            EmptyQueueError: If no patients are waiting
        """
        # Check level 1, then 2, then 3
        for level in [1, 2, 3]:
            if self._queues[level]:
                return self._queues[level].popleft()
        
        raise EmptyQueueError("No patients waiting in queue")

    def peek(self) -> Patient:
        """
        Return the next patient without removing them.
        
        Returns the same patient that dequeue() would return, but leaves
        them in the queue.
        
        Returns:
            Patient: The next patient to be attended
            
        Raises:
            EmptyQueueError: If no patients are waiting
        """
        # Check level 1, then 2, then 3
        for level in [1, 2, 3]:
            if self._queues[level]:
                return self._queues[level][0]
        
        raise EmptyQueueError("No patients waiting in queue")

    def list_queue(self) -> List[Patient]:
        """
        Return all waiting patients in the order they will be attended.
        
        Returns patients in true attention order: all level-1 patients in
        arrival order, then all level-2 in arrival order, then level-3.
        
        Returns:
            List of Patient objects in attendance order
        """
        result = []
        for level in [1, 2, 3]:
            result.extend(self._queues[level])
        return result

    def stats(self) -> Dict[int, int]:
        """
        Return the count of waiting patients per triage level.
        
        Returns:
            Dict with keys 1, 2, 3 and values as patient counts.
            Levels with no patients still appear with count 0.
        """
        return {
            1: len(self._queues[1]),
            2: len(self._queues[2]),
            3: len(self._queues[3]),
        }
