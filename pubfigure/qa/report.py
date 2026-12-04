from pathlib import Path
import xml.etree.ElementTree as ET

def _font_sizes(fig):
    sizes=[]
    for ax in fig.axes:
        texts=[ax.title,ax.xaxis.label,ax.yaxis.label]+list(ax.texts)
        texts+=list(ax.get_xticklabels())+list(ax.get_yticklabels())
        for t in texts:
            if t.get_text(): sizes.append(float(t.get_fontsize()))
    return sizes

def _clipped_text(fig):
    fig.canvas.draw(); renderer=fig.canvas.get_renderer(); fb=fig.bbox; clipped=[]
    for ax_i,ax in enumerate(fig.axes):
        authored=list(ax.texts)+[ax.title,ax.xaxis.label,ax.yaxis.label]
        for t in authored:
            if not t.get_visible() or not t.get_text(): continue
            try: b=t.get_window_extent(renderer=renderer)
            except Exception: continue
            if b.x0<fb.x0-1 or b.y0<fb.y0-1 or b.x1>fb.x1+1 or b.y1>fb.y1+1:
                clipped.append({"axis":ax_i,"text":t.get_text()[:60]})
    return clipped

def check_figure(fig,profile):
    min_pt=profile.get("font",{}).get("body_min_pt",profile.get("font",{}).get("minimum_pt",5))
    sizes=_font_sizes(fig); clipped=_clipped_text(fig)
    width_mm=fig.get_figwidth()*25.4; height_mm=fig.get_figheight()*25.4
    max_h=profile.get("figure",{}).get("max_height_mm")
    dims_ok=max_h is None or height_mm<=max_h+0.5
    return {
      "minimum_font":{"status":"PASS" if not [s for s in sizes if s<min_pt] else "FAIL",
                      "minimum_allowed_pt":min_pt,"observed_min_pt":min(sizes) if sizes else None},
      "clipping":{"status":"PASS" if not clipped else "FAIL","items":clipped},
      "dimensions":{"status":"PASS" if dims_ok else "FAIL",
                    "width_mm":round(width_mm,2),"height_mm":round(height_mm,2),
                    "max_height_mm":max_h},
    }

def check_svg(path):
    path=Path(path)
    try:
        root=ET.parse(path).getroot()
        text_nodes=[e for e in root.iter() if e.tag.endswith("text")]
        return {"status":"PASS" if text_nodes else "WARN","text_nodes":len(text_nodes)}
    except Exception as e:
        return {"status":"FAIL","error":str(e)}

def check_pdf(path):
    try:
        from pypdf import PdfReader
        r=PdfReader(str(path))
        return {"status":"PASS" if len(r.pages)>0 else "FAIL","pages":len(r.pages)}
    except Exception as e:
        return {"status":"FAIL","error":str(e)}

def overall_status(report):
    statuses=[]
    def walk(x):
        if isinstance(x,dict):
            if "status" in x: statuses.append(x["status"])
            for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(report)
    return "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")

def run_qa(fig=None,profile=None,svg_path=None,pdf_path=None):
    report={}
    if fig is not None and profile is not None: report["figure"]=check_figure(fig,profile)
    if svg_path is not None: report["svg_editable_text"]=check_svg(svg_path)
    if pdf_path is not None: report["pdf_integrity"]=check_pdf(pdf_path)
    report["overall_status"]=overall_status(report)
    return report
