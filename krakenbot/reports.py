"""Generate reports for KrakenBot."""

import json
from datetime import datetime

def generate_report(data):
    report = {
        "timestamp": datetime.now().isoformat(),
        "data": data,
    }
    return json.dumps(report, indent=4)

def add_pairwise_correlation_matrix(report, matrix):
    report["pairwise_correlation_matrix"] = matrix
    return report

def save_report(report, path="reports/report.json"):
    with open(path, "w") as f:
        f.write(report)

def load_report(path="reports/report.json"):
    if not Path(path).exists():
        return None
    with open(path, "r") as f:
        return json.load(f)

def update_report_with_matrix(matrix):
    report = load_report()
    if report:
        updated_report = add_pairwise_correlation_matrix(report, matrix)
        save_report(updated_report)
    else:
        print("No report found.")

def main():
    data = {"key": "value"}
    matrix = [[0.1, 0.2], [0.3, 0.4]]
    report = generate_report(data)
    updated_report = add_pairwise_correlation_matrix(report, matrix)
    save_report(updated_report)
    print(load_report())
