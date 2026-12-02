"""Build the clean two-column final paper with the second-ETF extension."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import pandas as pd
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
REPORT, PAPER, FIG = ROOT / "report", ROOT / "paper", ROOT / "figures"
REPORT.mkdir(exist_ok=True); PAPER.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
DOCX = REPORT / "ETF_Project_Final_Two_ETF.docx"


def shade(cell, fill="D9E2F3"):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tcPr.append(shd)


def margins(cell, top=45, start=50, bottom=45, end=50):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr(); tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None: tcMar = OxmlElement("w:tcMar"); tcPr.append(tcMar)
    for tag, val in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tcMar.find(qn(f"w:{tag}"))
        if node is None: node = OxmlElement(f"w:{tag}"); tcMar.append(node)
        node.set(qn("w:w"), str(val)); node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr(); tblHeader = OxmlElement("w:tblHeader"); tblHeader.set(qn("w:val"), "true"); trPr.append(tblHeader)


def set_columns(section, n=2, space=360):
    sectPr = section._sectPr; cols = sectPr.xpath("./w:cols")
    node = cols[0] if cols else OxmlElement("w:cols")
    if not cols: sectPr.append(node)
    node.set(qn("w:num"), str(n)); node.set(qn("w:space"), str(space))


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(); fldChar1 = OxmlElement("w:fldChar"); fldChar1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fldChar2 = OxmlElement("w:fldChar"); fldChar2.set(qn("w:fldCharType"), "end")
    run._r.extend([fldChar1, instr, fldChar2])


TABLE_COUNTER = 0


def table(doc, caption, headers, rows, widths=None):
    """Insert a fixed-width table image so LibreOffice cannot overflow columns."""
    global TABLE_COUNTER
    TABLE_COUNTER += 1
    cap = doc.add_paragraph(); cap.style = doc.styles["Caption"]; cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.add_run(caption).bold = True
    data = [list(map(str, row)) for row in rows]
    height = .32 + .245 * (len(data) + 1)
    fig, ax = plt.subplots(figsize=(6.4, height))
    ax.axis("off")
    col_widths = None
    if widths:
        total = sum(widths); col_widths = [w / total for w in widths]
    tbl = ax.table(cellText=data, colLabels=list(headers), cellLoc="center", colLoc="center",
                   colWidths=col_widths, loc="center", bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False); tbl.set_fontsize(8.0)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_linewidth(.35); cell.set_edgecolor("#D7DEE8")
        if r == 0:
            cell.set_facecolor("#1F4E78"); cell.get_text().set_color("white"); cell.get_text().set_weight("bold")
        elif r % 2 == 0:
            cell.set_facecolor("#F2F5F9")
        else:
            cell.set_facecolor("white")
        if c == 0 and r > 0: cell.get_text().set_ha("left")
    fig.tight_layout(pad=0)
    path = FIG / f"Paper_Table_{TABLE_COUNTER}.png"
    fig.savefig(path, dpi=260, bbox_inches="tight", pad_inches=.01); plt.close(fig)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(3.1))
    return p


def para(doc, text, bold_start=None):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_start and text.startswith(bold_start):
        p.add_run(bold_start).bold = True; p.add_run(text[len(bold_start):])
    else: p.add_run(text)
    return p


# Combined external-validity figure.
nifty = pd.read_csv(ROOT / "outputs" / "ETF_Walk_Forward_Metrics.csv")
sbi = pd.read_csv(ROOT / "outputs" / "SBINIFTY50_Walk_Forward_Metrics.csv")
models = ["Current Gap Ratio", "Logistic Regression", "Decision Tree", "Random Forest"]
means = []
for etf, frame in [("NIFTYBEES", nifty), ("SBI Nifty 50 ETF", sbi)]:
    x = frame[(frame.Split == "Test") & frame.Model.isin(models)].groupby("Model")["PR_AUC"].mean()
    for model in models: means.append((etf, model, x[model]))
plot = pd.DataFrame(means, columns=["ETF","Model","PR_AUC"]).pivot(index="Model", columns="ETF", values="PR_AUC").loc[models]
ax = plot.plot(kind="bar", color=["#1F4E78", "#70AD47"], figsize=(6.7,3.1), width=.72)
ax.set_ylabel("Mean test PR-AUC"); ax.set_xlabel(""); ax.set_ylim(0,.27); ax.grid(axis="y", alpha=.25)
ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.tick_params(axis="x", rotation=18, labelsize=8); ax.tick_params(axis="y", labelsize=8)
plt.tight_layout(); chart = FIG / "Two_ETF_External_Validation_PR_AUC.png"; plt.savefig(chart, dpi=240, bbox_inches="tight"); plt.close()

doc = Document()
sec = doc.sections[0]; sec.page_width = Inches(8.27); sec.page_height = Inches(11.69)
sec.top_margin = Inches(.55); sec.bottom_margin = Inches(.55); sec.left_margin = Inches(.62); sec.right_margin = Inches(.62)
set_columns(sec, 1)
for style_name in ["Normal", "Body Text"]:
    s = doc.styles[style_name]; s.font.name = "Times New Roman"; s.font.size = Pt(9)
    s._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    s.paragraph_format.space_after = Pt(2); s.paragraph_format.line_spacing = 1.0
for name, size in [("Title",18),("Subtitle",11),("Heading 1",11),("Heading 2",9.5),("Caption",8)]:
    s=doc.styles[name]; s.font.name="Times New Roman"; s.font.size=Pt(size); s.font.color.rgb=RGBColor(0,0,0)
    s._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman"); s.paragraph_format.space_before=Pt(5); s.paragraph_format.space_after=Pt(2)

p=doc.add_paragraph(); p.style=doc.styles["Title"]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run("An Explainable Early-Warning System for ETF Price–NAV Dislocations:\nA Leakage-Controlled Two-ETF Study")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Ansh Kotwal (B2026006), Anish Mayya (B2026005), Rohit Agarwal (B2026037)").bold=True
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run("PGDM Big Data Analytics, Goa Institute of Management\n")
p.add_run("ansh.kotwal2026b@gim.ac.in; anish.mayya2026b@gim.ac.in; rohit.agarwal2026b@gim.ac.in")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Study period: 1 January 2021–16 November 2026 | Final submission")

sec2 = doc.add_section(WD_SECTION.CONTINUOUS); sec2.top_margin=sec.top_margin; sec2.bottom_margin=sec.bottom_margin; sec2.left_margin=sec.left_margin; sec2.right_margin=sec.right_margin
set_columns(sec2, 2, 300); add_page_number(sec2.footer.paragraphs[0])

doc.add_heading("Abstract", level=1)
para(doc, "This study tests whether complex machine-learning classifiers improve next-trading-day warnings of abnormal exchange-traded fund (ETF) price–net asset value (NAV) dislocations over a transparent rule. Official NSE market data, AMFI NAV, NIFTY 50 and India VIX are reconciled for NIFTYBEES and, as an external validation, SBI Nifty 50 ETF over January 2021–November 2026. An event occurs when the next session’s absolute premium or discount exceeds the rolling 95th percentile of 252 complete observations frozen at the prediction date. Each ETF yields 1,185 leakage-controlled forecasts; NIFTYBEES has 80 events and SBI ETF has 75. Three purged expanding-window tests compare a current gap-to-threshold ratio with logistic regression, decision tree and random forest. The transparent ratio leads mean test PR-AUC on both ETFs (0.233 and 0.189), winning two of three folds in each. NIFTYBEES paired block-bootstrap intervals establish superiority over the tree but not over logistic regression or forest. A past-only adaptive policy and a contemporaneous two-ETF queue expose workload drift and cap review at one ETF per date. The evidence supports an explainable monitoring workflow, not executable arbitrage or universal model superiority.")
para(doc, "Index Terms—exchange-traded funds, price–NAV dislocation, early warning, walk-forward validation, interpretable machine learning, external validation.")

doc.add_heading("1. Introduction and business problem", level=1)
para(doc, "An ETF trades continuously although its underlying portfolio is summarized by NAV. Creation/redemption and arbitrage constrain premiums and discounts, but transaction costs, inventory limits, price discovery and liquidity can delay convergence [1], [2]. An investor may therefore transact at an unfavorable price even when the benchmark moves little.")
para(doc, "We ask whether information available after the official date-t NAV publication can warn of an abnormal absolute price–NAV dislocation on the next actual NSE session. The output is a review priority for an investor, sponsor or monitoring desk. It is not an order, return forecast or profit estimate. The study first audits NIFTYBEES and then repeats the frozen design on SBI Nifty 50 ETF, which tracks the same NIFTY 50 TRI under a different issuer.")

doc.add_heading("2. Related work and originality", level=1)
para(doc, "ETF pricing research documents economically meaningful premiums, discounts and limits to arbitrage [1], [2], [9]. Indian studies report price–NAV persistence, lead–lag effects, tracking inefficiency and links with spreads and fund characteristics [3]–[8]. Precision–recall evaluation is appropriate when the event class is rare [15], while interpretable rules are valuable in high-stakes decision support [17].")
para(doc, "Research gap and contribution. The reviewed Indian studies mainly explain contemporaneous pricing or correction dynamics. We contribute a joint prospective design: post-NAV timing; an ETF-relative rolling label; simple rules as serious competitors; purged repeated out-of-time tests; paired dependent-data uncertainty; calibration and feature ablation; past-only capacity controls; and external validation on a second, identity-reconciled ETF. This is a methodological and operational contribution, not a claim to invent premium/discount prediction.", "Research gap and contribution.")

doc.add_heading("3. Data, identity reconciliation and timing", level=1)
para(doc, "NSE security-level archives provide price and liquidity fields [10]. AMFI provides official NAV [11], NIFTY Indices supplies the benchmark [12], and NSE supplies India VIX [13]. NIFTYBEES uses AMFI scheme 140084 and ISIN INF204KB14I2. SBI Nifty 50 ETF uses scheme 135106 and ISIN INF200KA1FS1 [18]. The NSE history contains SETFNIF50 through 29 October 2026 and SBINIFTY50 from 30 October; both are mapped to one canonical ETF while the source symbol is retained.")
table(doc, "Table 1. Reconciled samples", ["Stage","NIFTYBEES","SBI ETF"], [
    ("NSE market rows","1,456","1,456"),("Official AMFI NAV rows","1,451","1,461"),
    ("Complete aligned rows","1,446","1,446"),("Eligible forecasts","1,185","1,185"),
    ("Primary events","80","75")], widths=[1.55,.72,.72])
para(doc, "Missing NAV and controls are not imputed. Special-session mismatches and two India VIX source-zero anomalies are excluded through the complete-case rule. The maximum retained NIFTYBEES absolute gap is 3.010% on 4 June 2024 and remains as a flagged extreme.")
para(doc, "Prediction timing. All date-t features are evaluated after AMFI publishes the corresponding official NAV. SEBI generally specifies an 11 p.m. same-business-day disclosure for domestic schemes, with exceptions [14]. Historical observation-level release records were unavailable, so this cutoff is a monitored assumption. The operational fallback records retrieval time and source identity; unavailable current NAV invokes the one-day-delayed stress specification, while inconsistent records trigger manual data review.", "Prediction timing.")

doc.add_heading("4. Prospective modelling methodology", level=1)
doc.add_heading("4.1 Label without look-ahead", level=2)
para(doc, "For ETF close Pₜ and official same-date NAVₜ, define dₜ = 100(Pₜ − NAVₜ)/NAVₜ and aₜ = |dₜ|. At prediction date t, qₜ is the 95th percentile of exactly 252 complete observations ending on t. The next-session outcome is yₜ₊₁ = 1{aₜ₊₁ > qₜ}. Thus the target cannot set its own threshold. The explainable primary score is sₜ = aₜ/qₜ: every value is a directly auditable current gap relative to its abnormality boundary.")
doc.add_heading("4.2 Predictors, models and folds", level=2)
para(doc, "Twenty-five date-t or earlier predictors cover gap history, ETF/NAV/index returns, India VIX, volume, turnover, delivery and intraday range. Comparators are historical prevalence, current absolute gap, gap ratio, event persistence, L2 logistic regression, a bounded tree and a 400-tree forest. Scaling is learned on training rows only; seed 42 is fixed. Hyperparameters maximize validation PR-AUC with Brier score as tie-breaker.")
table(doc, "Table 2. Purged expanding-window event counts", ["ETF","Test","Val. events","Test events"], [
    ("NIFTYBEES","2024","2","26"),("NIFTYBEES","2025","26","5"),("NIFTYBEES","2026","5","34"),
    ("SBI ETF","2024","5","23"),("SBI ETF","2025","23","7"),("SBI ETF","2026","7","32")], widths=[.95,.55,.75,.75])
para(doc, "Training expands through the year before validation; the immediately following year is untouched test data. One overlapping forward-label interval is purged at each boundary. PR-AUC is primary; ROC-AUC, Brier score, log loss, calibration and fixed-budget precision/recall are secondary. NIFTYBEES uncertainty uses 2,000 paired moving-block bootstrap resamples with five- and ten-observation blocks [16].")

doc.add_heading("5. Results", level=1)
doc.add_heading("5.1 Repeated out-of-time comparison", level=2)
table(doc, "Table 3. Mean test PR-AUC across 2024–2026", ["Approach","NIFTYBEES","SBI ETF"], [
    ("Historical prevalence","0.096","0.091"),("Current absolute gap","0.218","0.180"),
    ("Current gap ratio","0.233","0.189"),("Event persistence","0.154","0.117"),
    ("Logistic regression","0.169","0.128"),("Decision tree","0.156","0.106"),("Random forest","0.184","0.128")], widths=[1.55,.72,.72])
para(doc, "The current gap ratio has the highest mean PR-AUC on both ETFs and wins 2024 and 2026 for each. NIFTYBEES fold values are 0.293, 0.116 and 0.290; SBI values are 0.214, 0.064 and 0.290. The weak 2025 results coincide with only five and seven test events. Random forest is the best SBI classifier on average, yet the transparent score remains higher.")
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(str(chart), width=Inches(3.15))
cap=doc.add_paragraph("Figure 1. External validation preserves the main ranking."); cap.style=doc.styles["Caption"]; cap.alignment=WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("5.2 Uncertainty, feature value and sensitivity", level=2)
para(doc, "For NIFTYBEES, the gap-ratio mean PR-AUC has a 95% block-bootstrap interval of [0.160, 0.349]. Its paired advantage is +0.078 over the tree [0.019, 0.168], +0.064 over logistic regression [−0.012, 0.164] and +0.049 over forest [−0.024, 0.128]. Only the tree comparison excludes zero; universal superiority is therefore unsupported.")
para(doc, "Feature ablation shows that adding NIFTY 50 and India VIX raises logistic mean PR-AUC from 0.153 to 0.195, whereas adding liquidity proxies alone yields 0.150 and all features yield 0.169. A one-day-delayed NAV stress test reduces the gap-ratio mean to 0.160 and forest to 0.161. At the 97.5th-percentile label, forest leads by 0.002, but the 2025 test fold has one event under that label; the margin is treated as noise. Fixed 0.50% and 1.00% labels are too sparse for the predeclared folds.")

doc.add_heading("5.3 Ex-ante capacity and two-ETF queue", level=2)
para(doc, "Retrospective top-decile tables compare ranking at equal completed-fold capacity; they are not deployable cutoffs. The live-style adaptive policy uses the empirical 90th percentile of the most recent 252 scores observed strictly before each prediction. No test label or future test-year score enters the cutoff.")
table(doc, "Table 4. Past-only adaptive gap-ratio policy", ["ETF","Alerts","TP","Precision","Recall"], [
    ("NIFTYBEES","108","29","26.9%","44.6%"),("SBI ETF","102","21","20.6%","33.9%")], widths=[.95,.5,.4,.62,.62])
para(doc, "A contemporaneous multi-ETF queue first applies each ETF's own past-only cutoff. If both qualify on a date, it reviews the larger current score divided by its past cutoff, limiting workload to one ETF per date. Across 2024–2026, 210 ETF candidates collapse to 142 review dates; 68 dates have two candidates. The queue captures 31 of 127 ETF-events, with 21.8% precision and 24.4% event recall. Annual review dates are 71, 14 and 57, showing that adaptive thresholds reduce but do not eliminate workload drift.")

doc.add_heading("5.4 Calibration, explanation and sparse tuning", level=2)
para(doc, "In the 2026 NIFTYBEES holdout, logistic regression records Brier score 0.134, versus 0.152 for the tree and 0.162 for forest, but its calibration slope of 0.355 indicates unstable probability spread. Standardized coefficients explain the fitted logistic model; they are not causal. Turnover, VIX and delivery rank highly in the 2026 fit, while the gap ratio ranks first in earlier folds. Coefficient rank within one regularized fit does not establish out-of-sample value, as ablation results and selected regularization change across folds.")
para(doc, "Sparse validation makes tuning fragile. With two NIFTYBEES validation events in 2023, twelve forest configurations lie within 0.01 PR-AUC of the selected model and three tie exactly. With five events in 2025, three of four logistic settings are near-best. The selected configurations are procedural choices under a frozen grid, not precisely identified optima.")

doc.add_heading("6. Discussion, significance and limitations", level=1)
para(doc, "The replicated result is the main practical contribution: model complexity does not reliably improve next-day screening. The same transparent ratio leads on a second broad-market ETF without changing the label, features, folds or tuning grid. This strengthens external validity beyond a one-fund status report while preserving a clear operational interpretation.")
para(doc, "The system remains a monitoring aid. It does not observe bid–ask spreads, order-book depth, market impact, creation-unit constraints, authorized-participant inventory or executable prices. Basis-point differences are absolute price–NAV gaps, not returns or profits. Both funds track the same index and are relatively liquid; results may not transfer to sectoral, thematic, international, commodity, debt or illiquid ETFs. Historical NAV release timestamps were not reconstructed, and event counts remain small in some years.")

doc.add_heading("7. Reproducibility and responsible AI", level=1)
para(doc, "Repository: https://github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning. The complete workflow uses pinned dependencies and seed 42. Scripts 01–21 reproduce the NIFTYBEES study; scripts 22–25 prepare SBI data, repeat walk-forward evaluation, run its online policy and build the one-review-per-day queue. Table 2 maps to the two walk-forward result JSON files; Table 3 to both Walk_Forward_Metrics CSVs; Table 4 to both Online_Alert_Model_Summary CSVs; the queue maps to Multi_ETF_Capacity_Policy_Yearly.csv and row-level candidate outputs. Raw NSE and AMFI downloads remain immutable. Full retuning can take tens of minutes on a typical laptop.")
para(doc, "AI-use declaration. Generative AI assisted literature discovery, code drafting, language editing and formatting. We independently reviewed sources, verified official data identities, executed the workflow, checked reported outputs and approved the submitted wording. The authors remain responsible for the design, interpretation and errors.", "AI-use declaration.")

doc.add_heading("8. Conclusion", level=1)
para(doc, "Across two independently sourced NIFTY 50 ETFs, the current absolute gap divided by its trailing abnormality threshold is a stronger observed mean ranker than the tested classifiers. NIFTYBEES paired evidence establishes superiority only over the bounded tree, so the conclusion concerns operational robustness rather than universal statistical dominance. Past-only cutoffs and a one-review-per-day queue make workload measurable, expose drift and prevent future-year ranking from masquerading as deployment. The final system is explainable, reproducible and suitable for manual risk screening, subject to NAV timing, calibration and source-quality controls.")

doc.add_heading("References", level=1)
refs = [
"[1] A. Petajisto, ‘Inefficiencies in the Pricing of Exchange-Traded Funds,’ Financial Analysts Journal, 73(1), 24–54, 2017, doi:10.2469/faj.v73.n1.7.",
"[2] J. Hilliard, ‘Premiums and Discounts in ETFs,’ Global Finance Journal, 25(2), 90–107, 2014.",
"[3] Y. V. Reddy and P. Dhabolkar, ‘Pricing Efficiency of Exchange Traded Funds in India,’ Organizations and Markets in Emerging Economies, 11(1), 244–268, 2020.",
"[4] G. Goel and E. Ahluwalia, ‘Do Pricing Efficiencies in Indian Equity ETF Market Impact Its Performance?’ Global Finance Journal, 49, 100654, 2021.",
"[5] R. Shanmugham and Zabiulla, ‘Pricing Efficiency of Nifty BeES in Bullish and Bearish Markets,’ Global Business Review, 13(1), 109–121, 2012.",
"[6] V. Tripathi and A. Sethi, ‘Tracking Performance of Indian Index ETFs,’ Vision, 26(3), 339–350, 2022.",
"[7] V. D. M. V. Lakshmi, ‘Do Exchange Traded Funds in India Have Tracking and Pricing Efficiency?’ Advances in Decision Sciences, 26(2), 1–25, 2022.",
"[8] M. Dahiya and D. P. Warne, ‘Arbitrage Opportunities in Exchange Traded Funds,’ International Journal of Diplomacy and Economy, 12(2), 219–233, 2026.",
"[9] D. E. Rappoport and T. Tuzun, ‘Arbitrage and Liquidity,’ Federal Reserve FEDS 2020-097, 2020.",
"[10] National Stock Exchange of India, Security-wise Price, Volume and Deliverable Position Data, https://www.nseindia.com/report-detail/eq_security.",
"[11] Association of Mutual Funds in India, Historical NAV, https://www.amfiindia.com/net-asset-value/nav-history.",
"[12] NSE Indices, Historical Index Reports, https://www.niftyindices.com/reports/historical-data.",
"[13] National Stock Exchange of India, Historical India VIX Data, https://www.nseindia.com/reports-indices-historical-vix.",
"[14] Securities and Exchange Board of India, Master Circular for Mutual Funds, NAV disclosure timelines, 20 March 2026.",
"[15] T. Saito and M. Rehmsmeier, ‘The Precision–Recall Plot Is More Informative,’ PLOS ONE, 10(3), e0118432, 2015.",
"[16] H. R. Künsch, ‘The Jackknife and the Bootstrap for General Stationary Observations,’ Annals of Statistics, 17(3), 1217–1241, 1989.",
"[17] C. Rudin, ‘Stop Explaining Black Box Machine Learning Models for High Stakes Decisions,’ Nature Machine Intelligence, 1, 206–215, 2019.",
"[18] AMFI, Scheme Summary Document: SBI ETF Nifty 50, scheme code 135106, ISIN INF200KA1FS1, https://portal.amfiindia.com/spages/SSD_9357.pdf.",
]
for r in refs:
    p=doc.add_paragraph(r); p.paragraph_format.left_indent=Inches(.12); p.paragraph_format.first_line_indent=Inches(-.12); p.paragraph_format.space_after=Pt(1)
    for run in p.runs: run.font.size=Pt(7)

doc.core_properties.title = "An Explainable Early-Warning System for ETF Price–NAV Dislocations"
doc.core_properties.subject = "Leakage-controlled two-ETF external validation"
doc.core_properties.author = "Ansh Kotwal; Anish Mayya; Rohit Agarwal"
doc.save(DOCX)
with tempfile.TemporaryDirectory(prefix="two_etf_pdf_") as tmp:
    subprocess.run(
        ["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(DOCX)],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    converted = Path(tmp) / f"{DOCX.stem}.pdf"
    if not converted.exists():
        raise FileNotFoundError("LibreOffice did not create the expected PDF")
    shutil.copy2(converted, PAPER / "main.pdf")
print(DOCX)
print(PAPER / "main.pdf")
