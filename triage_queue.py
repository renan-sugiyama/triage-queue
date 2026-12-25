"""Terminal-based priority queue for patient triage."""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Patient:
    """A patient waiting for triage attention."""

    name: str
    triage_level: int
    arrived_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Patient name cannot be empty.")
        if isinstance(self.triage_level, bool) or not isinstance(self.triage_level, int):
            raise ValueError("Triage level must be an integer from 1 to 3.")
        if self.triage_level not in (1, 2, 3):
            raise ValueError("Triage level must be 1, 2, or 3.")
        if not isinstance(self.arrived_at, datetime):
            raise ValueError("arrived_at must be a datetime instance.")


class TriageQueue:
    """Priority queue using one FIFO deque for each triage level."""

    def __init__(self) -> None:
        self._queues: dict[int, deque[Patient]] = {
            1: deque(),
            2: deque(),
            3: deque(),
        }

    def enqueue(self, patient: Patient) -> None:
        """Add a patient to the end of their triage-level FIFO queue."""
        if not isinstance(patient, Patient):
            raise TypeError("patient must be a Patient instance.")
        self._queues[patient.triage_level].append(patient)

    def _next_level(self) -> int:
        for level in (1, 2, 3):
            if self._queues[level]:
                return level
        raise IndexError("The triage queue is empty.")

    def dequeue(self) -> Patient:
        """Remove and return the next patient; raise IndexError if empty."""
        return self._queues[self._next_level()].popleft()

    def peek(self) -> Patient:
        """Return the next patient without removing them; raise if empty."""
        return self._queues[self._next_level()][0]

    def list_queue(self) -> list[Patient]:
        """Return waiting patients in service order without changing the queue."""
        return [patient for level in (1, 2, 3) for patient in self._queues[level]]

    def stats(self) -> dict[int, int]:
        """Return waiting patient counts for all triage levels."""
        return {level: len(self._queues[level]) for level in (1, 2, 3)}


def _prompt_new_patient(queue: TriageQueue) -> None:
    name = input("Patient name: ").strip()
    level_text = input("Triage level (1=critical, 2=urgent, 3=standard): ").strip()
    try:
        level = int(level_text)
        patient = Patient(name=name, triage_level=level)
        queue.enqueue(patient)
    except (ValueError, TypeError) as error:
        print(f"Could not add patient: {error}")
        return
    print(f"Added {patient.name} (level {patient.triage_level}) at {patient.arrived_at:%Y-%m-%d %H:%M:%S}.")


def _show_queue(queue: TriageQueue) -> None:
    patients = queue.list_queue()
    if not patients:
        print("No patients are waiting.")
        return
    print("Waiting patients (next to be served first):")
    for position, patient in enumerate(patients, start=1):
        print(
            f"{position}. {patient.name} — level {patient.triage_level} — "
            f"arrived {patient.arrived_at:%Y-%m-%d %H:%M:%S}"
        )


def _show_stats(queue: TriageQueue) -> None:
    counts = queue.stats()
    print("Waiting patients by triage level:")
    labels = {1: "critical", 2: "urgent", 3: "standard"}
    for level in (1, 2, 3):
        print(f"  Level {level} ({labels[level]}): {counts[level]}")


def main() -> None:
    """Run the interactive triage queue menu."""
    queue = TriageQueue()
    actions = {
        "1": "Add a patient",
        "2": "Call the next patient",
        "3": "View the queue",
        "4": "View queue stats",
        "5": "Exit",
    }

    while True:
        print("\nTriage Queue")
        for choice, label in actions.items():
            print(f"{choice}. {label}")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            _prompt_new_patient(queue)
        elif choice == "2":
            try:
                patient = queue.dequeue()
            except IndexError:
                print("No patients are waiting to be called.")
            else:
                print(f"Calling {patient.name} (triage level {patient.triage_level}).")
        elif choice == "3":
            _show_queue(queue)
        elif choice == "4":
            _show_stats(queue)
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please choose a number from 1 to 5.")


if __name__ == "__main__":
    main()
