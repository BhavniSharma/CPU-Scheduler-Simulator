class Process:
    def __init__(self, pid, arrival, burst, priority):
        self.pid = pid
        self.arrival = arrival
        self.burst = burst
        self.priority = priority

        self.remaining = burst
        self.start_time = None
        self.completion = 0
        self.turnaround = 0
        self.waiting = 0
        self.response = 0
        self.state = "New"

    def copy(self):
        return Process(self.pid, self.arrival, self.burst, self.priority)