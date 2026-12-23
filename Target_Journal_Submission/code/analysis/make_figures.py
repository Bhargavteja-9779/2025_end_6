"""All manuscript figures (PNG 600 dpi + PDF) and the graphical abstract, generated from results files only."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from avopv.utils import PATHS

R, F = PATHS["results"], PATHS["figures"]; os.makedirs(F, exist_ok=True)
rd = lambda n: pd.read_csv(os.path.join(R, n))
# fixed entity -> colour mapping (validated default categorical order; colour follows the method, never its rank)
COL = {"AV-A": "#257de0", "AV-U": "#f47230", "B4-cusum": "#00b894", "B4-cusum-50k": "#f2a600", "B5-ewma": "#ee7fac",
       "B3-pchart": "#008a17", "B7-CTM": "#6a4ce2", "B1-binom": "#ec4647", "B6-QT2-cusum": "#7a7a7a",
       "B4-cusum-2k": "#00b894", "B5-ewma-2k": "#ee7fac"}
NAME = {"AV-A": "AV-OPV, adaptive sampling", "AV-U": "AV-OPV, uniform sampling", "B4-cusum": "Bernoulli CUSUM (oracle horizon)",
        "B4-cusum-50k": "Bernoulli CUSUM (50,000 design)", "B4-cusum-2k": "Bernoulli CUSUM (2,000 design)", "B5-ewma": "EWMA (oracle horizon)",
        "B5-ewma-2k": "EWMA (2,000 design)", "B3-pchart": "p-chart / Bonferroni binomial", "B1-binom": "Periodic binomial test",
        "B6-QT2-cusum": "Q/T\u00b2 CUSUM (label-free)", "B7-CTM": "Conformal test martingale (label-free)", "AV-A-DR": "AV-OPV, doubly robust"}
COL.update({"AV-U-lab": "#00b894", "AV-A-lab": "#1757ac", "B9-PR-CMEB": "#6a4ce2"})  # AV-U-lab shares aqua with B4; they never share a figure
NAME.update({"AV-U-lab": "AV-OPV, referenced-subsequence bet", "B9-PR-CMEB": "Risk tracking (CM-EB)", "B8-bias-cusum": "Bias CUSUM"})
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "lines.linewidth": 1.6, "savefig.dpi": 600})
P0, ALPHA = 0.10, 0.05


def save(fig, name):
    fig.savefig(os.path.join(F, f"{name}.png"), bbox_inches="tight", facecolor="white")
    fig.savefig(os.path.join(F, f"{name}.pdf"), bbox_inches="tight", facecolor="white"); plt.close(fig)


def spread(ys, gap):
    """Return label y-positions (same order) moved apart by at least `gap`, preserving order."""
    o = np.argsort(ys); out = np.array(ys, float)[o]
    for i in range(1, len(out)): out[i] = max(out[i], out[i - 1] + gap)
    res = np.empty_like(out); res[o] = out; return res


def refline(ax, y, label, horizontal=True):
    (ax.axhline if horizontal else ax.axvline)(y, color=TXT2, lw=1.0, ls=(0, (6, 4)), zorder=1)


# ------------------------------------------------------------------ Fig 1: workflow schematic
def fig1():
    fig, ax = plt.subplots(figsize=(7.2, 3.0)); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
    fs = 6.6
    boxes = [(0.5, 23, 17, 13, "Routine spectrum\n$x_t$ (every sample)"), (20.5, 23, 18, 13, "PLS prediction $\\hat y_t$;\nT\u00b2, Q, bagged\nspread"),
             (41.5, 23, 18, 13, "Exceedance proxy $g_t$\n\u2192 sampling\nprobability $\\pi_t$"), (62.5, 23, 15, 13, "Reference\nanalysis with\nprobability $\\pi_t$"),
             (80.5, 23, 19, 13, "Error indicator\n$E_t=1\\{|\\hat y_t-y_t|>\\lambda\\}$"),
             (41.5, 2, 36, 14, "Betting e-process\n$W_t=W_{t-1}\\,\\{1+\\kappa_t(Z_t-p_0)\\}$, $W_0=1$\n$Z_t=S_tE_t/\\pi_t$, $\\kappa_t$ predictable"),
             (80.5, 2, 19, 14, "Alarm as soon as\n$W_t\\geq 1/\\alpha$")]
    for x, y, w, h, t in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.2", fc="#f3f7fd", ec="#257de0", lw=1))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=TXT, linespacing=1.35)
    arr = lambda a, b: ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, color=TXT2, lw=1))
    arr((17.8, 29.5), (20.2, 29.5)); arr((38.8, 29.5), (41.2, 29.5)); arr((59.8, 29.5), (62.2, 29.5)); arr((77.8, 29.5), (80.2, 29.5))
    arr((90, 22.6), (72, 16.4)); arr((77.8, 9), (80.2, 9)); arr((50.5, 22.6), (50.5, 16.4))
    ax.text(0.5, 9, "H\u2080: P(|error| > \u03bb | past) \u2264 p\u2080 at every time\n"
            "Guarantee: P(false alarm ever) \u2264 \u03b1\n(Ville's inequality), for any deployment\nlength and any proxy quality", fontsize=fs, color=TXT, va="center", linespacing=1.35)
    save(fig, "fig1_workflow")


# ------------------------------------------------------------------ Fig 2: validity
def fig2():
    v = rd("exp_validity_summary.csv"); v = v[v.null == "iid_boundary"]
    order = ["AV-A", "AV-U", "B3-pchart", "B4-cusum", "B5-ewma", "B4-cusum-50k", "B1-binom"]
    lp = rd("../tables/table_long_horizon.csv") if False else None
    h = rd("exp_long_horizon_summary.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1, 1.15]))
    rng = np.random.default_rng(0)
    for i, m in enumerate(order):
        g = v[v.method == m]; y = np.full(len(g), i) + rng.uniform(-0.18, 0.18, len(g))
        a.scatter(g.fa, y, s=14, color=COL[m], edgecolor="white", linewidth=0.6, zorder=3)
        a.plot([g.fa.mean()] * 2, [i - 0.3, i + 0.3], color=TXT, lw=1.4, zorder=4)
    a.set_yticks(range(len(order))); a.set_yticklabels([NAME[m] for m in order]); a.invert_yaxis()
    a.axvline(ALPHA, color=TXT2, lw=1.0, ls=(0, (6, 4))); a.text(ALPHA + 0.004, len(order) - 0.45, "\u03b1 = 0.05", color=TXT2, ha="left", fontsize=7)
    a.set_xlabel("False-alarm rate over 2,000 samples\n(21 units \u00d7 1,000 streams; bar = mean)"); a.set_title("a  Boundary null (p = p\u2080)", loc="left", fontsize=8.5, color=TXT)
    a.grid(axis="y", visible=False)
    hz = [2000, 5000, 10000, 20000]
    lines = [("AV-A", "-"), ("AV-U", "-"), ("B4-cusum-2k", "--"), ("B5-ewma-2k", "--"), ("B3-pchart", "-"), ("B4-cusum-50k", "-")]
    ends = []
    for m, ls in lines:
        g = h[(h.method == m)].groupby("horizon").fa.mean().reindex(hz)
        b.plot(hz, g.values, color=COL[m], ls=ls, marker="o", ms=3.5, mec="white", mew=0.6); ends.append(g.values[-1])
    for (m, _), y0, y1 in zip(lines, ends, spread(ends, 0.036)):
        b.annotate(f"{NAME[m]} ({y0:.3f})", (hz[-1], y0), xytext=(21000, y1), textcoords="data", va="center", fontsize=6.3, color=TXT,
                   arrowprops=dict(arrowstyle="-", color="#b0b0b0", lw=0.5) if abs(y1 - y0) > 0.005 else None)
    b.axhline(ALPHA, color=TXT2, lw=1.0, ls=(0, (6, 4))); b.text(2000, ALPHA + 0.012, "\u03b1", color=TXT2, fontsize=7)
    b.set_xscale("log"); b.set_xticks(hz); b.set_xticklabels(["2k", "5k", "10k", "20k"]); b.minorticks_off()
    b.set_xlabel("Deployment length (samples)"); b.set_ylabel("Cumulative false-alarm rate (mean of 13 units)")
    b.set_title("b  Long deployment, boundary null", loc="left", fontsize=8.5, color=TXT); b.set_xlim(1800, 20000)
    b.set_ylim(0, 0.55)
    save(fig, "fig2_validity")


# ------------------------------------------------------------------ Fig 3: detection delay
def fig3():
    s = rd("exp_main_summary.csv"); sc = rd("scenarios.csv").set_index("unit")
    harm = sc[sc.rate_tgt > P0].sort_values("rate_tgt").index.tolist()
    ms = ["AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    off = dict(zip(ms, np.linspace(-0.27, 0.27, len(ms))))
    for m in ms:
        g = s[s.method == m].set_index("scenario").reindex(harm)
        ax.scatter(g.rmd, np.arange(len(harm)) + off[m], s=18, color=COL[m], edgecolor="white", linewidth=0.6, zorder=3, label=NAME[m])
    ax.set_yticks(range(len(harm))); ax.set_yticklabels([f"{u}  (p\u2081 = {sc.loc[u, 'rate_tgt']:.2f})" for u in harm]); ax.invert_yaxis()
    ax.set_xlabel("Restricted mean detection delay (samples after the change; 1,500 = not detected)"); ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=7, handletextpad=0.3); ax.set_xlim(0, 1550)
    save(fig, "fig3_delay")


# ------------------------------------------------------------------ Fig 4: specificity of label-free monitors
def fig4():
    s = rd("exp_main_summary.csv"); sc = rd("scenarios.csv").set_index("unit")
    units = ["S01", "S11", "S02", "S03", "S13"]; ms = ["AV-A", "B4-cusum", "B6-QT2-cusum", "B7-CTM"]
    fig, ax = plt.subplots(figsize=(7.2, 2.8)); w = 0.18
    for j, m in enumerate(ms):
        g = s[s.method == m].set_index("scenario").reindex(units)
        anyal = g.fa_pre + (1 - g.fa_pre) * g.power.fillna(0)
        x = np.arange(len(units)) + (j - 1.5) * w
        ax.bar(x, anyal, width=w * 0.88, color=COL[m], label=NAME[m], zorder=3)
        for xi, yi in zip(x, anyal):
            if yi < 0.02: ax.text(xi, 0.012, f"{yi:.2f}", ha="center", va="bottom", fontsize=5.8, color=TXT2)
    ax.set_xticks(range(len(units)))
    ax.set_xticklabels([f"{u}\n{'benign' if sc.loc[u, 'rate_tgt'] <= P0 else 'harmful, near p\u2080'}\np\u2081 = {sc.loc[u, 'rate_tgt']:.3f}" for u in units], fontsize=7)
    ax.set_ylabel("P(alarm within 2,000 samples)"); ax.set_ylim(0, 1.05); ax.grid(axis="x", visible=False)
    ax.legend(ncol=2, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 1.22))
    save(fig, "fig4_specificity")


# ------------------------------------------------------------------ Fig 5: when does adaptive sampling help
def fig5():
    lim = rd("exp_robustness_limit.csv"); b = rd("exp_budget_summary.csv")
    fig, (a, c) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(wspace=0.45))
    piv = lim[lim.rate_tgt > lim.p0].pivot_table(index=["scenario", "lam_q"], columns="method", values="rmd").reset_index()
    piv["ratio"] = piv["AV-A"] / piv["AV-U"]
    for sc_, g in piv.groupby("scenario"):
        a.plot(g.lam_q, g.ratio, color="#c9c9c9", lw=0.9, marker="o", ms=2.5, zorder=2)
    med = piv.groupby("lam_q").ratio.median()
    a.plot(med.index, med.values, color=COL["AV-A"], lw=2, marker="o", ms=4, mec="white", zorder=3)
    a.annotate("median over scenarios", (med.index[-1], med.values[-1]), xytext=(-4, -12), textcoords="offset points", ha="right", fontsize=6.5, color=TXT)
    a.axhline(1, color=TXT2, lw=1.0, ls=(0, (6, 4)))
    a.set_xticks([0.90, 0.95, 0.99]); a.set_xticklabels(["0.90\n(p\u2080 = 0.20)", "0.95\n(p\u2080 = 0.10)", "0.99\n(p\u2080 = 0.02)"])
    a.set_xlabel("Acceptance limit \u03bb = validation |error| quantile"); a.set_ylabel("Delay ratio adaptive / uniform\n(< 1: adaptive faster)")
    a.set_title("a  Adaptive sampling vs uniform (b = 0.10)", loc="left", fontsize=8.5, color=TXT)
    t = b.groupby(["b", "method"]).rmd.mean().unstack()
    ms_ = ["AV-A", "AV-U", "B4-cusum", "B4-cusum-50k"]; ends = [t[m].iloc[-1] for m in ms_]
    for m in ms_: c.plot(t.index, t[m], color=COL[m], marker="o", ms=3.5, mec="white", mew=0.6)
    for m, y0, y1 in zip(ms_, ends, spread(ends, 34)):
        c.annotate(NAME[m], (t.index[-1], y0), xytext=(0.215, y1), textcoords="data", va="center", fontsize=6.2, color=TXT)
    c.set_xscale("log"); c.set_xticks([0.02, 0.05, 0.10, 0.20]); c.set_xticklabels(["2 %", "5 %", "10 %", "20 %"]); c.minorticks_off()
    c.set_xlabel("Reference budget b (fraction of samples analysed)"); c.set_ylabel("Mean restricted delay (harmful units)")
    c.set_title("b  Budget", loc="left", fontsize=8.5, color=TXT); c.set_xlim(0.018, 0.2)
    save(fig, "fig5_adaptive_budget")


# ------------------------------------------------------------------ Fig 6: error analysis
def fig6():
    e = rd("exp_error_analysis.csv"); e = e[e.proxy_auc.notna() & (e.rate_tgt < 0.95)]
    fig, (a, c) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(wspace=0.4))
    a.scatter(e.proxy_auc, e.var_ratio_adaptive, s=22, color=COL["AV-A"], edgecolor="white", linewidth=0.6, zorder=3)
    for r in e.itertuples(): a.annotate(r.unit, (r.proxy_auc, r.var_ratio_adaptive), xytext=(3, 2), textcoords="offset points", fontsize=6, color=TXT)
    a.axhline(1, color=TXT2, lw=1.0, ls=(0, (6, 4)))
    a.set_xlabel("Proxy discrimination on target (AUC of g for exceedance)"); a.set_ylabel("Variance ratio, adaptive / uniform IPW\n(< 1: adaptive more efficient)")
    a.set_title("a  Proxy quality on the target domain", loc="left", fontsize=8.5, color=TXT)
    c.scatter(e.bias_over_lambda.abs(), 1 - e.rate_after_bias_removal / e.rate_tgt, s=22, color=COL["AV-A"], edgecolor="white", linewidth=0.6, zorder=3)
    near0 = [r.unit for r in e.itertuples() if abs(r.bias_over_lambda) < 0.05]
    for r in e.itertuples():
        if r.unit not in near0: c.annotate(r.unit, (abs(r.bias_over_lambda), 1 - r.rate_after_bias_removal / r.rate_tgt), xytext=(3, 2), textcoords="offset points", fontsize=6, color=TXT)
    c.annotate(", ".join(near0), (0.03, 0.0), xytext=(0.08, -0.06), textcoords="data", fontsize=6, color=TXT)
    c.set_xlabel("|Mean bias| / \u03bb on the target domain"); c.set_ylabel("Share of exceedances removed\nby subtracting the mean bias")
    c.set_title("b  Bias-driven failures", loc="left", fontsize=8.5, color=TXT)
    save(fig, "fig6_error_analysis")


# ------------------------------------------------------------------ graphical abstract (1328 x 531 px minimum, w x h)
def graphical_abstract():
    lh = rd("../tables/table_long_horizon_pooled.csv") if os.path.exists(os.path.join(PATHS["tables"], "table_long_horizon_pooled.csv")) else None
    fig = plt.figure(figsize=(13.28, 5.31), dpi=150); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
    ax.text(2, 36.5, "Anytime-valid ongoing performance verification of spectroscopic calibrations", fontsize=17, color=TXT, weight="bold", va="center")
    items = [(2, "Every routine\nspectrum", "PLS prediction\n+ T\u00b2, Q, spread"), (27, "Reference analysis\nfor ~5 % of samples", "drawn at random with\nknown probability \u03c0\u209c")]
    for x, t1, t2 in items:
        ax.add_patch(FancyBboxPatch((x, 18), 21, 12, boxstyle="round,pad=0.4,rounding_size=1.5", fc="#f3f7fd", ec="#257de0", lw=1.5))
        ax.text(x + 10.5, 26, t1, ha="center", va="center", fontsize=12, color=TXT, weight="bold"); ax.text(x + 10.5, 21, t2, ha="center", va="center", fontsize=10, color=TXT2)
    ax.add_patch(FancyBboxPatch((52, 18), 21, 12, boxstyle="round,pad=0.4,rounding_size=1.5", fc="#f3f7fd", ec="#257de0", lw=1.5))
    ax.text(62.5, 26, "Betting e-process", ha="center", va="center", fontsize=12, color=TXT, weight="bold")
    ax.text(62.5, 21, "bet on referenced samples;\nalarm when W\u209c \u2265 1/\u03b1", ha="center", va="center", fontsize=10, color=TXT2)
    for x in (23.5, 48.5, 73.5): ax.add_patch(FancyArrowPatch((x, 24), (x + 3, 24), arrowstyle="-|>", mutation_scale=18, color=TXT2, lw=1.5))
    ax.text(77.5, 28, "P(false alarm ever) \u2264 \u03b1", fontsize=12, color=TXT, weight="bold", va="center")
    ax.text(77.5, 24, "for any deployment length", fontsize=10.5, color=TXT2, va="center")
    ax.text(77.5, 20.5, "tests a total-error limit \u03bb", fontsize=10.5, color=TXT2, va="center")
    lh = pd.read_csv(os.path.join(PATHS["tables"], "table_long_horizon_pooled.csv")); q = lambda m: lh[(lh.method == m) & (lh.horizon == 20000)].fa_pooled.iloc[0]
    msg = (f"Study 1, 21 transfer units (soil, tablets, corn): false alarms after 20,000 samples {100*q('AV-A'):.1f} % (\u03b1 = 5 %), "
           f"vs {100*q('B4-cusum-2k'):.0f} % for a CUSUM designed for 2,000 samples")
    q2 = json.load(open(os.path.join(PATHS["results"], "replication_statistics.json"))); q3 = json.load(open(os.path.join(PATHS["results"], "replication3_statistics.json")))
    def cnt(Q):
        r = [x for x in Q["primary"] if x["comparator"] == "B4-cusum-50k" and x["reference"] == "AV-U-lab"][0]; return r["n_ref_better"], r["n_ties"], r["n_ref_worse"]
    b2, b3 = cnt(q2), cnt(q3); s4 = [x for x in q3["S4"] if x["method"] == "B10-iso12099"][0]["fa"]
    msg2 = (f"Studies 2\u20133 (pre-registered; {q2['n_units'] + q3['n_units']} new soil and mango units): faster than a "
            f"50,000-sample CUSUM in {b2[0] + b3[0]} of {q2['n_harmful'] + q3['n_harmful']} failing units, never slower"
    )
    msg3 = f"Routine ISO 12099-type batch checks: false alarms in {100 * s4:.0f} % of 20,000-sample in-control deployments"
    for y, m_ in ((12.5, msg), (8.5, msg2), (4.5, msg3)): ax.text(2, y, "\u2022 " + m_, fontsize=11.5, color=TXT, va="center")
    fig.savefig(os.path.join(F, "graphical_abstract.png"), dpi=150, facecolor="white"); fig.savefig(os.path.join(F, "graphical_abstract.pdf"), facecolor="white"); plt.close(fig)


# ------------------------------------------------------------------ Fig 7: planning bound and real chronological order
def fig7():
    pl = rd("exp_x_planning.csv"); pl = pl[pl.b == 0.05]; tp = pd.read_csv(os.path.join(PATHS["tables"], "table_x_temporal_pooled.csv"))
    fig, (a, c) = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw=dict(wspace=0.30, width_ratios=[1, 1.35]))
    g = pl[pl.method == "AV-U"].sort_values("p1")
    a.plot(g.p1, g.bound_any_test, color=TXT, lw=1.0, ls=(0, (6, 4)), zorder=2, label="Bound: any valid test")
    a.plot(g.p1, g.bound_ipw, color=TXT2, lw=1.0, ls=(0, (2, 2)), zorder=2, label="Bound: IPW increments")
    ys = []
    for m, mk in (("AV-U", "o"), ("AV-U-lab", "s"), ("B9-PR-CMEB", "^")):
        h = pl[pl.method == m].sort_values("p1")
        a.plot(h.p1, h.refs_mean, color=COL[m], marker=mk, ms=4.5, lw=1.4, zorder=3, mec="white", mew=0.6, label=NAME[m])
    a.set_yscale("log"); a.set_xlabel("Post-change exceedance rate p\u2081 (p\u2080 = 0.10)"); a.set_ylabel("Reference analyses to alarm (mean)")
    a.set_xlim(0.12, 0.95); a.set_ylim(0.25, 900); a.legend(fontsize=5.8, loc="lower left"); a.set_title("(a) Planning: references needed (b = 0.05)", fontsize=8, loc="left", color=TXT)
    ms = ["AV-A", "AV-U-lab", "B9-PR-CMEB", "B4-cusum", "B8-bias-cusum", "B7-CTM", "B6-QT2-cusum"]
    lab = {"AV-A": "AV-A", "AV-U-lab": "AV-U-lab", "B9-PR-CMEB": "Risk\ntracking", "B4-cusum": "Bernoulli\nCUSUM", "B8-bias-cusum": "Bias\nCUSUM", "B7-CTM": "Conformal\nmart.", "B6-QT2-cusum": "Q/T\u00b2\nCUSUM"}
    t = tp.set_index(["order", "method"]); x = np.arange(len(ms)); w = 0.38
    for j, (o, colr) in enumerate((("random", "#bdbdbd"), ("chronological", "#666666"))):
        v = [t.loc[(o, m), "fa"] for m in ms]
        c.bar(x + (j - 0.5) * w, v, width=w * 0.9, color=colr, label={"random": "random order", "chronological": "scan-date order"}[o], zorder=3)
        for xi, vi in zip(x + (j - 0.5) * w, v): c.text(xi, vi + 0.015, f"{100 * vi:.0f}" if vi >= 0.01 else "<1", ha="center", va="bottom", fontsize=5.2, color=TXT2)
    refline(c, ALPHA, "\u03b1")
    c.set_xticks(x); c.set_xticklabels([lab[m] for m in ms], fontsize=5.8); c.set_ylim(0, 1.12); c.grid(axis="x", visible=False)
    c.set_ylabel("False-alarm rate, 2,000 in-control samples"); c.legend(fontsize=6.3, loc="upper left")
    c.set_title("(b) Real chronological order (KSSL, values in %)", fontsize=8, loc="left", color=TXT)
    save(fig, "fig7_planning_chronological")


# ------------------------------------------------------------------ Fig 8: worked example on one real stream
def fig8():
    """Unit S04 (KSSL vis-NIR -> ICRAF-ISRIC, clay), stream 0 of Exp-M (fixed rule, not selected by outcome)."""
    import yaml
    from avopv.data.scenarios import load_bundle
    from avopv.monitoring.streams import make_streams, gather
    from avopv.monitoring import eprocess as ep
    cfg = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "..", "config", "default.yaml")))
    b = load_bundle(os.path.join(PATHS["processed"], "pls", "S04_clay.npz")); P = b["pools"]
    idx, U, _ = make_streams(len(P["indomain"]["y"]), len(P["target"]["y"]), 200, 500, 1500, cfg["seed"] + 1000 * 3)
    idx, U = idx[:1], U[:1]; E = (gather(P, idx, "abs_err") > b["lambda"]).astype(np.int8); g = gather(P, idx, "g"); bb = cfg["budget"]
    lab = ep.run_av_labelled(E, U, cfg["p0"], ALPHA, bb, discount=cfg["monitor"]["discount"], return_paths=True)
    ava = ep.run_av(E, g, U, cfg["p0"], ALPHA, bb, policy="adaptive", discount=cfg["monitor"]["discount"], bet_clip=cfg["monitor"]["bet_clip"],
                    pi_min_factor=cfg["monitor"]["pi_min_factor"], c0=float(np.mean(np.sqrt(P["validation"]["g"]))), spend_window=cfg["monitor"]["spend_window"], return_paths=True)
    t = np.arange(E.shape[1])
    fig, (a, c) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw=dict(wspace=0.3))
    for m, r in (("AV-U-lab", lab), ("AV-A", ava)):
        a.plot(t, np.exp(r["path"][0]), color=COL[m], lw=1.3, label=NAME[m]); al = int(r["alarm"][0])
        if al >= 0: a.plot([al], [np.exp(r["path"][0][al])], "o", color=COL[m], ms=5, mec="white", mew=0.8, zorder=4)
    a.text(1990, 290, f"first alarm: referenced-subsequence bet at sample {int(lab['alarm'][0])}\n({int(lab['alarm'][0]) - 500} after the change, {int(lab['refs_at_alarm'][0])} references in total);\n"
           f"adaptive sampling at sample {int(ava['alarm'][0])}", fontsize=5.8, color=TXT, ha="right", va="top")
    a.set_yscale("log"); refline(a, 1 / ALPHA, ""); a.text(20, 1 / ALPHA * 1.15, "threshold 1/\u03b1", fontsize=6, color=TXT2)
    a.set_ylim(0.3, 300); refline(a, 500, "", horizontal=False); a.text(520, 0.36, "transfer to ICRAF-ISRIC", fontsize=6, color=TXT2)
    a.set_xlabel("Routine sample"); a.set_ylabel("Wealth $W_t$ (log scale)"); a.legend(fontsize=6.0, loc="upper left", bbox_to_anchor=(0, 0.86))
    a.set_title("(a) Betting e-process, one stream (S04, clay)", fontsize=8, loc="left", color=TXT)
    S = U[0] < bb; cum = np.cumsum(S * E[0]); nref = np.cumsum(S)
    c.plot(t, cum, color=COL["AV-U-lab"], lw=1.3, label="exceedances among referenced samples")
    c.plot(t, cfg["p0"] * nref, color=TXT2, lw=1.0, ls=(0, (6, 4)), label="tolerated: p\u2080 \u00d7 references")
    c.plot(t[S], np.full(S.sum(), -0.8), "|", color=TXT2, ms=4, mew=0.6); c.set_ylim(-1.5, None)
    c.yaxis.get_major_locator().set_params(integer=True)
    refline(c, 500, "", horizontal=False)
    c.set_xlabel("Routine sample"); c.set_ylabel("Count"); c.legend(fontsize=6.3, loc="upper left")
    c.set_title("(b) Reference results (b = 0.05; ticks: references)", fontsize=8, loc="left", color=TXT)
    save(fig, "fig8_worked_example")
    ex = {"alarm_lab": int(lab["alarm"][0]), "alarm_ava": int(ava["alarm"][0]), "refs_lab": int(lab["refs_at_alarm"][0]), "refs_ava": int(ava["refs_at_alarm"][0]),
          "refs_mark": int(np.sum(S[:500])), "lam": float(b["lambda"]), "exc_post_refs": int(np.sum((S * E[0])[500:int(lab["alarm"][0]) + 1])),
          "refs_post": int(np.sum(S[500:int(lab["alarm"][0]) + 1]))}
    import json; json.dump(ex, open(os.path.join(R, "fig8_example.json"), "w"), indent=1)
    return {"alarm_lab": int(lab["alarm"][0]), "alarm_ava": int(ava["alarm"][0]), "refs_lab": int(lab["refs_at_alarm"][0]), "refs_ava": int(ava["refs_at_alarm"][0]),
            "refs_mark": int(np.sum(S[:500]))}


# ------------------------------------------------------------------ Fig 9: confirmatory evidence (studies 1-3)
def fig9():
    harm1 = rd("scenarios.csv"); harm1 = set(harm1.loc[harm1.rate_tgt > 0.10, "unit"])
    m1 = pd.concat([rd("exp_main_summary.csv"), rd("exp_x_main_summary.csv")]);
    def deltas(df, units):
        p = df[df.scenario.isin(units)].pivot_table(index="scenario", columns="method", values="rmd")
        return (p["AV-U-lab"] - p["B4-cusum-50k"]).dropna()
    u2 = rd("rep_units.csv"); u3 = rd("rep3_units.csv"); m2 = rd("rep_main_summary.csv"); m3 = rd("rep3_main_summary.csv")
    groups = [("Study 1\n(post hoc)", deltas(m1, harm1)), ("Study 2\nKSSL", deltas(m2, set(u2.loc[u2.harmful, "unit"]))),
              ("Study 3\nLUCAS, ICRAF", deltas(m3, set(u3.loc[u3.harmful & (u3.part == "soil"), "unit"]))),
              ("Study 3\nmango", deltas(m3, set(u3.loc[u3.harmful & (u3.part == "mango"), "unit"])))]
    fig, (a, c) = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw=dict(wspace=0.28, width_ratios=[1, 1.55]))
    rng = np.random.default_rng(0)
    for i, (lab, d) in enumerate(groups):
        x = i + rng.uniform(-0.18, 0.18, len(d))
        a.scatter(x, d.values, s=11, color=COL["AV-U-lab"] if i else "#9a9a9a", edgecolor="white", linewidth=0.4, zorder=3)
        a.plot([i - 0.28, i + 0.28], [np.median(d)] * 2, color=TXT, lw=1.4, zorder=4)
        a.text(i, a.get_ylim()[1] if False else 45, f"{int((d < 0).sum())}/{len(d)}", ha="center", fontsize=6.2, color=TXT)
    refline(a, 0, ""); a.set_xticks(range(len(groups))); a.set_xticklabels([g[0] for g in groups], fontsize=6)
    a.set_ylim(None, 70); a.grid(axis="x", visible=False)
    a.set_ylabel("\u0394 RMD, AV-U-lab \u2212 B4-50k (samples)"); a.set_title("(a) Per harmful unit; counts: AV-U-lab faster", fontsize=8, loc="left", color=TXT)
    st = pd.read_csv(os.path.join(PATHS["tables"], "table_rep3_chrono_strata.csv")).set_index("method")
    ms = ["AV-U-lab", "AV-A", "B9-PR-CMEB", "B4-cusum-50k", "B4-cusum", "B8-bias-cusum", "B10-iso12099", "B7-CTM", "B6-QT2-cusum"]
    lab = {"AV-U-lab": "AV-U-lab", "AV-A": "AV-A", "B9-PR-CMEB": "Risk\ntracking", "B4-cusum-50k": "CUSUM\n50k", "B4-cusum": "CUSUM\noracle",
           "B8-bias-cusum": "Bias\nCUSUM", "B10-iso12099": "ISO\n12099", "B7-CTM": "Confor-\nmal", "B6-QT2-cusum": "Q/T\u00b2\nCUSUM"}
    x = np.arange(len(ms)); w = 0.38
    for j, (k, colr, nm) in enumerate((("no_local_violation", "#bdbdbd", "no 200-sample stretch > 2p\u2080"), ("local_violation", "#666666", "a stretch > 2p\u2080"))):
        v = [st.loc[m, k] for m in ms]
        c.bar(x + (j - 0.5) * w, v, width=w * 0.9, color=colr, label=nm, zorder=3)
        for xi, vi in zip(x + (j - 0.5) * w, v): c.text(xi, vi + 0.015, f"{100 * vi:.0f}", ha="center", va="bottom", fontsize=5.0, color=TXT2)
    c.set_xticks(x); c.set_xticklabels([lab[m] for m in ms], fontsize=5.4); c.set_ylim(0, 1.15); c.grid(axis="x", visible=False)
    c.set_ylabel("Alarm rate, 2,000 in-control spectra"); c.legend(fontsize=6.0, loc="upper left", title="windows with", title_fontsize=6.0)
    c.set_title("(b) Mango, real scan order (values in %)", fontsize=8, loc="left", color=TXT)
    save(fig, "fig9_confirmation")


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9, graphical_abstract): f(); print("done", f.__name__)
