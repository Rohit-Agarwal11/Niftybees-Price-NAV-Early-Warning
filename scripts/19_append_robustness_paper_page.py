"""Append reproducible robustness evidence to the four-page core paper."""
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "paper" / "core_main_4page.pdf"
PAPER = ROOT / "paper" / "main.pdf"
TIMELINE = ROOT / "figures" / "ETF_Operational_Timeline.png"
ONLINE_WORKLOAD = ROOT / "figures" / "ETF_Online_Alert_Workload.png"
doc = fitz.open(SOURCE)
if len(doc) < 4:
    raise RuntimeError("Expected the four-page core paper")
if len(doc) > 4:
    doc.select(range(4))

css = """
* { font-family:'Times New Roman',serif; color:#000; }
p { font-size:9.5pt; line-height:1.08; text-align:justify; margin:0 0 5pt 0; }
h1 { font-size:12pt; font-weight:normal; text-align:center; margin:0 0 7pt 0; }
h2 { font-size:10.5pt; font-weight:normal; text-align:left; margin:5pt 0 4pt 0; }
table { width:100%; border-collapse:collapse; font-size:8.2pt; margin:4pt 0 7pt 0; }
th { border-top:1pt solid #000; border-bottom:.55pt solid #000; font-weight:normal; }
td,th { padding:2pt; text-align:right; vertical-align:top; }
td:first-child,th:first-child { text-align:left; }
tr:last-child td { border-bottom:1pt solid #000; }
.caption { font-size:8.8pt; line-height:1.05; text-align:center; margin:2pt 0 6pt 0; }
.note { font-size:8.5pt; line-height:1.04; font-style:italic; }
"""

def replace(page, rect, html, scale=.90):
    page.draw_rect(rect, color=None, fill=(1,1,1), overlay=True)
    spare, used = page.insert_htmlbox(rect, html, css=css, scale_low=scale, overlay=True)
    if spare < -.1:
        raise RuntimeError(f"Text overflow in {rect}: {spare}")

budget_text = """<h2>D. Business alert budget and temporal shift</h2><p>The completed-fold 10% diagnostic selects 72 reviews and detects 19 of 65 events. It compares ranking quality at equal capacity but uses each completed test fold's score ordering, so it is not the deployed daily policy. Appendix B reports ex-ante cutoffs based only on validation and earlier test-date scores.</p>"""
temporal_text = """<p>Locked validation cutoffs reveal large workload drift rather than a stable 10% capacity. We therefore report their realized alert rates and an adaptive past-score policy instead of using future test-year ranks for daily decisions.</p>"""
shift_text = """<p>Event prevalence changes from 10.7% in 2024 to 2.0% in 2025 and 15.9% in 2026. Median validation-to-test feature PSI rises from 0.141 to 0.191 and 0.222. Locked cutoffs intended for 10% alerts flag 0–5.3% of 2025 dates but 22.9–39.3% in 2026 for the gap score and classifiers. In 2026, logistic, tree and forest Brier scores are 0.134, 0.152 and 0.162. Appendix B reports the resulting ex-ante workload.</p>"""
discussion = """<p>The evidence addresses the concern that model complexity might be adopted merely for sophistication. The simple gap ratio leads observed mean out-of-time PR-AUC and retrospective pooled precision, while paired uncertainty establishes superiority only over the bounded tree. Table V is fold-specific: the gap ratio ranks first by absolute logistic coefficient in 2024 and 2025, but coefficient rank and selected <i>C</i> change across folds.</p><p>A live desk compares today's score with a cutoff estimated only from previously observed scores; it cannot know the future test-year decile. The adaptive rolling-252 policy still exhibits workload drift, which is reported as an operating result. The model does not estimate executable prices, direction, spreads, order-book depth, market impact, creation/redemption costs or profit. The 6.00-bps result is an absolute-gap difference, not a return. Evidence covers one ETF; validation contains two and five events in two folds; and historical NAV release timestamps were unavailable.</p>"""
replace(doc[2], fitz.Rect(45,547,305,625), budget_text, .78)
replace(doc[2], fitz.Rect(309,244,568,286), temporal_text, .78)
replace(doc[2], fitz.Rect(307,305,568,535), discussion, .72)
replace(doc[2], fitz.Rect(45,622,305,711), shift_text, .76)

