from pubfigure.contract.validator import validate_contract

def test_contract_validation():
    c = {
        "figure_id":"f1",
        "title":"x",
        "scientific_claim":{"primary":{"statement":"claim"}},
        "study_design":{"type":"rct"},
        "panels":{"a":{"role":"primary_effect","plot":"forest"}},
        "journal":{"target":"nature"},
    }
    assert validate_contract(c) == []
