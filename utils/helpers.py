import json
from core.process import Process


def create_process_objects(process_list):
    return [Process(p["pid"], p["arrival"], p["burst"], p["priority"]) for p in process_list]


def load_sample_data(filepath="data/sample_processes.json"):
    with open(filepath, "r") as f:
        data = json.load(f)
    return data