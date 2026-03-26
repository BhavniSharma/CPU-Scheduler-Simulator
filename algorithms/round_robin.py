from core.metrics import finalize_process_metrics, calculate_summary


def run(processes, quantum=2):
    proc = sorted([p.copy() for p in processes], key=lambda x: x.arrival)
    time = 0
    busy_time = 0
    gantt = []
    event_log = []
    context_switches = 0
    queue = []
    i = 0
    completed = []
    last_pid = None

    while len(completed) < len(proc):
        while i < len(proc) and proc[i].arrival <= time:
            queue.append(proc[i])
            event_log.append(f"Time {time}: {proc[i].pid} entered ready queue")
            i += 1

        if not queue:
            if i < len(proc):
                next_arrival = proc[i].arrival
                gantt.append({"pid": "Idle", "start": time, "end": next_arrival})
                event_log.append(f"Time {time}: CPU Idle until {next_arrival}")
                time = next_arrival
                continue

        current = queue.pop(0)

        if current.start_time is None:
            current.start_time = time

        if last_pid is not None and last_pid != current.pid:
            context_switches += 1

        run_time = min(quantum, current.remaining)
        start = time
        time += run_time
        busy_time += run_time
        current.remaining -= run_time

        gantt.append({"pid": current.pid, "start": start, "end": time})
        event_log.append(f"Time {start}: {current.pid} executed for {run_time} unit(s)")

        while i < len(proc) and proc[i].arrival <= time:
            queue.append(proc[i])
            event_log.append(f"Time {time}: {proc[i].pid} entered ready queue")
            i += 1

        if current.remaining > 0:
            queue.append(current)
        else:
            current.completion = time
            current.state = "Terminated"
            finalize_process_metrics(current)
            completed.append(current)
            event_log.append(f"Time {time}: {current.pid} completed")

        last_pid = current.pid

    summary = calculate_summary(proc, time, busy_time, context_switches)
    return {
        "name": "Round Robin",
        "processes": proc,
        "gantt": gantt,
        "event_log": event_log,
        **summary
    }