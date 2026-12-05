#!/usr/bin/env python3
"""LZ14: validate and rank 10 GitHub initiatives using the Fibonacci WSJF method."""
import csv
from pathlib import Path

SCALE={1,2,3,5,8,13}
FILE=Path(__file__).resolve().parents[1]/"data"/"lz14"/"portfolio.csv"

def calculate(path=FILE):
    with open(path,encoding="utf-8",newline="") as f: data=list(csv.DictReader(f))
    if len(data)!=10:raise ValueError("Expected exactly 10 initiatives")
    if len({r["issue_id"] for r in data})!=10:raise ValueError("Duplicate issue IDs")
    for x in data:
        for k in ["value","urgency","risk_reduction","job_size"]:
            x[k]=int(x[k])
            if x[k] not in SCALE:raise ValueError(f"Not Fibonacci: {k}")
        x["cod"]=x["value"]+x["urgency"]+x["risk_reduction"]
        x["wsjf"]=x["cod"]/x["job_size"]
    return sorted(data,key=lambda x:(-x["wsjf"],int(x["issue_id"])))

if __name__=="__main__":
    for i,r in enumerate(calculate(),1):
        print(f'{i}: #{r["issue_id"]} | WSJF={r["wsjf"]:.3f} | {r["initiative"]}')
