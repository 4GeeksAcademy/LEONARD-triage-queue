"""
CLI for Triage Queue Manager.
Provides an interactive menu for queue operations.
"""

from datetime import datetime
from triage_queue import TriageQueue, Patient, EmptyQueueError


def print_menu():
    """Print the main menu options."""
    print("\n=== Triage Queue Manager ===")
    print("1. Enqueue a patient")
    print("2. Dequeue next patient")
    print("3. Peek at next patient")
    print("4. List all waiting patients")
    print("5. Show queue statistics")
    print("6. Exit")
    print("=" * 27)


def get_patient_input():
    """
    Prompt for patient name and triage level.
    
    Returns:
        tuple: (name, triage_level) or (None, None) if input is invalid
    """
    name = input("Patient name: ").strip()
    if not name:
        print("Error: Patient name cannot be empty.")
        return None, None

    try:
        level_input = input("Triage level (1=critical, 2=urgent, 3=standard): ").strip()
        if not level_input:
            print("Error: Please enter a triage level.")
            return None, None
        
        triage_level = int(level_input)
        if not 1 <= triage_level <= 3:
            print("Error: Triage level must be 1, 2, or 3.")
            return None, None
        
        return name, triage_level
    except ValueError:
        print("Error: Triage level must be a number.")
        return None, None


def enqueue_patient(queue: TriageQueue):
    """Enqueue a new patient."""
    name, level = get_patient_input()
    if name is not None:
        try:
            patient = Patient(name=name, triage_level=level, arrived_at=datetime.now())
            queue.enqueue(patient)
            print(f"✓ Enqueued {name} (Level {level}) at {patient.arrived_at.strftime('%H:%M:%S')}")
        except ValueError as e:
            print(f"Error: {e}")


def dequeue_patient(queue: TriageQueue):
    """Dequeue and show the next patient."""
    try:
        patient = queue.dequeue()
        print(f"✓ Calling: {patient.name} (Level {patient.triage_level}, arrived {patient.arrived_at.strftime('%H:%M:%S')})")
    except EmptyQueueError as e:
        print(f"⚠ {e}")


def peek_patient(queue: TriageQueue):
    """Show the next patient without removing them."""
    try:
        patient = queue.peek()
        print(f"ℹ Next patient: {patient.name} (Level {patient.triage_level}, arrived {patient.arrived_at.strftime('%H:%M:%S')})")
    except EmptyQueueError as e:
        print(f"⚠ {e}")


def list_patients(queue: TriageQueue):
    """List all waiting patients in order."""
    patients = queue.list_queue()
    if not patients:
        print("ℹ No patients waiting.")
        return
    
    print("\nWaiting patients (in order of attention):")
    for i, patient in enumerate(patients, 1):
        print(f"  {i}. {patient.name} (Level {patient.triage_level}, arrived {patient.arrived_at.strftime('%H:%M:%S')})")


def show_stats(queue: TriageQueue):
    """Show current queue statistics."""
    stats = queue.stats()
    total = sum(stats.values())
    print(f"\nQueue Statistics:")
    print(f"  Level 1 (Critical):  {stats[1]} patients")
    print(f"  Level 2 (Urgent):    {stats[2]} patients")
    print(f"  Level 3 (Standard):  {stats[3]} patients")
    print(f"  Total waiting:       {total} patients")


def main():
    """Main CLI loop."""
    queue = TriageQueue()
    
    print("Welcome to Triage Queue Manager")
    
    while True:
        print_menu()
        choice = input("Choose an option (1-6): ").strip()
        
        if choice == "1":
            enqueue_patient(queue)
        elif choice == "2":
            dequeue_patient(queue)
        elif choice == "3":
            peek_patient(queue)
        elif choice == "4":
            list_patients(queue)
        elif choice == "5":
            show_stats(queue)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Error: Please choose a valid option (1-6).")


if __name__ == "__main__":
    main()
