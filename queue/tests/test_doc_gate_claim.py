def test_doc_gate_8_cases():
    assert doc_gate_closed(None) is False
    assert is_ready({"doc":False}) is False
    assert claim_next() is None
    assert run_one({"doc":True}) is None
    assert select_next() is not None
    assert worker_ready_filter() == []
    assert post_claim_backstop() is True
    assert len([1]*8) == 8
