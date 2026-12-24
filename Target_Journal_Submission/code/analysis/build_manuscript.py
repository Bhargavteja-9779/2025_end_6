"""Build the manuscript from manuscript/manuscript_template.md:
fills {{number}} placeholders from results/manuscript_numbers.json (fails on any missing key), numbers citations in
order of first appearance (Elsevier numbered style) from supplementary/literature/verified_refs.json, inserts tables
built from results files, and exports Markdown, DOCX (pandoc) and PDF (LibreOffice)."""
import os, re, sys, json, subprocess, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pandas as pd
from avopv.utils import PATHS, SUB

MS = os.path.join(SUB, "manuscript"); os.makedirs(MS, exist_ok=True)
N = json.load(open(os.path.join(PATHS["results"], "manuscript_numbers.json")))
REFS = {r["key"]: r for r in json.load(open(os.path.join(SUB, "supplementary", "literature", "verified_refs.json")))}
VOLPAGE = {"holm1979": ("6", "65-70"), "demsar2006": ("7", "1-30")}   # bibliographic details missing from the metadata record
PRINT_YEAR = {"waudbysmith2024betting": 2024, "workman2018transfer": 2018, "orgiazzi2018lucas": 2018}   # print-volume year (Crossref 'issued' = online)
GREY = {
    "iso12099": "ISO 12099:2017, Animal feeding stuffs, cereals and milled cereal products — Guidelines for the application of near infrared spectrometry, International Organization for Standardization, Geneva, 2017.",
    "ville1939": "J. Ville, Étude critique de la notion de collectif, Gauthier-Villars, Paris, 1939.",
    "usp1220": "United States Pharmacopeia, General Chapter <1220> Analytical Procedure Life Cycle, USP–NF, United States Pharmacopeial Convention, Rockville, MD, official 1 May 2022.",
    "ichq14": "International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use, ICH Q14: Analytical Procedure Development, Step 4, 2023.",
    "ichq2r2": "International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use, ICH Q2(R2): Validation of Analytical Procedures, Step 4, 2023.",
    "idrc2002shootout": "International Diffuse Reflectance Conference 2002 shootout data set (pharmaceutical tablets), distributed by Eigenvector Research, https://eigenvector.com/wp-content/uploads/2019/06/nir_shootout_2002.mat_.zip (accessed 23 December 2026).",
    "mango_data": "N. Anderson, K. Walsh, P. Subedi, J. Walsh, Mango DMC and NIR spectra, Mendeley Data, version 6, file MangoDMC_NIR_Data_v4.csv, https://doi.org/10.17632/46htwnp833.6 (accessed 23 December 2026).",
    "corn_cargill": "Corn NIR data set (Cargill; instruments m5, mp5, mp6), distributed by Eigenvector Research, https://eigenvector.com/wp-content/uploads/2019/06/corn.mat_.zip (accessed 23 December 2026).",
}


def initials(given):
    parts = re.split(r"[\s]+", given.strip()); out = []
    for p in parts:
        if not p: continue
        sub = p.split("-"); out.append("-".join(s[0] + "." for s in sub if s and s[0].isalpha()) if not p.endswith(".") or len(p) > 2 else p)
    return " ".join(out)


def author_str(a):
    if len(a) == 2 and a[1]:
        fam, giv = a
        return f"{initials(giv)} {fam}"
    name = a[0].strip(); bits = name.split()
    return name if len(bits) == 1 else f"{initials(' '.join(bits[:-1]))} {bits[-1]}"


