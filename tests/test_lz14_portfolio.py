import json
from pathlib import Path
from scripts.lz14_wsjf import calculate

def test_wsjf_fibonacci_rank():
    rows=calculate()
    assert len(rows)==10
    assert rows[0]["issue_id"]=="47"
    assert abs(rows[0]["wsjf"]-34/3)<1e-9
    assert all(rows[i]["wsjf"]>=rows[i+1]["wsjf"] for i in range(9))

def test_lz3_financial_consistency():
    root=Path(__file__).resolve().parents[1]
    a=json.loads((root/'data/lz14/assumptions.json').read_text(encoding='utf-8'))
    assert a['annual_effect_kzt'] == 1_700_000
    assert abs(a['annual_effect_kzt']/12 - 141_666.6667) < 0.1
    assert a['extra_paid_hours']*a['rate_per_hour_kzt'] == 200_000
    assert a['lz3_planned_launch_budget_kzt'] == 1_500_000
    assert a['lz3_planned_tco_3y_kzt'] == 2_500_000
    assert a['lz3_actual_spend_kzt'] is None
