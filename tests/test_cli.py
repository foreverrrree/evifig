import json
from pubfigure.cli import main

def test_doctor_cli(monkeypatch,capsys):
    monkeypatch.setattr("sys.argv",["pubfigure","doctor"])
    main()
    out=json.loads(capsys.readouterr().out)
    assert out["overall"]=="PASS"