conclusion = """<p>In a leakage-controlled NIFTYBEES pilot with 1,185 eligible forecasts, the current gap-to-rolling-threshold ratio leads observed mean out-of-time PR-AUC (0.233), although paired superiority is established only over the decision tree. The original top-10% results are retrospective ranking diagnostics. A deployable adaptive rolling-252 policy uses only past scores, issues 108 alerts across 702 held-out dates, and detects 29 of 65 events (26.9% precision; 44.6% recall), while revealing material workload drift. The 6.00-bps alerted/non-alerted difference is an absolute-gap comparison, not executable profit. Delayed-NAV and tuning-sensitivity results reinforce the need for a documented information fallback and cautious model selection. The evidence supports a transparent monitoring aid with calibration and drift controls; generalization to additional verified ETFs remains open.</p>"""
repro = """<h1>VII. REPRODUCIBILITY AND RESPONSIBLE AI USE</h1><p>The repository contains cleaned inputs, provenance, leakage audits, configuration, scripts, predictions and sensitivity outputs. Exact reproduction requires Python 3.11/3.12 and pinned versions; the full workflow can take tens of minutes. Tables II–III map to <i>ETF_Walk_Forward_Metrics.csv</i>; Table IV to <i>ETF_Alert_Budget_Summary.csv</i>; Table V to <i>ETF_Logistic_Standardized_Coefficients.csv</i>; Tables VI–VII to their named robustness CSVs; Table VIII to <i>ETF_Online_Alert_Fold_Summary.csv</i>; and Table IX to <i>ETF_Tuning_Sensitivity.csv</i>. Date-level online decisions are in <i>ETF_Online_Alert_Daily.csv</i>. Seeds are fixed (main seed 42). Repository: github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning.</p>"""
replace(doc[3], fitz.Rect(46,48,305,195), repro, .70)
replace(doc[3], fitz.Rect(46,287,305,421), conclusion, .82)

width, height = doc[0].rect.width, doc[0].rect.height
page = doc.new_page(width=width, height=height)
page.insert_htmlbox(fitz.Rect(40,25,width-40,50), "<h1>APPENDIX A. ADDITIONAL ROBUSTNESS AND MONITORING EVIDENCE</h1>", css=css)
page.insert_image(fitz.Rect(48,54,width-48,194), filename=str(TIMELINE), keep_proportion=True)
page.insert_htmlbox(fitz.Rect(45,195,width-45,232), "<p class='caption'>Fig. 3. Information timing and operational workflow. The 11 p.m. NAV cutoff is stipulated; actual release timestamps were unavailable. Reviewer-requested analyses retain the frozen label and folds and are reported regardless of result.</p>", css=css)

left = """
<h2>A. Magnitude of the flagged dislocation</h2>
<p>The retrospective 10% gap-ratio diagnostic flags 72 of 702 held-out dates. Those dates have larger next-session absolute price–NAV gaps:</p>
<table><tr><th>Group</th><th>N</th><th>Events</th><th>Mean</th><th>Median</th><th>P90</th></tr>
<tr><td>Not alerted</td><td>630</td><td>46</td><td>12.49</td><td>11.33</td><td>21.18</td></tr>
<tr><td>Alerted</td><td>72</td><td>19</td><td>18.49</td><td>17.20</td><td>36.56</td></tr></table>
<p class='note'>Table VI. Absolute dislocation in basis points.</p>
<p>The mean difference is 6.00 bps. A 5,000-resample stratified bootstrap gives a 95% interval of 2.84–9.45 bps; the median difference is 5.87 bps (1.83–8.06). This is an absolute-gap difference, not a return, alpha estimate or executable profit.</p>
<h2>B. Workload interpretation</h2>
<p>The completed-fold diagnostic produces 72 reviews and detects 19 of 65 events. It holds capacity constant for model comparison but is not the daily deployment rule.</p>
"""
right = """
<h2>C. One-day delayed-NAV stress test</h2>
<p>The stress scenario keeps date-<i>t</i> ETF market information but replaces the official NAV with date <i>t−1</i>. All NAV-dependent features are rebuilt and each classifier is retuned within the frozen folds.</p>
<table><tr><th>Model</th><th>Mean<br>PR-AUC</th><th>10%<br>precision</th><th>10%<br>recall</th></tr>
<tr><td>Gap ratio</td><td>0.160</td><td>17.1%</td><td>19.0%</td></tr>
<tr><td>Logistic</td><td>0.148</td><td>14.4%</td><td>21.8%</td></tr>
<tr><td>Tree</td><td>0.110</td><td>14.4%</td><td>21.8%</td></tr>
<tr><td>Random forest</td><td>0.161</td><td>18.1%</td><td>20.8%</td></tr></table>
<p class='note'>Table VII. Performance when the current official NAV is delayed.</p>
<p>Performance falls and the gap ratio and random forest become effectively tied. Timely official NAV availability is therefore a material operating assumption.</p>
<h2>D. Gradient-boosting comparator</h2>
<p>A validation-tuned histogram gradient-boosting model records PR-AUC of 0.185, 0.037 and 0.212 in 2024–2026, for a mean of 0.145. Its mean 10% precision is 13.1%. It does not close the gap to the transparent rule's original 0.233 mean PR-AUC.</p>
<p class='note'>Reproduce from ETF_Dislocation_Size_by_Alert.csv, ETF_NAV_Timing_Stress_Summary.csv and ETF_Gradient_Boosting_Metrics.csv.</p>
"""
page.insert_htmlbox(fitz.Rect(42,236,296,height-38), left, css=css, scale_low=.88)
page.insert_htmlbox(fitz.Rect(316,236,width-42,height-38), right, css=css, scale_low=.88)

