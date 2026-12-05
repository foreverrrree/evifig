from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from .journal import load_profile
from .styles import apply_style, mm_to_inch, SEMANTIC_COLORS
from .plots import (forest_plot, forest_table_plot, distribution_plot, longitudinal_plot,
                    kaplan_meier_plot, roc_plot, heatmap_plot, label_panels)
from .export import export_figure
from .paper.results import load_table

def _size(profile, width_mode="double", height_mm=80):
    f=profile["figure"]
    width_mm=f["width_double_mm"] if width_mode=="double" else f["width_single_mm"]
    return mm_to_inch(width_mm),mm_to_inch(height_mm)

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
                              df[spec["columns"]["group"]] if "group" in spec["columns"] else None)
        elif plot=="roc":
            roc_plot(ax,df[spec["columns"]["truth"]],df[spec["columns"]["score"]],color=color)
        elif plot=="heatmap":
            heatmap_plot(ax,np.asarray(spec["matrix"],dtype=float),
                         row_labels=spec.get("row_labels"),col_labels=spec.get("col_labels"),
                         cmap=spec.get("cmap","viridis"))
        else:
            raise ValueError(f"Unsupported plot type: {plot}")
        if spec.get("title"): ax.set_title(spec["title"])
    label_panels(axes,labels=list(panels.keys()),fontsize=profile.get("font",{}).get("panel_label_pt",8))
    fig.tight_layout()
    out=contract.get("output",{}).get("stem",f"output/{contract['figure_id']}")
    return fig,profile,export_figure(fig,base/out,
        dpi=profile.get("output",{}).get("raster_min_dpi",profile.get("output",{}).get("raster_dpi",300)))
