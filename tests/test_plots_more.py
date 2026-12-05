"""Plot types added in 0.6.0: numbers they compute, inputs they refuse, and final-size QA."""
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

from evifig.journal import load_profile  # noqa: E402
from evifig.plots import (  # noqa: E402
    bland_altman_plot, calibration_table, consort_flow, correlation_plot, cumulative_incidence,
    funnel_plot, grouped_bar_plot, heatmap_plot, kaplan_meier_plot, km_table, manhattan_plot,
    mean_error_plot, mean_interval, net_benefit, network_plot, number_at_risk_table,
    paired_plot, pr_curve, prisma_flow, rob_summary_plot, rob_traffic_light_plot,
    stacked_bar_plot, swimmer_plot, volcano_plot, waterfall_plot, wilson_interval)
from evifig.plots._stats import t_ppf  # noqa: E402
from evifig.plots.survival import _km  # noqa: E402
from evifig.qa import audit_final_size  # noqa: E402
from evifig.styles import apply_style  # noqa: E402


@pytest.fixture(autouse=True)
def style():
    apply_style(load_profile("nature"))
    yield
    plt.close("all")


def test_t_quantiles_match_tables():
    assert t_ppf(0.975, 10) == pytest.approx(2.228139, abs=1e-6)
    assert t_ppf(0.975, 1) == pytest.approx(12.706205, abs=1e-5)
    assert t_ppf(0.025, 4) == pytest.approx(-2.776445, abs=1e-6)


def test_mean_interval_and_wilson():
    n, m, lo, hi = mean_interval([1, 2, 3, 4, 5])
    half = 2.776445 * math.sqrt(2.5) / math.sqrt(5)
    assert (n, m) == (5, 3.0)
    assert (lo, hi) == pytest.approx((3 - half, 3 + half), abs=1e-6)
    assert mean_interval([1, 2, 3], "sd")[2:] == pytest.approx((1.0, 3.0))
    assert wilson_interval(7, 20) == pytest.approx((0.18119, 0.56715), abs=1e-5)


def test_mean_error_plot_returns_group_summaries():
    fig, ax = plt.subplots()
    out = mean_error_plot(ax, ["a"] * 5 + ["b"] * 3, [1, 2, 3, 4, 5, 10, 10, 13], error="sd")
    assert out["a"][:2] == (5, 3.0)
    assert out["b"][1] == pytest.approx(11.0)


def test_paired_plot_drops_incomplete_pairs():
    fig, ax = plt.subplots()
    out = paired_plot(ax, [10, 12, np.nan, 9], [8, 11, 7, np.nan])
    assert out["n_pairs"] == 2 and out["n_dropped"] == 2
    assert out["mean_change"] == pytest.approx(-1.5)


def test_grouped_bar_refuses_signed_or_duplicate_values():
    fig, ax = plt.subplots()
    with pytest.raises(ValueError, match="non-negative"):
        grouped_bar_plot(ax, ["x", "y"], ["a", "a"], [1, -2])
    with pytest.raises(ValueError, match="more than one value"):
        grouped_bar_plot(ax, ["x", "x"], ["a", "a"], [1, 2])


def test_stacked_bar_shares_and_half_up_labels():
    fig, ax = plt.subplots()
    table = stacked_bar_plot(ax, ["q"] * 3, ["lo", "mid", "hi"], [5, 2, 1])
    assert sum(table["q"].values()) == pytest.approx(100)
    labels = sorted(t.get_text() for t in ax.texts)
    assert labels == ["13", "25", "63"]  # 12.5, 25 and 62.5, rounded half up


def test_correlation_and_spearman():
    rng = np.random.default_rng(0)
    x = rng.normal(size=50)
    y = x + rng.normal(size=50)
    fig, ax = plt.subplots()
    out = correlation_plot(ax, x, y)
    assert out["r"] == pytest.approx(np.corrcoef(x, y)[0, 1])
    ranks = lambda v: np.argsort(np.argsort(v))  # noqa: E731 (no ties here)
    rho = correlation_plot(ax, x, y, method="spearman")["r"]
    assert rho == pytest.approx(np.corrcoef(ranks(x), ranks(y))[0, 1])


def test_bland_altman_limits():
    a = np.array([10.0, 12.0, 11.0, 13.0, 9.0])
    b = np.array([9.0, 11.5, 11.0, 12.0, 8.0])
    fig, ax = plt.subplots()
    out = bland_altman_plot(ax, a, b)
    d = a - b
    assert out["bias"] == pytest.approx(d.mean())
    assert out["upper"] == pytest.approx(d.mean() + 1.959964 * d.std(ddof=1), abs=1e-5)