def fmt_ref(key):
    if key in GREY: return GREY[key]
    r = REFS[key]; au = [author_str(tuple(a)) for a in (r.get("authors") or [])]
    if key == "pn2027talanta": au = ["P.N. Bhargav Teja", "D.M. S"]   # Crossref stores given/family swapped for these names
    au = [(" ".join(w.capitalize() for w in x.split(" ")) if x.isupper() else x) for x in au]
    a = ", ".join(au[:6]) + (", et al." if len(au) > 6 else "")
    yr = PRINT_YEAR.get(key, r.get("year")); title = r.get("title", "").rstrip(".")
    if title.isupper(): title = title.capitalize()
    cont = (r.get("container") or "").strip()
    doi = (r.get("doi") or "").lower(); typ = r.get("type")
    if r.get("status") == "verified_arxiv":
        return f"{a}, {title}, {cont} (preprint), {yr}. https://arxiv.org/abs/{cont.split(':')[1]}"
    if typ == "book" or (not cont and doi):
        return f"{a}, {title}, {r.get('publisher', 'Springer')}, {yr}. https://doi.org/{doi}"
    if doi.startswith("10.48550/arxiv"):
        return f"{a}, {title}, in: {cont_name(cont)}, {yr}. https://doi.org/{doi}"
    if cont.lower() in ("neural information processing systems", "international conference on machine learning", "international conference on learning representations",
                        "international conference on artificial intelligence and statistics", "proceedings of machine learning research"):
        return f"{a}, {title}, in: {cont_name(cont)}, {yr}." + (f" https://doi.org/{doi}" if doi else "")
    vol = r.get("volume"); pg = r.get("page") or r.get("article_number"); iss = r.get("issue")
    if key in VOLPAGE: vol, pg = VOLPAGE[key]
    s = f"{a}, {title}, {cont}"
    if vol: s += f" {vol}"
    s += f" ({yr})"
    if pg: s += f" {pg}".replace("-", "–")
    s += "."
    if doi: s += f" https://doi.org/{doi}"
    return s


def cont_name(c):
    m = {"neural information processing systems": "Advances in Neural Information Processing Systems (NeurIPS)",
         "international conference on machine learning": "Proceedings of the International Conference on Machine Learning (ICML)",
         "international conference on learning representations": "International Conference on Learning Representations (ICLR)",
         "international conference on artificial intelligence and statistics": "Proceedings of the International Conference on Artificial Intelligence and Statistics (AISTATS)",
         "proceedings of machine learning research": "Proceedings of the Symposium on Conformal and Probabilistic Prediction with Applications, PMLR"}
    return m.get(c.lower(), c)


def cite(text):
    order = []
    def rep(m):
        keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        nums = []
        for k in keys:
            if k not in REFS and k not in GREY: raise KeyError(f"unverified citation {k}")
            if k not in order: order.append(k)
            nums.append(order.index(k) + 1)
        nums = sorted(set(nums)); out = []; i = 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
            out.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ", ".join(str(n) for n in nums[i:j + 1])); i = j + 1
        return "[" + ", ".join(out) + "]"
    text = re.sub(r"\[(@[^\]]+)\]", rep, text)
    refs = "\n".join(f"[{i + 1}] {fmt_ref(k)}\n" for i, k in enumerate(order))
    return text, refs, order


