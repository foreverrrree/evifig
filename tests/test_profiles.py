from pubfigure.journal import load_profile

def test_nature_medicine_inherits_nature():
    p=load_profile("nature medicine")
    assert p["figure"]["width_single_mm"]==89
    assert p["editorial"]["article_display_items_max"]==6

def test_jama_and_nejm_profiles():
    assert load_profile("jama")["output"]["vector_preferred"]
    assert load_profile("nejm")["output"]["editable_text"]
