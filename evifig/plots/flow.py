"""PRISMA 2020 and CONSORT 2010 flow diagrams, laid out in millimetres.

Box sizes follow from the text they hold, so nothing spills out at any font size. Lines
are wrapped at word boundaries until the diagram fits ``max_width_mm`` (183 mm, a double
journal column, by default). The counts are checked before anything is drawn: records
identified minus records removed must equal records screened, and so on down the
diagram. A diagram whose numbers do not add up raises ``ValueError``; pass
``strict=False`` to draw it anyway and get the problems back.
"""
from matplotlib.patches import FancyBboxPatch

from .schematic import arrow, box, mm_canvas

PHASE_FILL = "#D7E6F5"
HEADER_FILL = "#F0C25E"
OTHER_FILL = "#E8E8E8"
LINE = {"color": "#4D4D4D", "lw": 0.6, "zorder": 3, "solid_capstyle": "butt"}


def _measurer(size, linespacing):
    """Text width and height in mm, the largest over the resolutions the figure is drawn at.

    Text extents depend on the dpi because glyphs snap to pixels: under matplotlib 3.10 a
    six-line label is 12.0 mm tall at 72 dpi but 15.5 mm at 100 dpi. Taking the maximum over
    72 dpi, the screen dpi and the export dpi keeps the text inside its box at each of them.
    """
    import matplotlib as mpl
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    dpis = {72.0, float(mpl.rcParams["figure.dpi"])}
    save = mpl.rcParams["savefig.dpi"]
    dpis.add(float(save) if isinstance(save, (int, float)) else 300.0)
    figs = []
    for dpi in sorted(dpis):
        fig = Figure(dpi=dpi)
        FigureCanvasAgg(fig)
        figs.append((fig, fig.canvas.get_renderer(), 25.4 / dpi))
    cache = {}

    def measure(text, weight="normal"):
        key = (text, weight)
        if key not in cache:
            w = h = 0.0
            for fig, renderer, mm_per_px in figs:
                t = fig.text(0, 0, text, fontsize=size, linespacing=linespacing, fontweight=weight)
                bb = t.get_window_extent(renderer)
                t.remove()
                w, h = max(w, bb.width * mm_per_px), max(h, bb.height * mm_per_px)
            cache[key] = (w, h)
        return cache[key]
    return measure


def _wrap(text, limit, measure, weight="normal"):
    """Wrap each line of ``text`` to ``limit`` mm; continuation lines keep the indent + 2."""
    if text is None:
        return None
    out = []
    for line in text.split("\n"):
        if measure(line, weight)[0] <= limit:
            out.append(line)
            continue
        indent = line[: len(line) - len(line.lstrip())]
        words = line.split()
        cur = indent + words[0]
        for w in words[1:]:
            trial = f"{cur} {w}"
            if measure(trial, weight)[0] <= limit:
                cur = trial
            else:
                out.append(cur)
                cur = indent + "  " + w
        out.append(cur)
    return "\n".join(out)


def _total(x):
    if x is None:
        return 0
    if isinstance(x, dict):
        return sum(int(v) for v in x.values())
    return int(x)


def _fmt(n, thousands):
    return f"{int(n):,}".replace(",", thousands) if thousands else str(int(n))


def _items(title, counts, thousands, indent=""):
    if isinstance(counts, dict):
        lines = [f"{indent}{k} (n = {_fmt(v, thousands)})" for k, v in counts.items()]
        return title + "\n" + "\n".join(lines)
    return f"{title}\n(n = {_fmt(counts, thousands)})"


def _check(pairs, strict):
    problems = [f"{label}: {got:,} but {want:,} expected" for label, got, want in pairs
                if got != want]
    if problems and strict:
        raise ValueError("flow diagram counts do not add up:\n  " + "\n  ".join(problems))
    return problems


