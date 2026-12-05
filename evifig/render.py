from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from .journal import load_profile
from .styles import apply_style, mm_to_inch, SEMANTIC_COLORS
from .plots import (forest_plot, forest_table_plot, distribution_plot, longitudinal_plot,
                    kaplan_meier_plot, roc_plot, heatmap_plot, label_panels)
from . import plots as P
from .export import export_figure
from .paper.results import load_table

def _size(profile, width_mode="double", height_mm=80):
    f=profile["figure"]
    width_mm=f["width_double_mm"] if width_mode=="double" else f["width_single_mm"]
    return mm_to_inch(width_mm),mm_to_inch(height_mm)


def _opt(df, cols, key):
    """Column ``key`` if the contract maps it, else None."""
    return df[cols[key]] if key in cols else None


def _labels(ax, spec, xlabel=None, ylabel=None):
    if spec.get("xlabel", xlabel):
        ax.set_xlabel(spec.get("xlabel", xlabel))
    if spec.get("ylabel", ylabel):
        ax.set_ylabel(spec.get("ylabel", ylabel))


# Plot types added in 0.6.0. Each adapter reads the columns named in the contract and the
# options it allows; anything left out keeps the plot function's default.
def _contract_plots():
    def mean_error(ax, df, c, spec, color):
        P.mean_error_plot(ax, df[c["group"]], df[c["value"]], error=spec.get("error", "ci95"),
                          order=spec.get("order"))
        _labels(ax, spec, ylabel=c["value"])

    def violin(ax, df, c, spec, color):
        P.violin_plot(ax, df[c["group"]], df[c["value"]], order=spec.get("order"),
                      show_points=spec.get("show_points", False))
        _labels(ax, spec, ylabel=c["value"])

    def paired(ax, df, c, spec, color):
        P.paired_plot(ax, df[c["before"]], df[c["after"]], color=color,
                      labels=tuple(spec.get("labels", ("Before", "After"))))
        _labels(ax, spec)

    def histogram(ax, df, c, spec, color):
        P.histogram_plot(ax, df[c["value"]], groups=_opt(df, c, "group"),
                         bins=spec.get("bins", "auto"), density=spec.get("density", False))
        _labels(ax, spec, xlabel=c["value"])

    def spaghetti(ax, df, c, spec, color):
        P.spaghetti_plot(ax, df[c["subject"]], df[c["time"]], df[c["value"]],
                         groups=_opt(df, c, "group"))
        _labels(ax, spec, xlabel=c["time"], ylabel=c["value"])

    def grouped_bar(ax, df, c, spec, color):
        P.grouped_bar_plot(ax, df[c["category"]], df[c["group"]], df[c["value"]],
                           lower=_opt(df, c, "lower"), upper=_opt(df, c, "upper"))
        _labels(ax, spec, ylabel=c["value"])

    def stacked_bar(ax, df, c, spec, color):
        P.stacked_bar_plot(ax, df[c["category"]], df[c["segment"]], df[c["value"]],
                           percent=spec.get("percent", True),
                           segment_order=spec.get("segment_order"))
        _labels(ax, spec)

    def correlation(ax, df, c, spec, color):
        P.correlation_plot(ax, df[c["x"]], df[c["y"]], method=spec.get("method", "pearson"),
                           color=color)
        _labels(ax, spec, xlabel=c["x"], ylabel=c["y"])

    def bland_altman(ax, df, c, spec, color):
        P.bland_altman_plot(ax, df[c["a"]], df[c["b"]], percent=spec.get("percent", False),
                            color=color)
        _labels(ax, spec)

    def cumulative_incidence(ax, df, c, spec, color):
        P.cumulative_incidence_plot(ax, df[c["time"]], df[c["event"]], _opt(df, c, "group"),
                                    cause=spec.get("cause", 1))
        _labels(ax, spec)

    def waterfall(ax, df, c, spec, color):
        P.waterfall_plot(ax, df[c["value"]], _opt(df, c, "category"), order=spec.get("order"))
        _labels(ax, spec)

    def volcano(ax, df, c, spec, color):
        P.volcano_plot(ax, df[c["log2fc"]], df[c["p"]], labels=_opt(df, c, "label"),
                       fc_threshold=spec.get("fc_threshold", 1.0),
                       p_threshold=spec.get("p_threshold", 0.05),
                       label_top=spec.get("label_top", 10))

    def manhattan(ax, df, c, spec, color):
        P.manhattan_plot(ax, df[c["chrom"]], df[c["pos"]], df[c["p"]],
                         threshold=spec.get("threshold", 5e-8),
                         suggestive=spec.get("suggestive", 1e-5))

    def pr_curve(ax, df, c, spec, color):
        P.pr_curve_plot(ax, df[c["truth"]], df[c["score"]], colors=[color])

    def calibration(ax, df, c, spec, color):
        P.calibration_plot(ax, df[c["truth"]], df[c["prob"]], bins=spec.get("bins", 10),
                           strategy=spec.get("strategy", "quantile"), color=color)

    def decision_curve(ax, df, c, spec, color):
        P.decision_curve_plot(ax, df[c["truth"]], df[c["prob"]], colors=[color],
                              label=spec.get("label", "Model"))

    def funnel(ax, df, c, spec, color):
        P.funnel_plot(ax, df[c["estimate"]], df[c["se"]], ratio=spec.get("ratio", True),
                      pooled=spec.get("pooled"), contours=spec.get("contours", False),
                      xlabel=spec.get("xlabel"), color=color)

    def rob_summary(ax, df, c, spec, color):
        cols = list(c["judgements"])
        P.rob_summary_plot(ax, df[cols].values.tolist(), tool=spec.get("tool", "rob2"),
                           overall=spec.get("overall", True), domains=spec.get("domains"),
                           weights=_opt(df, c, "weight"))

    def network(ax, df, c, spec, color):
        P.network_plot(ax, list(zip(df[c["a"]], df[c["b"]])), n_studies=_opt(df, c, "k"),
                       edge_labels=spec.get("edge_labels", False))

    return {k: v for k, v in locals().items() if callable(v)}


