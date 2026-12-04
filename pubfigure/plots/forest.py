import numpy as np
import matplotlib.pyplot as plt

def validate_forest_data(estimates, lower, upper, ratio=True):
    estimates = np.asarray(estimates, dtype=float)
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)
    if not (len(estimates) == len(lower) == len(upper)):
        raise ValueError("estimates, lower, and upper must have the same length")
    if np.any(~np.isfinite(estimates)) or np.any(~np.isfinite(lower)) or np.any(~np.isfinite(upper)):
        raise ValueError("forest plot values must be finite")
    if np.any(lower > estimates) or np.any(estimates > upper):
        raise ValueError("each confidence interval must satisfy lower <= estimate <= upper")
    if ratio and (np.any(estimates <= 0) or np.any(lower <= 0) or np.any(upper <= 0)):
        raise ValueError("ratio measures require strictly positive estimates and confidence limits")
    return estimates, lower, upper

NICE_RATIO_TICKS = np.array([0.1,0.125,0.15,0.2,0.25,0.3,0.4,0.5,0.6,0.75,
                             1,1.25,1.5,2,2.5,3,4,5,6,8,10],dtype=float)

def set_ratio_axis(ax, lower, upper, null=1.0, max_ticks=6):
    """Log x axis padded around the CIs and the null, labelled 1, 1.5, 2 rather than 10^0.

    Ticks come from NICE_RATIO_TICKS when at least two fall inside the limits; otherwise
    matplotlib's log locator is kept but its labels are written as plain numbers.
    """
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter, NullLocator
    ax.set_xscale("log")
    lo=min(float(np.min(lower)),float(null)); hi=max(float(np.max(upper)),float(null))
    log_lo,log_hi=np.log(lo),np.log(hi); pad=max((log_hi-log_lo)*0.12,0.045)
    xlo,xhi=np.exp(log_lo-pad),np.exp(log_hi+pad); ax.set_xlim(xlo,xhi)
    plain=FuncFormatter(lambda x,pos: f"{x:g}")
    ticks=NICE_RATIO_TICKS[(NICE_RATIO_TICKS>=xlo)&(NICE_RATIO_TICKS<=xhi)]
    if len(ticks)>max_ticks:
        ids=np.linspace(0,len(ticks)-1,max_ticks).round().astype(int); ticks=ticks[np.unique(ids)]
    if len(ticks)>=2:
        ax.xaxis.set_major_locator(FixedLocator(ticks))
        ax.xaxis.set_minor_locator(NullLocator())
    else:
        ax.xaxis.set_minor_formatter(NullFormatter())
    ax.xaxis.set_major_formatter(plain)
    return ax

def forest_plot(ax, labels, estimates, lower, upper, null=1.0, ratio=True,
                marker="s", color=None, xlabel=None):
    estimates, lower, upper = validate_forest_data(estimates, lower, upper, ratio=ratio)
    y = np.arange(len(labels))[::-1]
    xerr = np.vstack([estimates - lower, upper - estimates])
    ax.errorbar(estimates, y, xerr=xerr, fmt=marker, capsize=0,
                color=color, markerfacecolor=color, markeredgecolor=color)
    ax.axvline(null, lw=0.6, ls="--", color="0.45")
    ax.set_yticks(y, labels)
    if ratio: set_ratio_axis(ax, lower, upper, null)
    if xlabel: ax.set_xlabel(xlabel)
    ax.margins(y=0.15)
    return ax

def forest_table_plot(labels, estimates, lower, upper, *, null=1.0, ratio=True,
                      xlabel=None, effect_label="Effect (95% CI)", weights=None,
                      weight_label="Weight", color="#0072B2", marker="s",
                      figsize=(7.2, 3.6), decimals=2, panel_label=None):
    labels=[str(x) for x in labels]
    estimates,lower,upper=validate_forest_data(estimates,lower,upper,ratio=ratio)
    n=len(labels)
    if n==0: raise ValueError("forest plot requires at least one row")
    if len(labels)!=n: raise ValueError("labels and estimates must have the same length")
    if weights is not None:
        weights=np.asarray(weights,dtype=float)
        if len(weights)!=n: raise ValueError("weights must have the same length as estimates")

    cols=4 if weights is not None else 3
    ratios=[2.6,3.2,2.05,1.0] if weights is not None else [2.6,3.2,2.05]
    fig=plt.figure(figsize=figsize)
    gs=fig.add_gridspec(1,cols,width_ratios=ratios,wspace=0.04)
    ax_label=fig.add_subplot(gs[0,0]); ax_effect=fig.add_subplot(gs[0,1],sharey=ax_label)
    ax_values=fig.add_subplot(gs[0,2],sharey=ax_label)
    ax_weight=fig.add_subplot(gs[0,3],sharey=ax_label) if weights is not None else None

    y=np.arange(n)[::-1]
    xerr=np.vstack([estimates-lower,upper-estimates])
    ax_effect.errorbar(estimates,y,xerr=xerr,fmt=marker,capsize=0,color=color,
                       markerfacecolor=color,markeredgecolor=color,markersize=4.2,linewidth=0.8)
    ax_effect.axvline(null,lw=0.6,ls="--",color="0.5",zorder=0)

    if ratio:
        set_ratio_axis(ax_effect, lower, upper, null)
    else:
        lo=min(float(np.min(lower)),float(null)); hi=max(float(np.max(upper)),float(null))
        span=max(hi-lo,1e-9); ax_effect.set_xlim(lo-0.08*span,hi+0.08*span)

    ax_effect.set_xlabel(xlabel or ("Ratio measure" if ratio else "Effect"))
    ax_effect.set_yticks(y,[]); ax_effect.spines["left"].set_visible(False); ax_effect.tick_params(axis="y",length=0)

    header_y=n+0.05; ymax=n+0.35
    for ax in [ax_label,ax_values]+([ax_weight] if ax_weight is not None else []):
        ax.set_xlim(0,1); ax.set_ylim(-0.75,ymax); ax.axis("off")
    ax_effect.set_ylim(-0.75,ymax)

    for yi,label in zip(y,labels): ax_label.text(0,yi,label,va="center",ha="left")
    fmt=f"{{:.{decimals}f}} ({{:.{decimals}f}}–{{:.{decimals}f}})"
    for yi,est,lo,hi in zip(y,estimates,lower,upper):
        ax_values.text(0,yi,fmt.format(est,lo,hi),va="center",ha="left")

    left_header="Study / subgroup"
    if panel_label: left_header=f"{panel_label}   {left_header}"
    ax_label.text(0,header_y,left_header,va="bottom",ha="left",fontweight="bold")
    ax_values.text(0,header_y,effect_label,va="bottom",ha="left",fontweight="bold")
    if ax_weight is not None:
        for yi,w in zip(y,weights): ax_weight.text(1,yi,f"{w:.1f}%",va="center",ha="right")
        ax_weight.text(1,header_y,weight_label,va="bottom",ha="right",fontweight="bold")

    bottom=0.18
    fig.subplots_adjust(left=0.035,right=0.99,top=0.94,bottom=bottom)
    # In a short figure 18% of the height is too little for tick labels and the x label;
    # raise the bottom margin just enough to keep them 1 mm inside the canvas.
    fig.canvas.draw()
    below=fig.dpi/25.4*1.0-ax_effect.get_tightbbox(fig.canvas.get_renderer()).y0
    if below>0:
        fig.subplots_adjust(bottom=bottom+below/fig.bbox.height)
    axes={"labels":ax_label,"effect":ax_effect,"values":ax_values}
    if ax_weight is not None: axes["weights"]=ax_weight
    return fig,axes
