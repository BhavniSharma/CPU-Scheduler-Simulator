def build_gantt_text(gantt):
    if not gantt:
        return "No execution"

    line1 = ""
    line2 = ""

    for segment in gantt:
        line1 += f"| {segment['pid']} "
    line1 += "|"

    if gantt:
        line2 += str(gantt[0]["start"])
        for segment in gantt:
            line2 += " " * (len(segment["pid"]) + 3)
            line2 += str(segment["end"])

    return line1 + "\n" + line2


def get_algorithm_description(name):
    descriptions = {
        "FCFS": "First Come First Serve executes processes in the order they arrive. Simple but may suffer from convoy effect.",
        "SJF": "Shortest Job First selects the process with the smallest burst time. It minimizes average waiting time in many cases.",
        "SRTF": "Shortest Remaining Time First is the preemptive version of SJF. A shorter arriving process can interrupt the current one.",
        "Priority": "Priority Scheduling executes the highest priority process first (lower number = higher priority).",
        "Priority Preemptive": "Preemptive Priority Scheduling allows a higher priority arriving process to interrupt the current process.",
        "Round Robin": "Round Robin gives each process a fixed time quantum and rotates them fairly. Good for time-sharing systems."
    }
    return descriptions.get(name, "No description available.")