CONTRACT_PLOTS = _contract_plots()

def render_contract(contract, base_dir="."):
    profile=load_profile(contract["journal"]["target"]); colors=apply_style(profile)
    width_mode=contract.get("size",{}).get("width","double")
    height_mm=contract.get("size",{}).get("height_mm",80)
    figsize=_size(profile,width_mode,height_mm); panels=contract["panels"]; base=Path(base_dir)

    if len(panels)==1:
        label,spec=next(iter(panels.items()))
        if spec.get("plot")=="forest" and spec.get("publication_table",False):
            df=load_table(base/spec["source"]); cols=spec["columns"]
            color=colors.get(spec.get("semantic_color","intervention"),colors["intervention"])
            weights=df[cols["weight"]] if "weight" in cols and cols["weight"] in df.columns else None
            fig,axes=forest_table_plot(labels=df[cols["label"]],estimates=df[cols["estimate"]],
                lower=df[cols["lower"]],upper=df[cols["upper"]],null=spec.get("null",1.0),
                ratio=spec.get("ratio",True),xlabel=spec.get("xlabel"),weights=weights,
                color=color,figsize=figsize,panel_label=label)
            out=contract.get("output",{}).get("stem",f"output/{contract['figure_id']}")
            return fig,profile,export_figure(fig,base/out,
                dpi=profile.get("output",{}).get("raster_min_dpi",profile.get("output",{}).get("raster_dpi",300)))

    fig,axes=plt.subplots(1,len(panels),figsize=figsize,squeeze=False); axes=axes.ravel().tolist()
    for ax,(label,spec) in zip(axes,panels.items()):
        plot=spec["plot"]; source=spec.get("source")
        df=load_table(base/source) if source else None
        color=colors.get(spec.get("semantic_color","intervention"),colors["intervention"])
        if plot=="forest":
            forest_plot(ax,df[spec["columns"]["label"]],df[spec["columns"]["estimate"]],
                        df[spec["columns"]["lower"]],df[spec["columns"]["upper"]],
                        null=spec.get("null",1.0),ratio=spec.get("ratio",True),
                        color=color,xlabel=spec.get("xlabel"))
        elif plot=="distribution":
            distribution_plot(ax,df[spec["columns"]["group"]],df[spec["columns"]["value"]])
            ax.set_ylabel(spec.get("ylabel",spec["columns"]["value"]))
        elif plot=="longitudinal":
            longitudinal_plot(ax,df[spec["columns"]["time"]],df[spec["columns"]["estimate"]],
                df[spec["columns"]["lower"]] if "lower" in spec["columns"] else None,
                df[spec["columns"]["upper"]] if "upper" in spec["columns"] else None,color=color)
            ax.set_xlabel(spec.get("xlabel",spec["columns"]["time"]))
            ax.set_ylabel(spec.get("ylabel",spec["columns"]["estimate"]))
        elif plot=="survival":
            kaplan_meier_plot(ax,df[spec["columns"]["time"]],df[spec["columns"]["event"]],
                              df[spec["columns"]["group"]] if "group" in spec["columns"] else None,
                              ci=spec.get("ci",False),censor_marks=spec.get("censor_marks",False))
        elif plot=="roc":
            roc_plot(ax,df[spec["columns"]["truth"]],df[spec["columns"]["score"]],color=color)
        elif plot=="heatmap":
            heatmap_plot(ax,np.asarray(spec["matrix"],dtype=float),
                         row_labels=spec.get("row_labels"),col_labels=spec.get("col_labels"),
                         cmap=spec.get("cmap","viridis"))
        elif plot in CONTRACT_PLOTS:
            CONTRACT_PLOTS[plot](ax,df,spec.get("columns",{}),spec,color)
            _labels(ax,spec)  # xlabel and ylabel from the contract win over the defaults
        else:
            supported=["forest","distribution","longitudinal","survival","roc","heatmap",*CONTRACT_PLOTS]
            raise ValueError(f"Unsupported plot type: {plot}; use one of {', '.join(supported)}")
        if spec.get("title"): ax.set_title(spec["title"])
    label_panels(axes,labels=list(panels.keys()),fontsize=profile.get("font",{}).get("panel_label_pt",8))
    fig.tight_layout()
    out=contract.get("output",{}).get("stem",f"output/{contract['figure_id']}")
    return fig,profile,export_figure(fig,base/out,
        dpi=profile.get("output",{}).get("raster_min_dpi",profile.get("output",{}).get("raster_dpi",300)))
