import numpy as np
from pubfigure.plots.survival import _km

def test_km_monotone():
    x, y = _km([1,2,3,4], [1,0,1,0])
    assert np.all(np.diff(y) <= 1e-12)
    assert y[-1] <= 1
