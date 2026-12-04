from pubfigure.journal import load_profile

def test_nature_profile():
    p = load_profile("nature")
    assert p["figure"]["width_single_mm"] == 89
    assert p["font"]["body_min_pt"] == 5
