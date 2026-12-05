import json
from evifig.cli import main

def test_doctor_cli(monkeypatch,capsys):
    monkeypatch.setattr("sys.argv",["evifig","doctor"])
    main()
    out=json.loads(capsys.readouterr().out)
    assert out["overall"]=="PASS"
