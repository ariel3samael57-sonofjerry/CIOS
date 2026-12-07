#!/usr/bin/env python3

# Simple event queue simulation stepper example

class EventQueueStepper:
    def __init__(self):
        self.queue = []

    def add_event(self, event):
        self.queue.append(event)

    def step(self):
        if self.queue:
            return self.queue.pop(0)
        return None

def main():
    stepper = EventQueueStepper()
    stepper.add_event("Event 1")
    stepper.add_event("Event 2")
    stepper.add_event("Event 3")

    assert stepper.step() == "Event 1"
    assert stepper.step() == "Event 2"
    assert stepper.step() == "Event 3"
    assert stepper.step() is None

    print("PASS: EventQueueStepper works correctly.")

if __name__ == "__main__":
    main()