def test_km_greenwood_loglog_interval():
    t, n_risk, n_event, surv, lo, hi = km_table([1, 2, 3, 4, 5], [1, 1, 0, 1, 0])
    assert list(surv) == pytest.approx([0.8, 0.6, 0.3])
    se = math.sqrt(1 / 20) / abs(math.log(0.8))  # first step, by hand
    assert lo[0] == pytest.approx(0.8 ** math.exp(1.959964 * se), abs=1e-4)
    assert hi[0] == pytest.approx(0.8 ** math.exp(-1.959964 * se), abs=1e-4)
    assert list(lo) == pytest.approx([0.2038, 0.1257, 0.0123], abs=1e-4)


def test_cumulative_incidence_with_and_without_competing_events():
    times = [2, 3, 3, 5, 6, 8, 9, 12]
    single = [1, 1, 0, 1, 0, 1, 1, 0]
    x, cif = cumulative_incidence(times, single)
    kx, ky = _km(times, single)
    assert cif[-1] == pytest.approx(1 - ky[-1])
    coded = [1, 2, 0, 1, 0, 2, 1, 0]
    _, c1 = cumulative_incidence(times, coded, cause=1)
    _, c2 = cumulative_incidence(times, coded, cause=2)
    _, k_any = _km(times, [int(e > 0) for e in coded])
    assert c1[-1] + c2[-1] == pytest.approx(1 - k_any[-1])


def test_km_options_and_numbers_at_risk():
    fig, (ax, ax2) = plt.subplots(2, 1, sharex=True)
    t = [1, 2, 3, 4, 5, 6, 7, 8]
    e = [1, 0, 1, 1, 0, 1, 0, 1]
    g = ["A", "B"] * 4
    kaplan_meier_plot(ax, t, e, groups=g, ci=True, censor_marks=True)
    rows = number_at_risk_table(ax2, t, g, at=[0, 4, 8])
    assert rows == {"A": [4, 2, 0], "B": [4, 3, 1]}  # A: 1,3,5,7; B: 2,4,6,8


def test_average_precision_by_hand():
    precision, recall, ap = pr_curve([1, 0, 1, 1, 0], [0.9, 0.8, 0.7, 0.6, 0.5])
    assert ap == pytest.approx(1 / 3 + 1 / 3 * 2 / 3 + 1 / 3 * 3 / 4)
    sk = pytest.importorskip("sklearn.metrics")
    rng = np.random.default_rng(3)
    y = (rng.random(300) < 0.3).astype(int)
    s = np.round(y + rng.normal(size=300), 1)  # rounding makes ties
    assert pr_curve(y, s)[2] == pytest.approx(sk.average_precision_score(y, s))


def test_net_benefit_by_hand():
    y = [1, 1, 0, 0, 0, 1, 0, 0, 0, 0]
    p = [0.9, 0.6, 0.55, 0.3, 0.2, 0.4, 0.1, 0.05, 0.6, 0.15]
    nb = net_benefit(y, p, [0.5])
    # treated: 0.9 (TP), 0.6 (TP), 0.55 (FP), 0.6 (FP) -> 2/10 - 2/10 * 1
    assert nb[0] == pytest.approx(0.0)


def test_calibration_bins_cover_every_case():
    rng = np.random.default_rng(5)
    p = rng.random(203)
    y = (rng.random(203) < p).astype(int)
    rows = calibration_table(y, p, bins=10)
    assert sum(r[0] for r in rows) == 203
    with pytest.raises(ValueError):
        calibration_table(y, p * 2, bins=10)


def test_funnel_uses_inverse_variance_when_no_pooled_estimate():
    rr = np.array([1.2, 1.5, 0.9, 1.3])
    se = np.array([0.1, 0.2, 0.3, 0.15])
    fig, ax = plt.subplots()
    out = funnel_plot(ax, rr, se, contours=True)
    w = 1 / se ** 2
    assert out["pooled"] == pytest.approx(math.exp(np.sum(w * np.log(rr)) / w.sum()))
    assert out["pooled_source"] == "inverse-variance fixed effect"
    assert funnel_plot(ax, rr, se, pooled=1.25)["pooled"] == pytest.approx(1.25)


