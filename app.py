import tkinter as tk
from tkinter import ttk, messagebox

from core.process import Process
from utils.gantt import build_gantt_text, get_algorithm_description
from utils.helpers import load_sample_data

import algorithms.fcfs as fcfs
import algorithms.sjf as sjf
import algorithms.srtf as srtf
import algorithms.priority as priority
import algorithms.priority_preemptive as priority_preemptive
import algorithms.round_robin as round_robin


processes = []


def run_app():
    root = tk.Tk()
    root.title("Intelligent CPU Scheduling Simulator")
    root.geometry("1650x950")
    root.configure(bg="#0f172a")

    # ========================= COLORS =========================
    BG = "#0f172a"
    CARD = "#1e293b"
    CARD2 = "#111827"
    TEXT = "#f8fafc"
    MUTED = "#94a3b8"
    BORDER = "#334155"

    BLUE = "#2563eb"
    PURPLE = "#7c3aed"
    TEAL = "#0d9488"
    ORANGE = "#f59e0b"
    BROWN = "#8b5e3c"
    RED = "#dc2626"
    GREEN = "#16a34a"
    YELLOW = "#eab308"
    CYAN = "#06b6d4"

    current_result = None

    # ========================= STYLE =========================
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background="#0b1220",
        foreground=TEXT,
        rowheight=30,
        fieldbackground="#0b1220",
        bordercolor=BORDER,
        borderwidth=1,
        font=("Segoe UI", 10)
    )
    style.map("Treeview", background=[("selected", "#2563eb")])

    style.configure(
        "Treeview.Heading",
        background="#1e293b",
        foreground=TEXT,
        font=("Segoe UI", 10, "bold"),
        relief="flat"
    )

    # ========================= HELPERS =========================
    def set_status(msg):
        status_var.set(msg)

    def create_card(parent, title):
        outer = tk.Frame(parent, bg=BORDER, bd=0)
        inner = tk.Frame(outer, bg=CARD, bd=0)
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        title_lbl = tk.Label(
            inner,
            text=title,
            font=("Segoe UI", 13, "bold"),
            bg=CARD,
            fg=TEXT,
            anchor="w"
        )
        title_lbl.pack(fill="x", padx=12, pady=(10, 6))

        body = tk.Frame(inner, bg=CARD)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        return outer, body

    def create_button(parent, text, command, bg, width=14):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg="white",
            activebackground=bg,
            activeforeground="white",
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            width=width,
            cursor="hand2",
            padx=8,
            pady=8
        )

    def dark_entry(parent, width=12):
        return tk.Entry(
            parent,
            width=width,
            bg=CARD2,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            bd=6,
            font=("Segoe UI", 10)
        )

    def refresh_table():
        for item in tree.get_children():
            tree.delete(item)
        for p in processes:
            tree.insert("", "end", values=(p.pid, p.arrival, p.burst, p.priority))
        set_status(f"{len(processes)} process(es) loaded")

    def update_metrics_cards(result):
        metric_values["Avg WT"].config(text=f"{result['avg_waiting_time']:.2f}")
        metric_values["Avg TAT"].config(text=f"{result['avg_turnaround_time']:.2f}")
        metric_values["Avg RT"].config(text=f"{result['avg_response_time']:.2f}")
        metric_values["CPU Util"].config(text=f"{result['cpu_utilization']:.2f}%")
        metric_values["Throughput"].config(text=f"{result['throughput']:.2f}")
        metric_values["Context Switches"].config(text=f"{result['context_switches']}")

    def draw_gantt_chart(result):
        gantt_canvas.delete("all")
        gantt = result["gantt"]

        if not gantt:
            gantt_canvas.create_text(400, 80, text="No Gantt Data", fill=TEXT, font=("Segoe UI", 14, "bold"))
            return

        colors = {
            "Idle": "#475569"
        }

        palette = [BLUE, PURPLE, TEAL, ORANGE, RED, GREEN, CYAN, YELLOW, BROWN]
        pids = []
        for seg in gantt:
            if seg["pid"] != "Idle" and seg["pid"] not in pids:
                pids.append(seg["pid"])
        for i, pid in enumerate(pids):
            colors[pid] = palette[i % len(palette)]

        total_time = gantt[-1]["end"]
        if total_time == 0:
            total_time = 1

        canvas_width = 820
        start_x = 30
        start_y = 70
        bar_height = 50
        scale = canvas_width / total_time

        gantt_canvas.create_text(100, 25, text=f"Graphical Gantt Chart — {result['name']}",
                                 fill=TEXT, font=("Segoe UI", 14, "bold"), anchor="w")

        for seg in gantt:
            x1 = start_x + seg["start"] * scale
            x2 = start_x + seg["end"] * scale
            y1 = start_y
            y2 = start_y + bar_height

            color = colors.get(seg["pid"], BLUE)

            gantt_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#e2e8f0", width=1)
            gantt_canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=seg["pid"], fill="white",
                                     font=("Segoe UI", 10, "bold"))

            gantt_canvas.create_text(x1, y2 + 18, text=str(seg["start"]), fill=TEXT, font=("Segoe UI", 9), anchor="n")

        gantt_canvas.create_text(start_x + gantt[-1]["end"] * scale, start_y + bar_height + 18,
                                 text=str(gantt[-1]["end"]), fill=TEXT, font=("Segoe UI", 9), anchor="n")

    def update_algorithm_info(name):
        algo_name_label.config(text=name)
        algo_desc_text.config(state="normal")
        algo_desc_text.delete("1.0", tk.END)
        algo_desc_text.insert(tk.END, get_algorithm_description(name))
        algo_desc_text.config(state="disabled")

    def add_process():
        pid = pid_entry.get().strip()
        arrival = arrival_entry.get().strip()
        burst = burst_entry.get().strip()
        prio = priority_entry.get().strip()

        if not pid or not arrival or not burst or not prio:
            messagebox.showerror("Error", "Please fill all fields")
            return

        if any(p.pid == pid for p in processes):
            messagebox.showerror("Error", "Duplicate Process ID not allowed")
            return

        try:
            arrival = int(arrival)
            burst = int(burst)
            prio = int(prio)
        except:
            messagebox.showerror("Error", "Arrival, Burst and Priority must be numbers")
            return

        if arrival < 0 or burst <= 0 or prio <= 0:
            messagebox.showerror("Error", "Invalid values entered")
            return

        processes.append(Process(pid, arrival, burst, prio))
        refresh_table()

        pid_entry.delete(0, tk.END)
        arrival_entry.delete(0, tk.END)
        burst_entry.delete(0, tk.END)
        priority_entry.delete(0, tk.END)

        set_status(f"Added process {pid}")

    def delete_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a process to delete")
            return

        values = tree.item(selected[0])["values"]
        pid = values[0]
        processes[:] = [p for p in processes if p.pid != pid]
        refresh_table()
        set_status(f"Deleted process {pid}")

    def clear_all():
        nonlocal current_result
        current_result = None
        processes.clear()
        refresh_table()
        result_text.delete("1.0", tk.END)
        event_text.delete("1.0", tk.END)
        gantt_canvas.delete("all")
        algo_desc_text.config(state="normal")
        algo_desc_text.delete("1.0", tk.END)
        algo_desc_text.config(state="disabled")
        algo_name_label.config(text="No Algorithm Selected")

        for item in comparison_tree.get_children():
            comparison_tree.delete(item)

        for key in metric_values:
            metric_values[key].config(text="--")

        set_status("Cleared all data")

    def load_sample():
        sample = load_sample_data()
        processes.clear()
        for item in sample:
            processes.append(Process(item["pid"], item["arrival"], item["burst"], item["priority"]))
        refresh_table()
        set_status("Loaded sample data")

    def display_result(result):
        nonlocal current_result
        current_result = result

        result_text.delete("1.0", tk.END)
        event_text.delete("1.0", tk.END)

        gantt_text = build_gantt_text(result["gantt"])

        result_text.insert(tk.END, f"ALGORITHM: {result['name']}\n")
        result_text.insert(tk.END, "=" * 100 + "\n\n")
        result_text.insert(tk.END, "TEXT GANTT CHART:\n")
        result_text.insert(tk.END, gantt_text + "\n\n")

        result_text.insert(tk.END, "PID\tAT\tBT\tPR\tCT\tTAT\tWT\tRT\n")
        result_text.insert(tk.END, "-" * 90 + "\n")

        for p in result["processes"]:
            result_text.insert(
                tk.END,
                f"{p.pid}\t{p.arrival}\t{p.burst}\t{p.priority}\t{p.completion}\t{p.turnaround}\t{p.waiting}\t{p.response}\n"
            )

        result_text.insert(tk.END, "\n")
        result_text.insert(tk.END, f"Average Waiting Time     = {result['avg_waiting_time']:.2f}\n")
        result_text.insert(tk.END, f"Average Turnaround Time  = {result['avg_turnaround_time']:.2f}\n")
        result_text.insert(tk.END, f"Average Response Time    = {result['avg_response_time']:.2f}\n")
        result_text.insert(tk.END, f"CPU Utilization          = {result['cpu_utilization']:.2f}%\n")
        result_text.insert(tk.END, f"Throughput               = {result['throughput']:.2f} process/unit time\n")
        result_text.insert(tk.END, f"Context Switches         = {result['context_switches']}\n")

        for e in result["event_log"]:
            event_text.insert(tk.END, e + "\n")

        update_metrics_cards(result)
        draw_gantt_chart(result)
        update_algorithm_info(result["name"])

        set_status(f"Executed {result['name']} successfully")

    def get_quantum():
        try:
            return int(quantum_entry.get())
        except:
            return 2

    def run_fcfs():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return
        display_result(fcfs.run(processes))

    def run_sjf():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return
        display_result(sjf.run(processes))

    def run_srtf():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return
        display_result(srtf.run(processes))

    def run_priority():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return
        display_result(priority.run(processes))

    def run_priority_preemptive():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return
        display_result(priority_preemptive.run(processes))

    def run_rr():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return
        display_result(round_robin.run(processes, get_quantum()))

    def compare_all():
        if not processes:
            messagebox.showerror("Error", "No processes added")
            return

        for item in comparison_tree.get_children():
            comparison_tree.delete(item)

        try:
            results = [
                fcfs.run(processes),
                sjf.run(processes),
                srtf.run(processes),
                priority.run(processes),
                priority_preemptive.run(processes),
                round_robin.run(processes, get_quantum())
            ]

            for r in results:
                comparison_tree.insert(
                    "",
                    "end",
                    values=(
                        r["name"],
                        round(r["avg_waiting_time"], 2),
                        round(r["avg_turnaround_time"], 2),
                        round(r["avg_response_time"], 2),
                        f"{round(r['cpu_utilization'], 2)}%",
                        round(r["throughput"], 2),
                        r["context_switches"]
                    )
                )

            best = min(results, key=lambda x: x["avg_waiting_time"])

            result_text.delete("1.0", tk.END)
            result_text.insert(tk.END, "INTELLIGENT ANALYSIS\n")
            result_text.insert(tk.END, "=" * 100 + "\n\n")
            result_text.insert(tk.END, f"Best Algorithm: {best['name']}\n")
            result_text.insert(tk.END, "Reason: It gives the minimum Average Waiting Time.\n\n")
            result_text.insert(tk.END, "Teacher Viva Line:\n")
            result_text.insert(tk.END, f"'{best['name']}' performed best for the given workload because it minimized the average waiting time among all scheduling algorithms.\n")

            event_text.delete("1.0", tk.END)
            event_text.insert(tk.END, "Comparison completed successfully.\n")

            update_metrics_cards(best)
            draw_gantt_chart(best)
            update_algorithm_info(best["name"])

            set_status("Compared all algorithms successfully")

        except Exception as e:
            messagebox.showerror("Comparison Error", str(e))

    # ========================= HEADER =========================
    header = tk.Frame(root, bg=BG, height=80)
    header.pack(fill="x", padx=20, pady=(16, 8))

    title_frame = tk.Frame(header, bg=BG)
    title_frame.pack(side="left", fill="y")

    tk.Label(
        title_frame,
        text="Intelligent CPU Scheduling Simulator",
        font=("Segoe UI", 24, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(anchor="w")

    tk.Label(
        title_frame,
        text="Event-Driven OS Scheduling • Analytics • Comparison • Visualization",
        font=("Segoe UI", 11),
        bg=BG,
        fg=MUTED
    ).pack(anchor="w", pady=(2, 0))

        # ========================= SCROLLABLE MAIN =========================
    container = tk.Frame(root, bg=BG)
    container.pack(fill="both", expand=True, padx=20, pady=10)

    main_canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
    main_scrollbar = ttk.Scrollbar(container, orient="vertical", command=main_canvas.yview)
    scrollable_frame = tk.Frame(main_canvas, bg=BG)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
    )

    main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    main_canvas.configure(yscrollcommand=main_scrollbar.set)

    main_canvas.pack(side="left", fill="both", expand=True)
    main_scrollbar.pack(side="right", fill="y")

    # Mouse wheel scrolling
    def _on_mousewheel(event):
        main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    main_canvas.bind_all("<MouseWheel>", _on_mousewheel)

    left = tk.Frame(scrollable_frame, bg=BG)
    left.grid(row=0, column=0, sticky="n", padx=(0, 10))

    right = tk.Frame(scrollable_frame, bg=BG)
    right.grid(row=0, column=1, sticky="n", padx=(10, 0))

    # ========================= LEFT SIDE =========================
    input_card, input_body = create_card(left, "📥 Process Input")
    input_card.pack(fill="x", pady=(0, 12))

    form_frame = tk.Frame(input_body, bg=CARD)
    form_frame.pack(fill="x", pady=(0, 10))

    # Labels
    tk.Label(form_frame, text="PID", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=10, pady=(0, 6), sticky="w")
    tk.Label(form_frame, text="Arrival", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=10, pady=(0, 6), sticky="w")
    tk.Label(form_frame, text="Burst", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0, column=2, padx=10, pady=(0, 6), sticky="w")
    tk.Label(form_frame, text="Priority", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=10, pady=(0, 6), sticky="w")

# Entry Boxes
    pid_entry = dark_entry(form_frame, width=14)
    arrival_entry = dark_entry(form_frame, width=14)
    burst_entry = dark_entry(form_frame, width=14)
    priority_entry = dark_entry(form_frame, width=14)

    pid_entry.grid(row=1, column=0, padx=10, pady=5, sticky="w")
    arrival_entry.grid(row=1, column=1, padx=10, pady=5, sticky="w")
    burst_entry.grid(row=1, column=2, padx=10, pady=5, sticky="w")
    priority_entry.grid(row=1, column=3, padx=10, pady=5, sticky="w")

    btn_row = tk.Frame(input_body, bg=CARD)
    btn_row.pack(fill="x", pady=(14, 0))

    create_button(btn_row, "Add Process", add_process, GREEN, 14).pack(side="left", padx=6)
    create_button(btn_row, "Delete Selected", delete_selected, RED, 14).pack(side="left", padx=6)
    create_button(btn_row, "Load Sample", load_sample, PURPLE, 14).pack(side="left", padx=6)
    create_button(btn_row, "Clear All", clear_all, "#334155", 12).pack(side="left", padx=6)

    control_card, control_body = create_card(left, "⚙️ Scheduler Controls")
    control_card.pack(fill="x", pady=(0, 12))

    q_row = tk.Frame(control_body, bg=CARD)
    q_row.pack(fill="x", pady=(0, 12))

    tk.Label(q_row, text="Round Robin Quantum", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(side="left")
    quantum_entry = dark_entry(q_row, width=8)
    quantum_entry.insert(0, "2")
    quantum_entry.pack(side="left", padx=12)

    algo_btns = tk.Frame(control_body, bg=CARD)
    algo_btns.pack(fill="x")

    create_button(algo_btns, "FCFS", run_fcfs, BLUE, 12).grid(row=0, column=0, padx=6, pady=6)
    create_button(algo_btns, "SJF", run_sjf, PURPLE, 12).grid(row=0, column=1, padx=6, pady=6)
    create_button(algo_btns, "SRTF", run_srtf, TEAL, 12).grid(row=0, column=2, padx=6, pady=6)
    create_button(algo_btns, "Priority", run_priority, ORANGE, 12).grid(row=0, column=3, padx=6, pady=6)
    create_button(algo_btns, "Priority Preemptive", run_priority_preemptive, BROWN, 16).grid(row=1, column=0, columnspan=2, padx=6, pady=6)
    create_button(algo_btns, "Round Robin", run_rr, RED, 12).grid(row=1, column=2, padx=6, pady=6)
    create_button(algo_btns, "Compare All", compare_all, GREEN, 12).grid(row=1, column=3, padx=6, pady=6)

    table_card, table_body = create_card(left, "🗂️ Process Table")
    table_card.pack(fill="both", expand=True)

    # ========================= LEFT: ALGORITHM INFO =========================
    info_card, info_body = create_card(left, "📚 Algorithm Info Panel")
    info_card.pack(fill="x", pady=(12, 12))

    algo_name_label = tk.Label(
        info_body,
        text="No Algorithm Selected",
        bg=CARD,
        fg=CYAN,
        font=("Segoe UI", 14, "bold"),
        anchor="w"
    )
    algo_name_label.pack(fill="x", pady=(0, 8))

    algo_desc_text = tk.Text(
        info_body,
        height=5,
        bg=CARD2,
        fg=TEXT,
        relief="flat",
        wrap="word",
        font=("Segoe UI", 10),
        padx=10,
        pady=10
    )
    algo_desc_text.pack(fill="x")
    algo_desc_text.config(state="disabled")

    # ========================= LEFT: EVENT LOG =========================
    event_card, event_body = create_card(left, "📜 Event Log")
    event_card.pack(fill="both", expand=True, pady=(0, 12))

    event_text = tk.Text(
        event_body,
        width=80,
        height=10,
        font=("Consolas", 10),
        bg=CARD2,
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        wrap="none",
        padx=10,
        pady=10
    )
    event_scroll_y = ttk.Scrollbar(event_body, orient="vertical", command=event_text.yview)
    event_scroll_x = ttk.Scrollbar(event_body, orient="horizontal", command=event_text.xview)
    event_text.configure(yscrollcommand=event_scroll_y.set, xscrollcommand=event_scroll_x.set)

    event_text.grid(row=0, column=0, sticky="nsew")
    event_scroll_y.grid(row=0, column=1, sticky="ns")
    event_scroll_x.grid(row=1, column=0, sticky="ew")
    event_body.grid_rowconfigure(0, weight=1)
    event_body.grid_columnconfigure(0, weight=1)

    columns = ("PID", "Arrival", "Burst", "Priority")
    tree = ttk.Treeview(table_body, columns=columns, show="headings", height=10)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")

    table_scroll = ttk.Scrollbar(table_body, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=table_scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    table_scroll.pack(side="right", fill="y")

    # ========================= RIGHT SIDE TOP =========================
    compare_card, compare_body = create_card(right, "📊 Algorithm Comparison Dashboard")
    compare_card.pack(fill="x", pady=(0, 12))

    comp_cols = ("Algorithm", "Avg WT", "Avg TAT", "Avg RT", "CPU Util", "Throughput", "Context Switches")
    comparison_tree = ttk.Treeview(compare_body, columns=comp_cols, show="headings", height=7)

    col_widths = [150, 90, 90, 90, 100, 100, 130]
    for i, col in enumerate(comp_cols):
        comparison_tree.heading(col, text=col)
        comparison_tree.column(col, width=col_widths[i], anchor="center")

    comp_scroll = ttk.Scrollbar(compare_body, orient="vertical", command=comparison_tree.yview)
    comparison_tree.configure(yscrollcommand=comp_scroll.set)
    comparison_tree.pack(side="left", fill="x", expand=True)
    comp_scroll.pack(side="right", fill="y")

    # ========================= METRICS CARDS =========================
    metrics_card, metrics_body = create_card(right, "🧠 Live Performance Metrics")
    metrics_card.pack(fill="x", pady=(0, 12))

    metric_values = {}
    metric_names = ["Avg WT", "Avg TAT", "Avg RT", "CPU Util", "Throughput", "Context Switches"]

    for i, name in enumerate(metric_names):
        box = tk.Frame(metrics_body, bg=CARD2, bd=0, padx=12, pady=12)
        box.grid(row=i // 3, column=i % 3, padx=8, pady=8, sticky="nsew")

        tk.Label(box, text=name, bg=CARD2, fg=MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        val = tk.Label(box, text="--", bg=CARD2, fg=TEXT, font=("Segoe UI", 16, "bold"))
        val.pack(anchor="w", pady=(6, 0))
        metric_values[name] = val

    for c in range(3):
        metrics_body.grid_columnconfigure(c, weight=1)

    # ========================= GANTT CHART =========================
    gantt_card, gantt_body = create_card(right, "📈 Graphical Gantt Chart")
    gantt_card.pack(fill="x", pady=(0, 12))

    gantt_canvas = tk.Canvas(gantt_body, width=900, height=170, bg=CARD2, highlightthickness=0)
    gantt_canvas.pack(fill="x")

        # ========================= RIGHT: DETAILED OUTPUT =========================
    result_card, result_body = create_card(right, "📄 Detailed Scheduling Output")
    result_card.pack(fill="both", expand=True, pady=(0, 12))

    result_text = tk.Text(
        result_body,
        width=80,
        height=18,
        font=("Consolas", 10),
        bg=CARD2,
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        wrap="none",
        padx=10,
        pady=10
    )
    result_scroll_y = ttk.Scrollbar(result_body, orient="vertical", command=result_text.yview)
    result_scroll_x = ttk.Scrollbar(result_body, orient="horizontal", command=result_text.xview)
    result_text.configure(yscrollcommand=result_scroll_y.set, xscrollcommand=result_scroll_x.set)

    result_text.grid(row=0, column=0, sticky="nsew")
    result_scroll_y.grid(row=0, column=1, sticky="ns")
    result_scroll_x.grid(row=1, column=0, sticky="ew")
    result_body.grid_rowconfigure(0, weight=1)
    result_body.grid_columnconfigure(0, weight=1)

    # ========================= STATUS BAR =========================
    status_var = tk.StringVar()
    status_var.set("Ready")

    status_bar = tk.Label(
        root,
        textvariable=status_var,
        bg="#020617",
        fg=MUTED,
        anchor="w",
        padx=16,
        pady=8,
        font=("Segoe UI", 10)
    )
    status_bar.pack(fill="x", side="bottom")

    root.mainloop()