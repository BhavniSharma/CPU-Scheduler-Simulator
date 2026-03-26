def finalize_process_metrics(process):
    process.turnaround = process.completion - process.arrival
    process.waiting = process.turnaround - process.burst
    if process.start_time is None:
        process.start_time = process.arrival
    process.response = process.start_time - process.arrival


def calculate_summary(processes, total_time, busy_time, context_switches):
    n = len(processes)
    avg_wt = sum(p.waiting for p in processes) / n if n else 0
    avg_tat = sum(p.turnaround for p in processes) / n if n else 0
    avg_rt = sum(p.response for p in processes) / n if n else 0
    cpu_util = (busy_time / total_time * 100) if total_time > 0 else 0
    throughput = (n / total_time) if total_time > 0 else 0

    return {
        "avg_waiting_time": avg_wt,
        "avg_turnaround_time": avg_tat,
        "avg_response_time": avg_rt,
        "cpu_utilization": cpu_util,
        "throughput": throughput,
        "context_switches": context_switches,
    }