def test_rob_judgements_are_checked():
    rows = [["low", "Some concerns", "LOW", "High", "low", "High"]]
    fig, ax = rob_traffic_light_plot(["Study A"], rows, tool="rob2")
    assert audit_final_size(fig)["status"] == "PASS"
    with pytest.raises(ValueError, match="not a RoB 2 judgement"):
        rob_traffic_light_plot(["S"], [["Low", "Serious", "Low", "Low", "Low", "Low"]])
    with pytest.raises(ValueError, match="expected 6"):
        rob_traffic_light_plot(["S"], [["Low"] * 5])
    fig, ax = plt.subplots()
    table = rob_summary_plot(ax, [["Low"] * 7 + ["Serious"]], tool="robins-i")
    assert table["Overall risk of bias"]["Serious"] == pytest.approx(100)


def test_prisma_counts_must_add_up():
    good = dict(identified={"Databases": 100}, removed={"Duplicates": 20}, screened=80,
                excluded_screening=60, sought=20, not_retrieved=2, assessed=18,
                excluded_reports={"Wrong design": 8}, included_studies=9, included_reports=10)
    fig, ax, problems = prisma_flow(**good)
    assert problems == []
    assert audit_final_size(fig)["status"] == "PASS"
    assert fig.get_figwidth() * 25.4 <= 183 + 1e-6
    bad = dict(good, screened=81)
    with pytest.raises(ValueError, match="records screened: 81 but 80 expected"):
        prisma_flow(**bad)
    fig, ax, problems = prisma_flow(**bad, strict=False)
    assert any("records screened" in p for p in problems)


def test_consort_counts_must_add_up():
    arms = [{"name": "A", "allocated": 50, "analysed": 48, "excluded_analysis": 2},
            {"name": "B", "allocated": 50, "analysed": 50}]
    fig, ax, problems = consort_flow(assessed=130, excluded=30, randomized=100, arms=arms)
    assert problems == [] and audit_final_size(fig)["status"] == "PASS"
    with pytest.raises(ValueError, match="allocated over all arms"):
        consort_flow(assessed=130, excluded=30, randomized=100,
                     arms=[dict(arms[0], allocated=49, analysed=47), arms[1]])


def test_volcano_counts_and_labels_do_not_collide():
    rng = np.random.default_rng(11)
    fc = rng.normal(0, 1.2, 800)
    p = np.clip(10 ** -(np.abs(fc) * rng.uniform(1, 4, 800)), 1e-300, 1)
    fig = plt.figure(figsize=(3.5, 3))
    ax = fig.add_axes([0.15, 0.15, 0.8, 0.7])
    out = volcano_plot(ax, fc, p, labels=[f"g{i}" for i in range(800)], label_top=15)
    assert out["up"] == int(((fc >= 1) & (p < 0.05)).sum())
    assert len(out["labelled"]) + len(out["skipped"]) == 15
    assert audit_final_size(fig)["status"] == "PASS"
    with pytest.raises(ValueError):
        volcano_plot(ax, [1.0], [0.0])


def test_manhattan_orders_chromosomes_naturally():
    fig, ax = plt.subplots(figsize=(7, 2.5))
    chrom = ["chr10", "chr2", "chrX", "chr1", "chr22", "chr2"]
    centres = manhattan_plot(ax, chrom, [5, 3, 2, 8, 1, 9], [0.5, 0.01, 0.2, 0.3, 0.9, 1e-9])
    assert list(centres) == ["1", "2", "10", "22", "X"]


def test_waterfall_and_swimmer():
    fig, ax = plt.subplots()
    order = waterfall_plot(ax, [10, -50, 30, -5])
    assert list(order) == [2, 0, 3, 1]
    with pytest.raises(ValueError, match="unknown subjects"):
        swimmer_plot(ax, ["a", "b"], [3, 5], events={"Response": (["c"], [1])})


def test_network_and_heatmap_annotations():
    fig, ax = plt.subplots()
    with pytest.raises(ValueError, match="missing from nodes"):
        network_plot(ax, [("A", "B")], nodes=["A"])
    pos = network_plot(ax, [("A", "B"), ("B", "C")], n_studies=[3, 1])
    assert set(pos) == {"A", "B", "C"}
    fig, ax = plt.subplots()
    m = np.array([[1.0, 0.3], [0.3, 1.0]])
    heatmap_plot(ax, m, annotate=True, mask=np.triu(np.ones_like(m, bool), k=1))
    assert sorted(t.get_text() for t in ax.texts) == ["0.30", "1.00", "1.00"]