# Appendix B answers the second review's deployability and sparse-tuning concerns.
page = doc.new_page(width=width, height=height)
page.insert_htmlbox(fitz.Rect(40,25,width-40,50), "<h1>APPENDIX B. EX-ANTE ALERT POLICY AND TUNING SENSITIVITY</h1>", css=css)
page.insert_image(fitz.Rect(48,52,width-48,270), filename=str(ONLINE_WORKLOAD), keep_proportion=True)
page.insert_htmlbox(fitz.Rect(45,268,width-45,302), "<p class='caption'>Fig. 4. Realized alert rates under cutoffs fixed before testing or updated from the most recent 252 past scores. The dashed line is the intended 10% workload; no future test score or label sets a cutoff.</p>", css=css)

online_left = """
<h2>A. Ex-ante gap-ratio policy</h2>
<table><tr><th>Year</th><th>Policy</th><th>Alerts</th><th>Rate</th><th>TP</th><th>Prec.</th><th>Recall</th></tr>
<tr><td>2024</td><td>Locked</td><td>68</td><td>28.1%</td><td>16</td><td>23.5%</td><td>61.5%</td></tr>
<tr><td>2025</td><td>Locked</td><td>4</td><td>1.6%</td><td>1</td><td>25.0%</td><td>20.0%</td></tr>
<tr><td>2026</td><td>Locked</td><td>84</td><td>39.3%</td><td>18</td><td>21.4%</td><td>52.9%</td></tr>
<tr><td>2024</td><td>Rolling-252</td><td>50</td><td>20.7%</td><td>14</td><td>28.0%</td><td>53.8%</td></tr>
<tr><td>2025</td><td>Rolling-252</td><td>9</td><td>3.7%</td><td>1</td><td>11.1%</td><td>20.0%</td></tr>
<tr><td>2026</td><td>Rolling-252</td><td>49</td><td>22.9%</td><td>14</td><td>28.6%</td><td>41.2%</td></tr></table>
<p class='note'>Table VIII. Realized workload and detection from deployable score cutoffs.</p>
<p>Pooled, the rolling policy issues 108 alerts, detects 29 of 65 events, and records 26.9% precision and 44.6% recall. It reduces maximum annual workload drift from 29.3 to 12.9 percentage points but cannot eliminate regime shift.</p>
"""
online_right = """
<h2>B. Sparse-event tuning sensitivity</h2>
<table><tr><th>Test</th><th>Val. events</th><th>Model</th><th>Grid</th><th>Near-best</th><th>Best-second</th></tr>
<tr><td>2024</td><td>2</td><td>Logistic</td><td>4</td><td>1</td><td>0.014</td></tr>
<tr><td>2024</td><td>2</td><td>Tree</td><td>24</td><td>4</td><td>0.009</td></tr>
<tr><td>2024</td><td>2</td><td>Forest</td><td>36</td><td>12</td><td>0.000</td></tr>
<tr><td>2025</td><td>26</td><td>Logistic</td><td>4</td><td>1</td><td>0.055</td></tr>
<tr><td>2025</td><td>26</td><td>Tree</td><td>24</td><td>12</td><td>0.000</td></tr>
<tr><td>2025</td><td>26</td><td>Forest</td><td>36</td><td>3</td><td>0.002</td></tr>
<tr><td>2026</td><td>5</td><td>Logistic</td><td>4</td><td>3</td><td>0.007</td></tr>
<tr><td>2026</td><td>5</td><td>Tree</td><td>24</td><td>1</td><td>0.011</td></tr>
<tr><td>2026</td><td>5</td><td>Forest</td><td>36</td><td>2</td><td>0.000</td></tr></table>
<p class='note'>Table IX. Near-best means validation PR-AUC within 0.01 of the selected configuration.</p>
<p>With two events, twelve forest configurations are near-best and three tie exactly. With five events, three of four logistic settings are near-best. Selected hyperparameters are therefore prespecified choices, not precisely identified optima.</p>
<h2>C. NAV availability fallback</h2>
<p>Historical observation-level release times remain unavailable. The operational log records the retrieval timestamp, source identity and fallback status. Current NAV invokes the main model; unavailable NAV invokes the delayed-NAV model; inconsistent records create a manual data-quality review.</p>
"""
page.insert_htmlbox(fitz.Rect(42,306,296,height-38), online_left, css=css, scale_low=.84)
page.insert_htmlbox(fitz.Rect(316,306,width-42,height-38), online_right, css=css, scale_low=.84)

tmp = PAPER.with_suffix('.tmp.pdf')
doc.save(tmp, garbage=4, deflate=True)
doc.close()
tmp.replace(PAPER)
print(PAPER)
