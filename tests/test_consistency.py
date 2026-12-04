from pubfigure.consistency import crosscheck_claims

def test_crosscheck_unique_match(tmp_path):
    p=tmp_path/"r.csv"
    p.write_text("study,rr,lower,upper\nOverall,1.54,1.31,1.82\n",encoding="utf-8")
    claims=[{"claim_id":"c1","measure":"RR","estimate":1.54,"lower":1.31,"upper":1.82,"context":"x"}]
    rec=[{"path":str(p),"plot":"forest","mapping":{"label":"study","estimate":"rr","lower":"lower","upper":"upper"}}]
    out=crosscheck_claims(claims,rec)
    assert out["summary"]["matched"]==1
    assert out["checks"][0]["status"]=="MATCHED"

def test_crosscheck_not_found(tmp_path):
    p=tmp_path/"r.csv"
    p.write_text("study,rr,lower,upper\nOverall,1.10,1.00,1.20\n",encoding="utf-8")
    claims=[{"claim_id":"c1","measure":"RR","estimate":1.54,"lower":1.31,"upper":1.82,"context":"x"}]
    rec=[{"path":str(p),"plot":"forest","mapping":{"label":"study","estimate":"rr","lower":"lower","upper":"upper"}}]
    assert crosscheck_claims(claims,rec)["summary"]["not_found"]==1

def test_crosscheck_does_not_confuse_measure_columns(tmp_path):
    p=tmp_path/"r.csv"
    p.write_text("study,hr,lower,upper\nOverall,1.54,1.31,1.82\n",encoding="utf-8")
    claims=[{"claim_id":"c1","measure":"OR","estimate":1.54,"lower":1.31,"upper":1.82,"context":"x"}]
    rec=[{"path":str(p),"plot":"forest","mapping":{"label":"study","estimate":"hr","lower":"lower","upper":"upper"}}]
    assert crosscheck_claims(claims,rec)["summary"]["not_found"]==1
