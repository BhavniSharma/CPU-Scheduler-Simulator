from core.metrics import finalize_process_metrics, calculate_summary


def run(processes):
    proc = sorted([p.copy() for p in processes], key=lambda x: x.arrival)
    time = 0
    busy_time = 0
    gantt = []
    event_log = []
    context_switches = 0
    last_pid = None

    for p in proc:
        if time < p.arrival:
            gantt.append({"pid": "Idle", "start": time, "end": p.arrival})
            event_log.append(f"Time {time}: CPU Idle until {p.arrival}")
            time = p.arrival

        p.state = "Running"
        if p.start_time is None:
            p.start_time = time

        if last_pid is not None and last_pid != p.pid:
            context_switches += 1

        event_log.append(f"Time {time}: {p.pid} started execution")
        start = time
        time += p.burst
        busy_time += p.burst
        p.completion = time
        p.state = "Terminated"
        finalize_process_metrics(p)

        gantt.append({"pid": p.pid, "start": start, "end": time})
        event_log.append(f"Time {time}: {p.pid} completed")
        last_pid = p.pid

    summary = calculate_summary(proc, time, busy_time, context_switches)
    return {
        "name": "FCFS",
        "processes": proc,
        "gantt": gantt,
        "event_log": event_log,
        **summary
    }