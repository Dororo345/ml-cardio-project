from scripts.lz14_wsjf import calculate

def test_wsjf_fibonacci_rank():
    rows=calculate()
    assert len(rows)==10
    assert rows[0]["issue_id"]=="47"
    assert abs(rows[0]["wsjf"]-34/3)<1e-9
    assert all(rows[i]["wsjf"]>=rows[i+1]["wsjf"] for i in range(9))
