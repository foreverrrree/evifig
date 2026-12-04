import numpy as np

def _roc_curve(y_true, y_score):
    y_true = np.asarray(y_true, dtype=int)
    y_score = np.asarray(y_score, dtype=float)
    order = np.argsort(-y_score)
    y = y_true[order]
    pos = max(np.sum(y == 1), 1)
    neg = max(np.sum(y == 0), 1)
    tpr = np.r_[0, np.cumsum(y == 1) / pos, 1]
    fpr = np.r_[0, np.cumsum(y == 0) / neg, 1]
    auc = np.trapezoid(tpr, fpr)
    return fpr, tpr, auc

def roc_plot(ax, y_true, y_score, color=None, label=None):
    fpr, tpr, auc = _roc_curve(y_true, y_score)
    shown = label or f"AUC = {auc:.3f}"
    ax.plot(fpr, tpr, color=color, label=shown)
    ax.plot([0, 1], [0, 1], "--", lw=0.6, color="0.55")
    ax.set(xlim=(0,1), ylim=(0,1), xlabel="1 − specificity", ylabel="Sensitivity")
    ax.legend(frameon=False)
    return ax, auc
