from pubfigure.plots.roc import _roc_curve

def test_roc_perfect():
    fpr, tpr, auc = _roc_curve([0,0,1,1], [0.1,0.2,0.8,0.9])
    assert auc > 0.99