def _phase(ax, x, y, w, h, text, size):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                           fc=PHASE_FILL, ec="none", zorder=1)
    ax.add_patch(patch)
    t = ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
                fontweight="bold", rotation=90, zorder=3)
    t._pf_container = patch
    t._pf_container_pad_mm = 0.3
    return patch


def _is_list(text):
    first = text.split("\n", 1)[0]
    return first.rstrip().endswith(":") or text.count("\n") > 1


def _fit(build, max_width_mm, start=90.0, stop=22.0):
    """Largest line cap (mm) whose layout is no wider than ``max_width_mm``."""
    cap = start
    layout = build(cap)
    while layout["width"] > max_width_mm and cap > stop:
        cap -= 1.0
        layout = build(cap)
    return layout


def prisma_flow(*, identified, removed, screened, excluded_screening, sought, not_retrieved,
                assessed, excluded_reports, included_studies, included_reports, other=None,
                strict=True, size=6.0, thousands=",", linespacing=1.2, max_width_mm=183.0):
    """PRISMA 2020 flow diagram for a new systematic review.

    ``identified`` and ``removed`` are dicts of source or reason to count (or plain
    counts), for example ``{"Databases": 1820, "Registers": 112}`` and
    ``{"Duplicate records removed": 402}``. ``excluded_reports`` maps each exclusion reason
    to its count. ``other`` adds the "other methods" column and is a dict with keys
    ``identified``, ``sought``, ``not_retrieved``, ``assessed`` and ``excluded_reports``.

    Checked: identified - removed = screened; screened - excluded = sought;
    sought - not retrieved = assessed; reports assessed - reports excluded, over both
    columns, = reports of included studies; and studies <= reports.
    Returns ``(fig, ax, problems)``.
    """
    pairs = [
        ("records screened", screened, _total(identified) - _total(removed)),
        ("reports sought for retrieval", sought, screened - _total(excluded_screening)),
        ("reports assessed for eligibility", assessed, sought - _total(not_retrieved)),
    ]
    reports_in = assessed - _total(excluded_reports)
    if other:
        pairs.append(("other methods: reports assessed", other["assessed"],
                      other["sought"] - _total(other.get("not_retrieved", 0))))
        reports_in += other["assessed"] - _total(other.get("excluded_reports", 0))
    pairs.append(("reports of included studies", included_reports, reports_in))
    problems = _check(pairs, strict)
    if included_studies > included_reports:
        msg = "studies included exceed the reports of included studies"
        if strict:
            raise ValueError(msg)
        problems.append(msg)

    T = thousands
    raw = {
        "L": [_items("Records identified from:", identified, T),
              _items("Records screened", screened, T),
              _items("Reports sought for retrieval", sought, T),
              _items("Reports assessed for eligibility", assessed, T),
              f"Studies included in review\n(n = {_fmt(included_studies, T)})\n"
              f"Reports of included studies\n(n = {_fmt(included_reports, T)})"],
        "R": [_items("Records removed before screening:", removed, T),
              _items("Records excluded", excluded_screening, T),
              _items("Reports not retrieved", not_retrieved, T),
              _items("Reports excluded:", excluded_reports, T), None],
        "L2": [None] * 5, "R2": [None] * 5,
    }
    if other:
        raw["L2"] = [_items("Records identified from:", other["identified"], T), None,
                     _items("Reports sought for retrieval", other["sought"], T),
                     _items("Reports assessed for eligibility", other["assessed"], T), None]
        raw["R2"] = [None, None, _items("Reports not retrieved", other.get("not_retrieved", 0), T),
                     _items("Reports excluded:", other.get("excluded_reports", {}), T), None]
    heads = ["Identification of studies via databases and registers",
             "Identification of studies via other methods"]
    measure = _measurer(size, linespacing)
    pad, gap_row, gap_col, gap_block, margin = 1.3, 4.0, 7.0, 5.0, 1.5
    phase_w = measure("Screening", "bold")[1] + 2.0

    def build(cap):
        cols = {k: [_wrap(t, cap - 2 * pad, measure) for t in v] for k, v in raw.items()}
        dims = {k: [measure(t) if t else (0.0, 0.0) for t in v] for k, v in cols.items()}
        width = {k: (max(w for w, _ in d) + 2 * pad if any(cols[k]) else 0.0)
                 for k, d in dims.items()}
        x = {"phase": margin}
        x["L"] = margin + phase_w + 2.5
        x["R"] = x["L"] + width["L"] + gap_col
        span0 = x["R"] + width["R"] - x["L"]
        h0 = _wrap(heads[0], span0 - 2 * pad, measure, "bold")
        total = x["R"] + width["R"]
        h1 = None
        if other:
            x["L2"] = total + gap_block
            x["R2"] = x["L2"] + width["L2"] + gap_col
            span1 = x["R2"] + width["R2"] - x["L2"]
            h1 = _wrap(heads[1], span1 - 2 * pad, measure, "bold")
            total = x["R2"] + width["R2"]
        return {"cols": cols, "dims": dims, "w": width, "x": x, "heads": (h0, h1),
                "width": total + margin}

    lay = _fit(build, max_width_mm)
    cols, dims, wd, x = lay["cols"], lay["dims"], lay["w"], lay["x"]
    h0, h1 = lay["heads"]
    head_h = max(measure(h0, "bold")[1], measure(h1, "bold")[1] if h1 else 0) + 2 * pad
    phase_len = {p: measure(p, "bold")[0] + 2 * pad for p in ("Identification", "Included")}
    rows_h = [max(d[i][1] for d in dims.values()) + 2 * pad for i in range(5)]
    rows_h[0] = max(rows_h[0], phase_len["Identification"])
    rows_h[4] = max(rows_h[4], phase_len["Included"])
    width = lay["width"]
    height = margin + head_h + 3.0 + sum(rows_h) + gap_row * 4 + margin
    fig, ax = mm_canvas(width, height)

    top = height - margin
    box(ax, x["L"], top - head_h, x["R"] + wd["R"] - x["L"], head_h, h0, size=size,
        weight="bold", fill=HEADER_FILL, edge=None, pad_mm=pad, linespacing=linespacing)
    if other:
        box(ax, x["L2"], top - head_h, x["R2"] + wd["R2"] - x["L2"], head_h, h1, size=size,
            weight="bold", fill=OTHER_FILL, edge=None, pad_mm=pad, linespacing=linespacing)
    y = top - head_h - 3.0
    centres, boxes = [], {}
    for i, rh in enumerate(rows_h):
        cy = y - rh / 2
        centres.append(cy)
        for key in ("L", "R", "L2", "R2"):
            text = cols[key][i]
            if text is None:
                continue
            bh = dims[key][i][1] + 2 * pad
            if key in ("L", "L2"):  # main boxes a little taller, never taller than the row
                bh = min(rh, bh + 2.0)
            box(ax, x[key], cy - bh / 2, wd[key], bh, text, size=size,
                ha="left" if _is_list(text) else "center", pad_mm=pad, linespacing=linespacing)
            boxes[(key, i)] = (x[key], cy - bh / 2, wd[key], bh)
        y -= rh + gap_row
    for name, (a, b) in {"Identification": (0, 0), "Screening": (1, 3), "Included": (4, 4)}.items():
        y_top = centres[a] + rows_h[a] / 2
        y_bot = centres[b] - rows_h[b] / 2
        _phase(ax, x["phase"], y_bot, phase_w, y_top - y_bot, name, size)

    def down(a, b):
        arrow(ax, (a[0] + a[2] / 2, a[1]), (b[0] + b[2] / 2, b[1] + b[3]))

    def side(a, b, cy):
        arrow(ax, (a[0] + a[2], cy), (b[0], cy))

    for i in range(4):
        down(boxes[("L", i)], boxes[("L", i + 1)])
        if ("R", i) in boxes:
            side(boxes[("L", i)], boxes[("R", i)], centres[i])
    if other:
        down(boxes[("L2", 0)], boxes[("L2", 2)])
        down(boxes[("L2", 2)], boxes[("L2", 3)])
        for i in (2, 3):
            side(boxes[("L2", i)], boxes[("R2", i)], centres[i])
        c, inc = boxes[("L2", 3)], boxes[("L", 4)]
        xm = c[0] + c[2] / 2
        ax.plot([xm, xm], [c[1], centres[4]], **LINE)
        arrow(ax, (xm, centres[4]), (inc[0] + inc[2], centres[4]))
    return fig, ax, problems