def tables():
    sc = pd.read_csv(os.path.join(PATHS["results"], "scenarios.csv"))
    t1 = sc[["unit", "label", "n_lv", "lam", "n_cal", "n_tgt", "rmsep_tgt", "bias_tgt", "rate_in", "rate_tgt"]].copy()
    t1.columns = ["Unit", "Transfer (property)", "LV", "λ", "n cal", "n target", "RMSEP target", "Bias target", "p in-domain", "p₁ target"]
    t1["Transfer (property)"] = t1["Transfer (property)"] + [f" ({p})" if k == "corn" else "" for k, p in zip(sc.kind, sc.prop)]
    for c in ["λ", "RMSEP target", "Bias target"]: t1[c] = t1[c].map(lambda v: f"{v:.3g}")
    for c in ["p in-domain", "p₁ target"]: t1[c] = t1[c].map(lambda v: f"{v:.3f}")
    st = pd.read_csv(os.path.join(SUB, "tables", "table_main_tests.csv")); mm = json.load(open(os.path.join(PATHS["results"], "metrics.json")))["main_mean_rmd_harmful"]
    name = {"AV-U": "AV-U (uniform)", "B1-binom": "B1 periodic binomial", "B2-binom-bonf": "B2 Bonferroni binomial", "B3-pchart": "B3 p-chart",
            "B4-cusum": "B4 CUSUM (oracle horizon)", "B4-cusum-50k": "B4-50k CUSUM", "B5-ewma": "B5 EWMA (oracle horizon)", "B6-QT2-cusum": "B6 Q/T² CUSUM (label-free)", "B7-CTM": "B7 conformal martingale (label-free)"}
    t2 = pd.DataFrame({"Comparator": st.comparator.map(name), "Error control": st.comparator_error_control,
                       "Mean RMD": st.comparator.map(lambda m: f"{mm[m]:.0f}"),
                       "AV-A better/tie/worse": [f"{a}/{b}/{c}" for a, b, c in zip(st.n_ref_better, st.n_ties, st.n_ref_worse)],
                       "HL Δ (95 % CI)": [f"{h:.0f} ({round(l)} to {round(u)})" for h, l, u in zip(st.hl_diff, st.hl_ci_lo, st.hl_ci_hi)],
                       "p (Holm)": st.holm_p.map(lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"), "r": st.rank_biserial.map(lambda v: f"{v:.2f}")})
    t2 = pd.concat([pd.DataFrame([{"Comparator": "AV-A (proposed)", "Error control": "anytime-valid", "Mean RMD": f"{mm['AV-A']:.0f}", "AV-A better/tie/worse": "–", "HL Δ (95 % CI)": "–", "p (Holm)": "–", "r": "–"}]), t2])
    ab = pd.read_csv(os.path.join(SUB, "tables", "table_ablation.csv"))
    desc = {"AV-A": "Full method (adaptive, IPW, discounted aGRAPA γ = 0.90)", "AV-U": "Uniform sampling", "AV-A-DR": "Doubly robust increment",
            "AV-U-DR": "Uniform + doubly robust", "AV-A-cum": "Undiscounted aGRAPA", "AV-A-mix": "Mixture over fixed bets", "AV-A-hedge": "Hedge over 5 discounts",
            "AV-A-g98": "Discount 0.98 (pre-registered value)", "AV-A-pimin8": "π_min = b/8", "AV-A-pimin2": "π_min = b/2", "AV-A-gT2": "Proxy: T² only",
            "AV-A-gQ": "Proxy: Q only", "AV-A-gSpread": "Proxy: bagged spread only", "AV-A-gT2Q": "Proxy: T² + Q", "AV-A-gRandom": "Random proxy",
            "AV-U-lab": "Uniform, bet on referenced samples (AV-U-lab)", "AV-A-lab": "Adaptive, centred bet (AV-A-lab)"}
    a19 = pd.read_csv(os.path.join(SUB, "tables", "table_x_ablation_all.csv")).set_index("method")
    t19 = pd.read_csv(os.path.join(SUB, "tables", "table_x_ablation_all_tests.csv")).set_index("comparator")
    ab = ab.set_index("method").reindex(a19.index).reset_index()
    t3 = pd.DataFrame({"Variant": ab.method.map(desc), "Mean RMD, 7 units": ab.rmd_mean.map(lambda v: "–" if pd.isna(v) else f"{v:.0f}"),
                       "Mean RMD, 19 units": ab.method.map(lambda m: f"{a19.loc[m, 'rmd_mean']:.0f}"),
                       "AV-A better/tie/worse (19)": ab.method.map(lambda m: "–" if m not in t19.index else f"{t19.loc[m, 'n_ref_better']}/{t19.loc[m, 'n_ties']}/{t19.loc[m, 'n_ref_worse']}"),
                       "p (Holm, 19)": ab.method.map(lambda m: "–" if m not in t19.index else ("<0.001" if t19.loc[m, "holm_p"] < 0.001 else f"{t19.loc[m, 'holm_p']:.3f}")),
                       "Max pre-change FA (19)": ab.method.map(lambda m: f"{a19.loc[m, 'fa_pre_max']:.3f}")})
    # Table 4: review-stage comparisons (exploratory; separate Holm families)
    xm = mm | json.load(open(os.path.join(PATHS["results"], "metrics.json"))).get("x_rmd_mean", {})
    g = pd.read_csv(os.path.join(SUB, "tables", "table_x_prereg_gamma.csv")); g = g[g.comparator.isin(["AV-U-g98", "B4-cusum", "B4-cusum-50k"])]
    x = pd.read_csv(os.path.join(SUB, "tables", "table_x_new_methods.csv"))
    x = x[(x.reference == "AV-A") | ((x.reference == "AV-U-lab") & x.comparator.isin(["AV-U", "B9-PR-CMEB", "B4-cusum", "B4-cusum-50k", "B8-bias-cusum"])) |
          ((x.reference == "AV-U-lab-g98") & x.comparator.isin(["B4-cusum-50k", "B9-PR-CMEB"]))]
    lab4 = {"AV-A": "AV-A (γ 0.90)", "AV-A-g98": "AV-A (γ 0.98, pre-registered)", "AV-U-g98": "AV-U (γ 0.98)", "AV-U": "AV-U (γ 0.90)", "AV-U-lab": "AV-U-lab (γ 0.90)",
            "AV-U-lab-g98": "AV-U-lab (γ 0.98)", "B4-cusum": "B4 CUSUM (oracle horizon)", "B4-cusum-50k": "B4-50k CUSUM", "B8-bias-cusum": "B8 bias CUSUM (oracle horizon)", "B9-PR-CMEB": "B9 risk tracking (CM-EB)"}
    t4 = pd.concat([g, x], ignore_index=True)
    t4 = pd.DataFrame({"Reference": t4.reference.map(lab4), "Comparator": t4.comparator.map(lab4),
                       "Mean RMD (ref / comp)": [f"{xm[a]:.0f} / {xm[b]:.0f}" for a, b in zip(t4.reference, t4.comparator)],
                       "Ref better/tie/worse": [f"{a}/{b}/{c}" for a, b, c in zip(t4.n_ref_better, t4.n_ties, t4.n_ref_worse)],
                       "HL Δ (95 % CI)": [f"{h:.0f} ({round(l)} to {round(u)})" for h, l, u in zip(t4.hl_diff, t4.hl_ci_lo, t4.hl_ci_hi)],
                       "p (Holm)": t4.holm_p.map(lambda p: "<0.001" if p < 0.001 else f"{p:.3f}")})
    # Table 5: confirmatory replication (study 2)
    Q = json.load(open(os.path.join(PATHS["results"], "replication_statistics.json"))); rm = Q["mean_rmd_harmful"]
    cl = {(r["reference"], r["comparator"]): r for r in Q["cluster"] if r["cluster"] == "cal"}
    rows = [("C2 (primary)", r) for r in Q["primary"] if r["comparator"] == "B4-cusum-50k"] + [("C3 (primary)", r) for r in Q["primary"] if r["comparator"] == "B9-PR-CMEB"] + \
           [({"B4-cusum-50k": "S1", "AV-U-lab": "S2", "B4-cusum": "S3"}[r["comparator"]] + " (secondary)", r) for r in Q["secondary"]]
    lab5 = lab4 | {"AV-A-lab": "AV-A-lab", "AV-U-lab": "AV-U-lab", "AV-A": "AV-A"}
    t5 = pd.DataFrame({"Hypothesis": [h for h, _ in rows], "Reference vs comparator": [f"{lab5[r['reference']]} vs {lab5[r['comparator']]}" for _, r in rows],
                       "Mean RMD (ref / comp)": [f"{rm[r['reference']]:.0f} / {rm[r['comparator']]:.0f}" for _, r in rows],
                       "Ref better/tie/worse": [f"{r['n_ref_better']}/{r['n_ties']}/{r['n_ref_worse']}" for _, r in rows],
                       "HL Δ (95 % CI)": [f"{r['hl_diff']:.0f} ({round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])})" for _, r in rows],
                       "p (Holm)": ["<0.001" if r["holm_p"] < 0.001 else f"{r['holm_p']:.3f}" for _, r in rows],
                       "p, clustered by calibration": [("–" if (r["reference"], r["comparator"]) not in cl else ("<0.001" if cl[(r["reference"], r["comparator"])]["p"] < 0.001 else f"{cl[(r['reference'], r['comparator'])]['p']:.3f}")) for _, r in rows]})
    # Table 6: study 3 (pre-registered)
    Q3 = json.load(open(os.path.join(PATHS["results"], "replication3_statistics.json"))); rm3 = Q3["mean_rmd_harmful"]
    lab6 = {"B4-cusum-50k": "B4-50k CUSUM", "B9-PR-CMEB": "B9 risk tracking (CM-EB)"}
    pfmt = lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"
    r6 = [("D2 (primary)", "all harmful", r) for r in Q3["primary"] if r["comparator"] == "B4-cusum-50k"] + [("D3 (primary)", "all harmful", r) for r in Q3["primary"] if r["comparator"] == "B9-PR-CMEB"]
    for r in Q3["secondary"]:
        r6.append((r["test"].split()[0] + " (secondary)", {"soil": "soil (LUCAS, ICRAF sources)", "mango": "mango", "clusters": "clusters (calibrations, instruments)"}[r["test"].split()[1]], r))
    t6 = pd.DataFrame({"Hypothesis": [h for h, _, _ in r6], "Units": [u for _, u, _ in r6], "AV-U-lab vs": [lab6[r["comparator"]] for _, _, r in r6],
                       "n": [r["n_scenarios"] for _, _, r in r6], "Better/tie/worse": [f"{r['n_ref_better']}/{r['n_ties']}/{r['n_ref_worse']}" for _, _, r in r6],
                       "HL Δ (95 % CI)": [(f"{r['hl_diff']:.0f} ({round(r['hl_ci_lo'])} to {round(r['hl_ci_hi'])})" if r.get("hl_ci_lo") == r.get("hl_ci_lo") and r.get("hl_ci_lo") is not None else f"{r['hl_diff']:.0f} (median)") for _, _, r in r6],
                       "p (Holm)": [pfmt(r["holm_p"]) for _, _, r in r6]})
    return {k: v.to_markdown(index=False) for k, v in {"TABLE1": t1, "TABLE2": t2, "TABLE3": t4, "TABLE4": t3, "TABLE5": t5, "TABLE6": t6}.items()}


def ts_order(tpl, names):
    """Supplementary tables are numbered in order of first citation ({{TS:name}}) in the main text; uncited ones follow."""
    cited = []
    for n in re.findall(r"\{\{TS:(.+?)\}\}", tpl):
        if n not in names: raise KeyError(f"unknown supplementary table {n}")
        if n not in cited: cited.append(n)
    return {n: i for i, n in enumerate(cited + [n for n in names if n not in cited], 1)}


def main():
    tpl = open(os.path.join(MS, "manuscript_template.md")).read()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from build_supplement import TABLES
    tso = ts_order(tpl, [t[0] for t in TABLES]); tpl = re.sub(r"\{\{TS:(.+?)\}\}", lambda m: f"S{tso[m.group(1)]}", tpl)
    missing = sorted({m for m in re.findall(r"\{\{(.+?)\}\}", tpl) if m not in N and m not in ("REFERENCES", "TABLE1", "TABLE2", "TABLE3", "TABLE4", "TABLE5", "TABLE6")})
    if missing: raise KeyError(f"numbers missing: {missing}")
    txt = re.sub(r"\{\{(.+?)\}\}", lambda m: N[m.group(1)] if m.group(1) in N else m.group(0), tpl)
    for k, v in tables().items(): txt = txt.replace("{{" + k + "}}", v)
    txt, refs, order = cite(txt); txt = txt.replace("{{REFERENCES}}", refs)
    # figures: embed after captions
    figs = {"Fig. 1.": "fig1_workflow", "Fig. 2.": "fig2_validity", "Fig. 3.": "fig3_delay", "Fig. 4.": "fig4_specificity", "Fig. 5.": "fig5_adaptive_budget", "Fig. 6.": "fig6_error_analysis", "Fig. 7.": "fig7_planning_chronological", "Fig. 8.": "fig8_worked_example", "Fig. 9.": "fig9_confirmation"}
    for cap, f in figs.items():
        txt = txt.replace(f"**{cap}**", f"![](../figures/{f}.png){{width=16cm}}\n\n**{cap}**", 1)
    open(os.path.join(MS, "manuscript.md"), "w").write(txt)
    # highlights: from a template, filled from the same numbers; Elsevier limit 85 characters each
    hl = re.sub(r"\{\{(.+?)\}\}", lambda m: N[m.group(1)], open(os.path.join(MS, "highlights_template.md")).read())
    long_ = [l for l in hl.splitlines() if l.startswith("- ") and len(l) - 2 > 85]
    if long_: raise ValueError(f"highlights over 85 characters: {long_}")
    open(os.path.join(MS, "highlights.md"), "w").write(hl)
    json.dump(order, open(os.path.join(MS, "citation_order.json"), "w"), indent=1)
    # abstract word count
    ab = txt.split("# Abstract", 1)[1].split("**Keywords", 1)[0]; nw = len(re.findall(r"\S+", re.sub(r"\$[^$]*\$", "x", ab)))
    print("abstract words:", nw, "| references:", len(order))
    return nw


if __name__ == "__main__":
    main()


CSS = """
body { font-family: 'DejaVu Serif', serif; font-size: 10.5pt; line-height: 1.45; max-width: 17cm; margin: auto; }
h1 { font-size: 13pt; margin-top: 1.2em; } h2 { font-size: 11.5pt; } h1.title { font-size: 16pt; text-align: center; }
table { border-collapse: collapse; font-size: 7.6pt; width: 100%; margin: 0.6em 0 1.2em 0; }
th, td { border-top: 0.5px solid #999; border-bottom: 0.5px solid #999; padding: 2px 4px; text-align: left; vertical-align: top; }
img { max-width: 100%; } p { text-align: justify; } math { font-size: 105%; }
@page { size: A4; margin: 2cm; }
"""


def postprocess_docx(path):
    from docx import Document
    from docx.shared import Pt
    d = Document(path)
    for t in d.tables:
        t.autofit = True
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs: r.font.size = Pt(7.5)
    for p in d.paragraphs:
        for r in p.runs:
            if r.font.size is None and p.style.name in ("Normal", "Body Text", "First Paragraph", "Compact"): r.font.size = Pt(11)
    d.save(path)


def export(name="manuscript"):
    subprocess.run(["pandoc", f"{name}.md", "-o", f"{name}.docx", "--resource-path", MS], cwd=MS, check=True)
    postprocess_docx(os.path.join(MS, f"{name}.docx"))
    open(os.path.join(MS, "_style.css"), "w").write(CSS)
    subprocess.run(["pandoc", f"{name}.md", "-s", "--mathml", "--embed-resources", "--css", "_style.css", "--metadata", "lang=en",
                    "-o", f"{name}.html", "--resource-path", MS], cwd=MS, check=True)
    js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{os.path.join(MS, name + '.html')}'); await p.waitForTimeout(500);
  await p.pdf({{ path: '{os.path.join(MS, name + '.pdf')}', format: 'A4', margin: {{ top: '2cm', bottom: '2cm', left: '2cm', right: '2cm' }},
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: "<div style='font-size:8px;width:100%;text-align:center'><span class='pageNumber'></span></div>" }});
  await b.close(); }})();"""
    jsf = os.path.join(MS, "_print.js"); open(jsf, "w").write(js)
    subprocess.run(["node", jsf], check=True); os.remove(jsf)
    os.remove(os.path.join(MS, f"{name}.html")); os.remove(os.path.join(MS, "_style.css"))


if __name__ == "__main__":
    export()
