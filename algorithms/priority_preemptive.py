from core.metrics import finalize_process_metrics, calculate_summary


def run(processes):
    proc = [p.copy() for p in processes]
    time = 0
    completed = []
    gantt = []
    event_log = []
    busy_time = 0
    context_switches = 0
    current_pid = None

    while len(completed) < len(proc):
        available = [p for p in proc if p.arrival <= time and p.remaining > 0]

        if not available:
            if not gantt or gantt[-1]["pid"] != "Idle":
                gantt.append({"pid": "Idle", "start": time, "end": time + 1})
            else:
                gantt[-1]["end"] += 1
            event_log.append(f"Time {time}: CPU Idle")
            time += 1
            continue

        current = min(available, key=lambda x: x.priority)

        if current.start_time is None:
            current.start_time = time

        if current_pid != current.pid:
            if current_pid is not None:
                context_switches += 1
            event_log.append(f"Time {time}: {current.pid} running")
            gantt.append({"pid": current.pid, "start": time, "end": time + 1})
        else:
            gantt[-1]["end"] += 1

        current_pid = current.pid
        current.remaining -= 1
        busy_time += 1
        time += 1

        if current.remaining == 0:
            current.completion = time
            current.state = "Terminated"
            finalize_process_metrics(current)
            completed.append(current)
            event_log.append(f"Time {time}: {current.pid} completed")

    summary = calculate_summary(proc, time, busy_time, context_switches)
    return {
        "name": "Priority Preemptive",
        "processes": proc,
        "gantt": gantt,
        "event_log": event_log,
        **summary
    }