def consort_flow(*, assessed, excluded, randomized, arms, strict=True, size=6.0, thousands=",",
                 linespacing=1.2, max_width_mm=183.0):
    """CONSORT 2010 flow diagram for a parallel-group randomised trial.

    ``excluded`` maps each reason to a count (or is a plain count). ``arms`` is a list of
    dicts, one per arm, with ``name``, ``allocated``, ``analysed`` and optionally
    ``received``, ``not_received``, ``lost``, ``discontinued`` and ``excluded_analysis``
    (each a reason-to-count dict or a count).

    Checked: assessed - excluded = randomised; the arms' allocations add up to the number
    randomised; within each arm, received + not received = allocated and analysed +
    excluded from analysis = allocated. Returns ``(fig, ax, problems)``.
    """
    pairs = [("randomized", randomized, assessed - _total(excluded)),
             ("allocated over all arms", sum(a["allocated"] for a in arms), randomized)]
    for a in arms:
        if a.get("received") is not None:
            pairs.append((f"{a['name']}: received + not received",
                          a["received"] + _total(a.get("not_received")), a["allocated"]))
        pairs.append((f"{a['name']}: analysed + excluded from analysis",
                      a["analysed"] + _total(a.get("excluded_analysis")), a["allocated"]))
    problems = _check(pairs, strict)

    T = thousands

    def listed(title, v, indent):
        if isinstance(v, dict):
            return _items(title, v, T, indent=indent)
        return f"{title} (n = {_fmt(v, T)})"  # the title carries its own indent

    def arm_texts(a):
        alloc = [f"Allocated to {a['name']} (n = {_fmt(a['allocated'], T)})"]
        if a.get("received") is not None:
            alloc.append(f"  Received allocated intervention (n = {_fmt(a['received'], T)})")
        if a.get("not_received") is not None:
            alloc.append(listed("  Did not receive allocated intervention", a["not_received"],
                                "    "))
        follow = [listed(title, a[key], "  ") for key, title in
                  (("lost", "Lost to follow-up"), ("discontinued", "Discontinued intervention"))
                  if a.get(key) is not None]
        analysis = [f"Analysed (n = {_fmt(a['analysed'], T)})"]
        if a.get("excluded_analysis") is not None:
            analysis.append(listed("Excluded from analysis", a["excluded_analysis"], "  "))
        return ["\n".join(alloc), "\n".join(follow) or "No losses reported", "\n".join(analysis)]

    raw_arms = [arm_texts(a) for a in arms]
    raw_top = _items("Assessed for eligibility", assessed, T)
    raw_exc = listed("Excluded", excluded, "  ") if isinstance(excluded, dict) \
        else f"Excluded\n(n = {_fmt(excluded, T)})"
    raw_rnd = _items("Randomized", randomized, T)
    measure = _measurer(size, linespacing)
    pad, gap_row, gap_col, margin = 1.3, 5.5, 6.0, 1.5
    phases = ["Enrollment", "Allocation", "Follow-Up", "Analysis"]
    phase_w = measure("Enrollment", "bold")[1] + 2.0
    n = len(arms)

    def build(cap):
        arms_t = [[_wrap(t, cap - 2 * pad, measure) for t in col] for col in raw_arms]
        exc = _wrap(raw_exc, cap - 2 * pad, measure)
        arm_w = max(measure(t)[0] for col in arms_t for t in col) + 2 * pad
        centre_w = max(measure(raw_top)[0], measure(raw_rnd)[0]) + 2 * pad
        exc_w = measure(exc)[0] + 2 * pad
        grid_w = n * arm_w + (n - 1) * gap_col
        left = max(grid_w / 2, centre_w / 2)
        right = max(grid_w / 2, centre_w / 2 + gap_col + exc_w)
        x0 = margin + phase_w + 2.5
        return {"arms": arms_t, "exc": exc, "arm_w": arm_w, "centre_w": centre_w,
                "exc_w": exc_w, "grid_w": grid_w, "cx": x0 + left,
                "width": x0 + left + right + margin}

    lay = _fit(build, max_width_mm)
    texts, arm_w, centre_w, exc_w, cx = (lay["arms"], lay["arm_w"], lay["centre_w"],
                                         lay["exc_w"], lay["cx"])
    exc_txt = lay["exc"]
    phase_len = {p: measure(p, "bold")[0] + 2 * pad for p in phases}
    rows_h = [max(max(measure(col[i])[1] for col in texts) + 2 * pad, phase_len[phases[i + 1]])
              for i in range(3)]
    top_h = measure(raw_top)[1] + 2 * pad
    rnd_h = measure(raw_rnd)[1] + 2 * pad
    exc_h = measure(exc_txt)[1] + 2 * pad
    enroll_h = max(top_h + exc_h + rnd_h + 2 * gap_row, phase_len["Enrollment"])
    width = lay["width"]
    height = margin + enroll_h + sum(rows_h) + 3 * gap_row + margin
    fig, ax = mm_canvas(width, height)

    y = height - margin
    _phase(ax, margin, y - enroll_h, phase_w, enroll_h, "Enrollment", size)
    box(ax, cx - centre_w / 2, y - top_h, centre_w, top_h, raw_top, size=size, pad_mm=pad,
        linespacing=linespacing)
    top_bottom = y - top_h
    rnd_top = y - enroll_h + rnd_h
    mid = (top_bottom + rnd_top) / 2
    ex_x = cx + centre_w / 2 + gap_col
    box(ax, ex_x, mid - exc_h / 2, exc_w, exc_h, exc_txt, size=size,
        ha="left" if _is_list(exc_txt) else "center", pad_mm=pad, linespacing=linespacing)
    box(ax, cx - centre_w / 2, rnd_top - rnd_h, centre_w, rnd_h, raw_rnd, size=size,
        pad_mm=pad, linespacing=linespacing)
    arrow(ax, (cx, top_bottom), (cx, rnd_top))
    arrow(ax, (cx, mid), (ex_x, mid))
    rnd_bottom = rnd_top - rnd_h
    y -= enroll_h + gap_row
    grid_x0 = cx - lay["grid_w"] / 2
    centres = [grid_x0 + i * (arm_w + gap_col) + arm_w / 2 for i in range(n)]
    split = rnd_bottom - gap_row / 2
    ax.plot([cx, cx], [rnd_bottom, split], **LINE)
    if n > 1:
        ax.plot([centres[0], centres[-1]], [split, split], **LINE)
    prev = None
    for r in range(3):
        _phase(ax, margin, y - rows_h[r], phase_w, rows_h[r], phases[r + 1], size)
        for i in range(n):
            text = texts[i][r]
            box(ax, centres[i] - arm_w / 2, y - rows_h[r], arm_w, rows_h[r], text, size=size,
                ha="left" if "\n" in text or r == 0 else "center", pad_mm=pad,
                linespacing=linespacing)
            arrow(ax, (centres[i], split if r == 0 else prev), (centres[i], y))
        prev = y - rows_h[r]
        y -= rows_h[r] + gap_row
    return fig, ax, problems
