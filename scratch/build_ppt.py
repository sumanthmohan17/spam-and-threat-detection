from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT_PPT = Path(r"d:\Spam and Threat Detection\UNIFIED_PHISHING_AND_EMAIL_SPAM_DETECTION_ICMAiSEM_2026.pptx")
ASSETS_DIR = Path(r"d:\Spam and Threat Detection\scratch\ppt_assets")
CHROME_IMG = Path(r"d:\Spam and Threat Detection\report_assets\Fig_6_4_Screenshot_Chrome_Extension.png")

# Palette matching ICMAiSEM 2026 template
PURPLE = RGBColor(112, 48, 160)      # #7030A0
NAVY = RGBColor(0, 32, 96)           # #002060
BLUE = RGBColor(0, 112, 192)         # #0070C0
CARD_BLUE = RGBColor(68, 114, 196)   # #4472C4
SLATE = RGBColor(51, 63, 80)         # #333F50
DARK = RGBColor(26, 32, 44)          # #1A202C
GRAY = RGBColor(115, 115, 115)       # #737373
LIGHT_BG = RGBColor(246, 248, 252)
LIGHT_PURPLE = RGBColor(245, 240, 250)
WHITE = RGBColor(255, 255, 255)
BORDER_GRAY = RGBColor(210, 218, 228)

FONT_SERIF = "Georgia"
FONT_SANS = "Calibri"


def set_slide_bg(slide, color=WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text="", *, font_name=FONT_SERIF, size=14, bold=False, italic=False,
                color=DARK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, word_wrap=True):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = word_wrap
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_header_and_footer(slide, slide_num=None, show_footer=True):
    # Subtle conference identity pill top-left (reserved area where template logos sit)
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.4), Inches(0.22), Inches(4.5), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = LIGHT_PURPLE
    pill.line.color.rgb = PURPLE
    pill.line.width = Pt(1.0)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r1 = p.add_run()
    r1.text = "ICMAiSEM 2026"
    r1.font.name = FONT_SERIF
    r1.font.size = Pt(10.5)
    r1.font.bold = True
    r1.font.color.rgb = PURPLE
    r2 = p.add_run()
    r2.text = "  |  A.V. College • IAS • ECLearnix"
    r2.font.name = FONT_SANS
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = SLATE

    # Thin divider line top right
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.05), Inches(0.40), Inches(7.88), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_GRAY
    line.line.fill.background()

    if show_footer:
        add_textbox(
            slide, 3.8, 7.05, 5.8, 0.32,
            "Paper ID : 2612XXX       Category : UG",
            font_name=FONT_SANS, size=10, color=GRAY, align=PP_ALIGN.CENTER,
        )
        if slide_num is not None:
            add_textbox(
                slide, 12.1, 7.05, 0.85, 0.32,
                f"{slide_num} / 15",
                font_name=FONT_SANS, size=9.5, color=GRAY, align=PP_ALIGN.RIGHT,
            )


def add_bullets(tf, items, *, font_name=FONT_SERIF, size=15.5, space_after=10, bullet_char="• "):
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        r_b = p.add_run()
        r_b.text = bullet_char
        r_b.font.name = font_name
        r_b.font.size = Pt(size)
        r_b.font.bold = True
        r_b.font.color.rgb = PURPLE
        if lead:
            r_l = p.add_run()
            r_l.text = lead + " "
            r_l.font.name = font_name
            r_l.font.size = Pt(size)
            r_l.font.bold = True
            r_l.font.color.rgb = NAVY
        r_t = p.add_run()
        r_t.text = body
        r_t.font.name = font_name
        r_t.font.size = Pt(size)
        r_t.font.color.rgb = DARK


def add_card(slide, left, top, width, height, title, body, *, border_color=CARD_BLUE, fill_color=WHITE,
             title_size=13.5, body_size=12.5, title_color=NAVY):
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    rect.adjustments[0] = 0.06
    rect.fill.solid()
    rect.fill.fore_color.rgb = fill_color
    rect.line.color.rgb = border_color
    rect.line.width = Pt(1.5)
    tf = rect.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.18)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.10)

    p = tf.paragraphs[0]
    p.line_spacing = 1.18
    if title:
        r1 = p.add_run()
        r1.text = title + "\n"
        r1.font.name = FONT_SERIF
        r1.font.size = Pt(title_size)
        r1.font.bold = True
        r1.font.color.rgb = title_color
    r2 = p.add_run()
    r2.text = body
    r2.font.name = FONT_SERIF
    r2.font.size = Pt(body_size)
    r2.font.color.rgb = DARK
    return rect


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: Title Slide (Template Slide 3)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)
    add_header_and_footer(s1, show_footer=False)

    add_textbox(
        s1, 1.0, 0.85, 11.33, 1.35,
        "International Conference on Multidisciplinary Advances in AI,\n"
        "Science, Engineering, and Management for Sustainable Development",
        font_name=FONT_SERIF, size=21, bold=True, color=PURPLE, align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1, 2.5, 2.25, 8.3, 0.75,
        "ICMAiSEM 2026",
        font_name=FONT_SERIF, size=34, bold=True, color=PURPLE, align=PP_ALIGN.CENTER,
    )
    # Dates badge
    badge = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.7), Inches(2.38), Inches(2.95), Inches(0.40))
    badge.fill.solid()
    badge.fill.fore_color.rgb = BLUE
    badge.line.fill.background()
    tf_b = badge.text_frame
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    pb = tf_b.paragraphs[0]
    pb.alignment = PP_ALIGN.CENTER
    rb = pb.add_run()
    rb.text = "Dates: 11.12.2026 & 12.12.2026"
    rb.font.name = FONT_SANS
    rb.font.size = Pt(12)
    rb.font.bold = True
    rb.font.color.rgb = WHITE

    # Organised by
    tb_org = add_textbox(s1, 1.4, 3.05, 10.5, 1.15)
    tf_org = tb_org.text_frame
    p1 = tf_org.paragraphs[0]
    p1.space_after = Pt(4)
    r1 = p1.add_run()
    r1.text = "Organised by"
    r1.font.name = FONT_SANS
    r1.font.size = Pt(14)
    r1.font.bold = True
    r1.font.color.rgb = DARK
    p2 = tf_org.add_paragraph()
    p2.line_spacing = 1.2
    r2 = p2.add_run()
    r2.text = (
        "Jointly organized by the Research & Development Committee of A.V. College of Arts, Science & Commerce "
        "(Autonomous), Hyderabad, in collaboration with the Institute of Asian Studies and ECLearnix Edtech Private "
        "Limited, Coimbatore, Tamil Nadu, India."
    )
    r2.font.name = FONT_SERIF
    r2.font.size = Pt(13.5)
    r2.font.color.rgb = DARK

    # Paper Title navy highlight box (matching Template Slide 3)
    title_box = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(4.35), Inches(11.63), Inches(0.82))
    title_box.fill.solid()
    title_box.fill.fore_color.rgb = NAVY
    title_box.line.fill.background()
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    tf_t.vertical_anchor = MSO_ANCHOR.MIDDLE
    pt = tf_t.paragraphs[0]
    pt.alignment = PP_ALIGN.CENTER
    rt1 = pt.add_run()
    rt1.text = "Paper Title : "
    rt1.font.name = FONT_SERIF
    rt1.font.size = Pt(17)
    rt1.font.bold = True
    rt1.font.color.rgb = WHITE
    rt2 = pt.add_run()
    rt2.text = "Unified Phishing and Email Spam Detection System Using Machine Learning"
    rt2.font.name = FONT_SERIF
    rt2.font.size = Pt(16.5)
    rt2.font.color.rgb = WHITE

    # Bottom 3 columns: Authors Details | Paper Id & Category | Presented by
    tb_auth = add_textbox(s1, 0.55, 5.45, 3.8, 1.75)
    tf_a = tb_auth.text_frame
    pa0 = tf_a.paragraphs[0]
    ra0 = pa0.add_run()
    ra0.text = "Authors Details"
    ra0.font.name = FONT_SERIF
    ra0.font.size = Pt(12)
    ra0.font.bold = True
    ra0.font.underline = True
    ra0.font.color.rgb = DARK
    for line_txt in [
        "Ritish Sharma, Sumanth Mohan* (Corr.),",
        "Tejaswi B N, Jeevan Y R (UG Scholars)",
        "Mr. Keerthi K. S. (Asst. Professor)",
        "Dept. of CSE, Malnad College of",
        "Engineering, Hassan, Karnataka, India",
        "*sumanthmohan877@gmail.com",
    ]:
        pa = tf_a.add_paragraph()
        ra = pa.add_run()
        ra.text = line_txt
        ra.font.name = FONT_SERIF
        ra.font.size = Pt(11)
        ra.font.color.rgb = DARK

    tb_mid = add_textbox(s1, 4.5, 5.50, 4.5, 1.2)
    tf_m = tb_mid.text_frame
    pm1 = tf_m.paragraphs[0]
    pm1.alignment = PP_ALIGN.CENTER
    pm1.space_after = Pt(6)
    rm1 = pm1.add_run()
    rm1.text = "Paper Id : "
    rm1.font.name = FONT_SERIF
    rm1.font.size = Pt(14)
    rm1.font.bold = True
    rm1.font.italic = True
    rm2 = pm1.add_run()
    rm2.text = "2612XXX"
    rm2.font.name = FONT_SERIF
    rm2.font.size = Pt(14)
    rm2.font.italic = True
    pm2 = tf_m.add_paragraph()
    pm2.alignment = PP_ALIGN.CENTER
    rm3 = pm2.add_run()
    rm3.text = "Presenter Category : "
    rm3.font.name = FONT_SERIF
    rm3.font.size = Pt(13.5)
    rm3.font.bold = True
    rm3.font.italic = True
    rm4 = pm2.add_run()
    rm4.text = "UG (Dept. of CSE)"
    rm4.font.name = FONT_SERIF
    rm4.font.size = Pt(13.5)
    rm4.font.italic = True

    tb_pres = add_textbox(s1, 9.2, 5.45, 3.6, 1.6)
    tf_p = tb_pres.text_frame
    pp0 = tf_p.paragraphs[0]
    pp0.alignment = PP_ALIGN.RIGHT
    rp0 = pp0.add_run()
    rp0.text = "Presented by"
    rp0.font.name = FONT_SANS
    rp0.font.size = Pt(12)
    rp0.font.bold = True
    rp0.font.italic = True
    for line_txt in [
        "Sumanth Mohan (Corresponding Author)",
        "UG Scholar — Dept. of CSE",
        "Malnad College of Engineering, Hassan",
        "sumanthmohan877@gmail.com",
    ]:
        pp = tf_p.add_paragraph()
        pp.alignment = PP_ALIGN.RIGHT
        rp = pp.add_run()
        rp.text = line_txt
        rp.font.name = FONT_SERIF
        rp.font.size = Pt(11)
        rp.font.italic = True
        rp.font.color.rgb = DARK

    # ------------------------------------------------------------------
    # SLIDE 2: Key talking points / PRESENTATION FRAMEWORK (Template Slide 4)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_header_and_footer(s2, 2)

    add_textbox(
        s2, 0.85, 2.55, 4.3, 1.8,
        "Key talking\npoints",
        font_name=FONT_SERIF, size=38, color=SLATE, align=PP_ALIGN.LEFT,
    )
    add_textbox(
        s2, 6.2, 1.45, 6.2, 0.5,
        "P R E S E N T A T I O N   F R A M E W O R K",
        font_name=FONT_SERIF, size=14, bold=True, color=SLATE,
    )
    tb_fw = add_textbox(s2, 6.3, 2.1, 6.2, 4.4)
    add_bullets(
        tb_fw.text_frame,
        [
            ("", "Abstract & Outline"),
            ("", "Introduction"),
            ("", "Literature Review"),
            ("", "Methodology & System Architecture"),
            ("", "Experiments, Feature Engineering & Ablation"),
            ("", "Implementation & Live Interfaces"),
            ("", "Results, Discussion & Limitations"),
            ("", "Conclusion & References"),
        ],
        font_name=FONT_SERIF, size=17, space_after=12,
    )

    # ------------------------------------------------------------------
    # SLIDE 3: ABSTRACT (Template Slide 5)
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_header_and_footer(s3, 3)

    add_textbox(s3, 0.85, 0.85, 11.6, 0.7, "A B S T R A C T", font_name=FONT_SERIF, size=28, bold=True, color=NAVY)
    tb_abs = add_textbox(s3, 0.85, 1.75, 11.6, 5.0)
    add_bullets(
        tb_abs.text_frame,
        [
            ("Unified Pipeline:", "Builds and evaluates an end-to-end explainable ML system treating phishing websites and spam emails as two sides of the same social-engineering problem behind one FastAPI backend."),
            ("Multi-Signal Classifiers:", "Module 1 combines 21 URL, 64-bit pHash visual-similarity (17 logos), and page-content features in a stacked XGBoost + Random Forest ensemble; Module 2 feeds TF-IDF (250 terms) and 4 keyword-density features into stacked Naive Bayes + XGBoost."),
            ("Verification & Explainability:", "Automatically checks embedded email URLs, cross-checks verdicts against VirusTotal and Google Safe Browsing via rule-based fusion, and generates plain-English explanations with a Groq-hosted LLM."),
            ("Honest Evaluation:", "Using repeated stratified 5-fold CV, the URL stack reaches 90.9% accuracy (F1 91.9%, ROC-AUC 0.944) on 900 URLs and the email stack reaches 83.0% accuracy (macro-F1 82.8%) on 480 emails; ablations and unmeasured components are reported openly."),
        ],
        font_name=FONT_SERIF, size=15.5, space_after=14,
    )

    # ------------------------------------------------------------------
    # SLIDE 4: Outline of Abstract (Template Slide 6)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_header_and_footer(s4, 4)

    add_textbox(s4, 0.85, 0.80, 11.6, 0.65, "Outline of Abstract :", font_name=FONT_SERIF, size=26, bold=True, color=NAVY)

    left_items = [
        ("Problem", "Phishing links and spam emails are usually scanned by siloed detectors that ignore cross-signal cues (message text + embedded URLs + brand impersonation)."),
        ("Scope", "Binary URL phishing classification (900 URLs) and 3-class email classification (480 emails: Legitimate, Spam, Phishing) plus a heuristic Malware rule."),
        ("Strategy", "Unify lexical/WHOIS URL features, perceptual-hash brand matching, NLP email scoring, live threat feeds, and LLM explanations behind one HTTP API."),
    ]
    right_items = [
        ("Plan", "Validate stacked ensembles with repeated 5-fold CV, compare against single-model baselines, and run feature ablation to separate real signal from artifacts."),
        ("Solution", "Implemented FastAPI service powering a Chrome extension, Streamlit dashboard, and web app with VirusTotal, Google Safe Browsing, and Groq LLM."),
        ("Benefits", "Joint screening of emails and their embedded URLs, clear verdicts with safe / review / block actions, and transparent reproducibility."),
    ]

    for idx, (k, v) in enumerate(left_items):
        add_card(s4, 0.65, 1.65 + idx * 1.48, 5.85, 1.32, f"▸ {k}:", v, border_color=CARD_BLUE, fill_color=LIGHT_BG, title_size=13, body_size=11.5, title_color=RGBColor(180, 40, 40))
    for idx, (k, v) in enumerate(right_items):
        add_card(s4, 6.83, 1.65 + idx * 1.48, 5.85, 1.32, f"▸ {k}:", v, border_color=PURPLE, fill_color=LIGHT_PURPLE, title_size=13, body_size=11.5, title_color=RGBColor(180, 40, 40))

    # Bottom process strip
    steps = ["1. URL / Email Input", "2. ML Stack Inference", "3. Embedded URL & Threat Intel", "4. Rule Fusion & Groq LLM", "5. Safe / Review / Block"]
    for idx, st in enumerate(steps):
        add_card(s4, 0.65 + idx * 2.45, 6.20, 2.25, 0.65, "", st, border_color=NAVY, fill_color=WHITE, body_size=10.5)

    # ------------------------------------------------------------------
    # SLIDE 5: Introduction (Template Slide 7)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_header_and_footer(s5, 5)

    add_textbox(s5, 0.85, 2.85, 3.8, 1.2, "Introduction", font_name=FONT_SERIF, size=34, bold=True, color=NAVY)
    tb_intro = add_textbox(s5, 4.9, 1.3, 7.8, 5.4)
    add_bullets(
        tb_intro.text_frame,
        [
            ("Escalating Threats:", "Online banking, e-commerce, and remote collaboration expand attack surfaces where adversaries blend deceptive URLs, spoofed senders, and cloned login pages."),
            ("Architectural Silo Problem:", "Traditional spam filters read message text without analyzing embedded links, while URL scanners evaluate links with no email context."),
            ("ML + Live Intel + LLM:", "Stacked ensembles (XGBoost, Random Forest, Naive Bayes) adapt better than static rules; pairing them with VirusTotal, Google Safe Browsing, and an LLM adds zero-day coverage and readability."),
            ("Four Contributions:", "(1) Working end-to-end API + Chrome extension + Streamlit + web app; (2) Rule-based fusion keeping trained email classes distinct from final actions; (3) Reproducible CV, baselines & ablation; (4) Candid scope & limitations."),
        ],
        font_name=FONT_SERIF, size=14.5, space_after=13,
    )

    # ------------------------------------------------------------------
    # SLIDE 6: Literature Review (Template Slide 8)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_header_and_footer(s6, 6)

    add_textbox(s6, 0.75, 0.80, 11.8, 0.6, "Literature Review", font_name=FONT_SERIF, size=26, bold=True, color=NAVY)

    rows = [
        ("Study", "Focus", "Reported Result", "Scope Relative to This Work"),
        ("Fette et al. (2007); Peng et al. (2018)", "Header, HTML & NLP cues for emails", "Foundational baselines", "Email text only; no URL or page checks"),
        ("Sahingoz et al. (2019); Basit et al. (2020)", "RF / KNN+RF on URL & website features", "97.98% / 97.33% acc.", "URL/website only; no email or explanations"),
        ("Prasad & Chandra (2024)", "PhiUSIIL similarity index + incremental ML", "99.79% accuracy", "URL & page only; no email classification"),
        ("Abdelnabi et al. (2020); Lin et al. (2021)", "VisualPhishNet & Phishpedia brand match", "Zero-day brand ID", "Rendered page only; independent of email"),
        ("Meléndez et al. (2024); Alhuzali et al. (2025)", "BERT / RoBERTa email transformers", "99.08%–99.43% acc.", "Binary email text; no links or threat intel"),
        ("Uddin & Sarker (2024); Heiding et al. (2024)", "DistilBERT+LIME; LLM intent detection", "Intent / LIME explain", "Email text only; no unified URL/VT fusion"),
    ]
    tbl_shape = s6.shapes.add_table(len(rows), 4, Inches(0.65), Inches(1.50), Inches(12.03), Inches(4.15))
    tbl = tbl_shape.table
    col_widths = [Inches(2.9), Inches(3.2), Inches(2.2), Inches(3.73)]
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = w
    for ri, row_data in enumerate(rows):
        for ci, val in enumerate(row_data):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
            elif ri % 2 == 1:
                cell.fill.fore_color.rgb = LIGHT_BG
            else:
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = FONT_SANS
            r.font.size = Pt(11.5 if ri == 0 else 10.8)
            r.font.bold = (ri == 0 or ci == 0)
            r.font.color.rgb = WHITE if ri == 0 else DARK

    add_card(
        s6, 0.65, 5.82, 12.03, 1.05,
        "Research Gap Addressed (Integration Novelty):",
        "Prior works achieve high accuracy on separate URL or binary email benchmarks (not directly comparable due to differing datasets), "
        "yet rarely unify email text + embedded URLs + brand matching + live VirusTotal/Safe Browsing + LLM explanations behind one API.",
        border_color=PURPLE, fill_color=LIGHT_PURPLE, title_size=12, body_size=11.5, title_color=PURPLE,
    )

    # ------------------------------------------------------------------
    # SLIDE 7: Methodology — System Architecture (Template Slide 9)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7)
    add_header_and_footer(s7, 7)

    add_textbox(s7, 0.75, 0.78, 11.8, 0.55, "Methodology — Unified System Architecture", font_name=FONT_SERIF, size=25, bold=True, color=NAVY)
    s7.shapes.add_picture(str(ASSETS_DIR / "architecture_diagram.png"), Inches(0.65), Inches(1.42), width=Inches(12.03))

    # ------------------------------------------------------------------
    # SLIDE 8: Methodology — Datasets, Features & Fusion Rules
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8)
    add_header_and_footer(s8, 8)

    add_textbox(s8, 0.75, 0.78, 11.8, 0.55, "Experimental Setup & Feature Engineering", font_name=FONT_SERIF, size=25, bold=True, color=NAVY)

    add_card(
        s8, 0.65, 1.50, 5.85, 5.25,
        "Datasets & Evaluation Protocol",
        "• URL Set (900 total): 500 Phishing (300 PhiUSIIL + 200 PhishTank) & 400 Legitimate (300 PhiUSIIL + 100 hand-curated complex URLs).\n\n"
        "• Email Set (480 total): SpamAssassin 2003 corpus — 160 Easy Ham, 160 Spam, 160 Phishing (heuristically labeled via embedded-URL red flags).\n\n"
        "• Protocols: Stratified 80/20 hold-out split + Repeated Stratified 5-Fold CV (seeds 42, 43, 44 → 15 folds, mean ± SD).\n\n"
        "• Environment: scikit-learn 1.8.0 & XGBoost 3.4.1 on cloud Linux CPU; model-only inference median 10.6 ms (URL) and 6.1 ms (Email).",
        border_color=BLUE, fill_color=LIGHT_BG, title_size=14.5, body_size=12, title_color=NAVY,
    )

    add_card(
        s8, 6.83, 1.50, 5.85, 5.25,
        "Feature Groups & 6-Step Rule Fusion",
        "• URL Features (21 total): 13 lexical/WHOIS features active in benchmarks; 3 pHash features (17 logos, Hamming ≤ 10) & 5 page-content features held neutral offline.\n\n"
        "• Email Features: Cleaned text → 250 TF-IDF unigrams/bigrams + 4 keyword-density/word-count features.\n\n"
        "• Ordered Fusion Rules (Table 2):\n"
        "  1. Embedded URL has IP, shortener, or entropy ≥ 4.5 → Phishing (≥ 0.92)\n"
        "  2. Highest email class probability = Phishing → Phishing\n"
        "  3. Malware heuristic > Legit & Spam scores → Malware\n"
        "  4. Spam prob ≥ Legit prob → Spam (else Legitimate)\n"
        "  5. VirusTotal / Safe Browsing hit → Escalate to Phishing (1.0)",
        border_color=PURPLE, fill_color=LIGHT_PURPLE, title_size=14.5, body_size=11.5, title_color=PURPLE,
    )

    # ------------------------------------------------------------------
    # SLIDE 9: Graphs / Tables / Analysis (Template Slide 10)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9)
    add_header_and_footer(s9, 9)

    add_textbox(s9, 0.75, 0.78, 11.8, 0.55, "GRAPHS / TABLES / ANALYSIS", font_name=FONT_SERIF, size=24, bold=True, color=NAVY)
    s9.shapes.add_picture(str(ASSETS_DIR / "url_cv_ablation.png"), Inches(0.55), Inches(1.42), width=Inches(6.05))
    s9.shapes.add_picture(str(ASSETS_DIR / "email_cv_holdout.png"), Inches(6.73), Inches(1.42), width=Inches(6.05))

    # ------------------------------------------------------------------
    # SLIDE 10: Implementation & Deployment Interfaces (Template Slide 11)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10)
    add_header_and_footer(s10, 10)

    add_textbox(s10, 0.75, 0.78, 11.8, 0.55, "System Implementation & Live Interfaces", font_name=FONT_SERIF, size=25, bold=True, color=NAVY)

    # Real Chrome extension screenshot
    s10.shapes.add_picture(str(CHROME_IMG), Inches(0.65), Inches(1.55), width=Inches(7.15))
    add_textbox(
        s10, 0.65, 3.65, 7.15, 0.4,
        "Chrome Extension: Active-tab URL classification with real-time badge & explanation",
        font_name=FONT_SANS, size=10.5, italic=True, color=GRAY, align=PP_ALIGN.CENTER,
    )

    add_card(
        s10, 0.65, 4.15, 7.15, 2.65,
        "Component Implementation vs. Evaluation Status (Table 3)",
        "• Quantitatively Evaluated: 21-feature URL stack (900 URLs) and 3-class Email stack (480 emails).\n"
        "• Functionally Verified (Scripts Only): 17-logo pHash matcher, page-content lexicons, embedded-URL checks & fusion rules.\n"
        "• Built (Not Benchmarked End-to-End): VirusTotal/GSB live latency, Groq LLM faithfulness, Malware heuristic, and UI usability.",
        border_color=BLUE, fill_color=LIGHT_BG, title_size=13, body_size=11.3, title_color=NAVY,
    )

    add_card(
        s10, 8.05, 1.55, 4.65, 5.25,
        "Three Deployment Interfaces",
        "1. FastAPI Backend\n"
        "Unified REST endpoints for URL analysis, email parsing + link checks, and full threat-intel + LLM inspection.\n\n"
        "2. Chrome Extension (MV3)\n"
        "Auto-scans active browser tab with red/green badges (live VT/LLM toggled off on auto-check for speed).\n\n"
        "3. Streamlit Dashboard & Web App\n"
        "Interactive email scanning, batch monitoring, Brand Vault inspection, and plain-English Groq LLM verdicts.",
        border_color=PURPLE, fill_color=LIGHT_PURPLE, title_size=14, body_size=11.5, title_color=PURPLE,
    )

    # ------------------------------------------------------------------
    # SLIDE 11: Result & Discussion (Template Slide 12 — 4 Rounded Cards)
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11)
    add_header_and_footer(s11, 11)

    add_textbox(s11, 0.85, 2.70, 3.6, 1.6, "Result &\nDiscussion", font_name=FONT_SERIF, size=34, bold=True, color=NAVY)

    cards_s11 = [
        ("URL Classifier & Stacking:", "Stacked model reached 90.9±2.3% CV accuracy (F1 91.9%, ROC-AUC 0.944, FPR 10.9%). On 900 URLs, single Random Forest (92.6%) and XGBoost (92.4%) matched or beat stacking."),
        ("Feature Ablation & Artifacts:", "Dropping domain age cuts URL accuracy to 86.3%; dropping HTTPS cuts it to 83.9%; dropping both leaves 77.6% (FPR >2×). Because WHOIS was skipped on feeds and all legitimate samples used HTTPS, these partly reflect data artifacts."),
        ("Email Classifier Performance:", "Stacking achieved 83.0±2.9% CV accuracy and 82.8±3.1% macro-F1, beating Naive Bayes (69.3%) and LogReg (79.8%). Hold-out Legitimate F1 was 92.3% and Phishing recall 100%, but 13/32 Spam emails were predicted as Phishing."),
        ("Design Target vs. Integration Value:", "Both models fell below the initial 97–98% design target on small benchmarks. The primary value lies in unified multi-stage integration (API + link checks + threat intel + LLM) rather than raw single-model accuracy."),
    ]
    for idx, (ct, cb) in enumerate(cards_s11):
        add_card(s11, 4.75, 1.15 + idx * 1.46, 7.95, 1.32, ct, cb, border_color=CARD_BLUE, fill_color=WHITE, title_size=12.5, body_size=11.0, title_color=NAVY)

    # ------------------------------------------------------------------
    # SLIDE 12: Limitations & Future Work
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12)
    add_header_and_footer(s12, 12)

    add_textbox(s12, 0.75, 0.78, 11.8, 0.55, "Limitations & Future Work", font_name=FONT_SERIF, size=26, bold=True, color=NAVY)

    add_card(
        s12, 0.65, 1.50, 5.85, 5.25,
        "Threats to Validity & Current Limits",
        "• Small Sample Size: 900 URLs and 480 emails yield 2–4% fold standard deviations; no statistical significance tests run.\n\n"
        "• Confounded Splits: Random (not domain/time-grouped) splits allow near-duplicate URLs across folds; HTTPS/WHOIS correlate with source.\n\n"
        "• Constant Benchmark Signals: 8 visual (17-logo pHash) and page-content features were unmeasured offline.\n\n"
        "• Heuristic Labels & Privacy: 2003 SpamAssassin phishing labels are URL-heuristic; Malware is un-trained; sending mail to external APIs needs redaction; end-to-end latency & LLM faithfulness unmeasured.",
        border_color=RGBColor(200, 60, 60), fill_color=RGBColor(255, 248, 248), title_size=14, body_size=11.5, title_color=RGBColor(165, 35, 35),
    )

    add_card(
        s12, 6.83, 1.50, 5.85, 5.25,
        "Roadmap & Future Work",
        "• Full-Scale Domain-Grouped Training: Retrain on full PhiUSIIL + PhishTank and modern human-verified email datasets with domain-grouped & temporal splits.\n\n"
        "• Live Page Rendering: Fetch/render pages during evaluation so pHash (expanded beyond 17 logos) and content signals carry real values.\n\n"
        "• Trained Malware Class & Balancing: Replace keyword heuristic with labeled Malware training data and apply SMOTE if imbalanced.\n\n"
        "• Explainability & System Studies: Add SHAP feature attributions to LLM evidence, benchmark live VT/GSB/Groq latency, and conduct user studies.",
        border_color=RGBColor(5, 150, 105), fill_color=RGBColor(244, 253, 249), title_size=14, body_size=11.5, title_color=RGBColor(6, 95, 70),
    )

    # ------------------------------------------------------------------
    # SLIDE 13: Conclusion
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13)
    add_header_and_footer(s13, 13)

    add_textbox(s13, 0.85, 0.85, 11.6, 0.65, "Conclusion", font_name=FONT_SERIF, size=28, bold=True, color=NAVY)
    tb_conc = add_textbox(s13, 0.85, 1.75, 11.6, 5.0)
    add_bullets(
        tb_conc.text_frame,
        [
            ("Unified Implementation:", "Delivered an integrated phishing-URL and email-spam detection pipeline through a single FastAPI backend, Chrome extension, Streamlit dashboard, and web app."),
            ("Verified Signals & Transparency:", "Cross-validation confirms predictive signal in both classifiers (90.9% URL, 83.0% 3-class email), while ablations expose reliance on HTTPS/domain-age collection artifacts."),
            ("Cross-Checked & Explainable Verdicts:", "Embedded email URLs are screened automatically, hits from VirusTotal and Google Safe Browsing escalate confidence, and a Groq LLM summarizes evidence in plain English."),
            ("Clear Validation Path:", "Full multi-signal validation requires domain/time-grouped large benchmarks, live page rendering, a trained Malware class, SHAP attribution, and end-to-end usability/latency testing."),
        ],
        font_name=FONT_SERIF, size=15.5, space_after=15,
    )

    # ------------------------------------------------------------------
    # SLIDE 14: REFERENCES (Template Slide 13)
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    set_slide_bg(s14)
    add_header_and_footer(s14, 14)

    add_textbox(s14, 0.85, 0.82, 11.6, 0.6, "R E F E R E N C E S", font_name=FONT_SERIF, size=24, bold=True, color=SLATE)
    refs = [
        "[1] Khonji, M., Iraqi, Y., & Jones, A. (2013). Phishing detection: A literature survey. IEEE Communications Surveys & Tutorials, 15(4), 2091–2121.",
        "[2] Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32.",
        "[3] Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining, pp. 785–794.",
        "[4] Prasad, A., & Chandra, S. (2024). PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning. Computers & Security, 136, Article 103545.",
        "[5] Meléndez, R., Ptaszynski, M., & Masui, F. (2024). Comparative investigation of traditional machine learning models and transformer models for phishing email detection. Electronics, 13(24), Article 4877.",
        "[6] Abdelnabi, S., Krombholz, K., & Fritz, M. (2020). VisualPhishNet: Zero-day phishing website detection by visual similarity. Proc. ACM SIGSAC Conf. on Computer and Communications Security (CCS).",
        "[7] Zauner, C. (2010). Implementation and benchmarking of perceptual image hash functions. Master's thesis, Upper Austria University of Applied Sciences.",
    ]
    tb_ref = add_textbox(s14, 0.85, 1.58, 11.6, 5.2)
    tf_r = tb_ref.text_frame
    for i, ref in enumerate(refs):
        p = tf_r.paragraphs[0] if i == 0 else tf_r.add_paragraph()
        p.space_after = Pt(10)
        p.line_spacing = 1.18
        r = p.add_run()
        r.text = ref
        r.font.name = FONT_SERIF
        r.font.size = Pt(13)
        r.font.color.rgb = DARK

    # ------------------------------------------------------------------
    # SLIDE 15: Social Media (Bonus Mark) & Thank You (Template Slide 14)
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    set_slide_bg(s15)
    add_header_and_footer(s15, 15)

    add_textbox(s15, 0.85, 0.85, 11.6, 0.7, "Social Media & Thank You", font_name=FONT_SERIF, size=28, color=PURPLE)

    add_card(
        s15, 0.85, 1.85, 6.8, 3.85,
        "Share your Post (Conference Bonus Mark : 05)",
        "Attending ICMAiSEM 2026 on LinkedIn:\n"
        "• Tag: ECLearnix Edtech Private Limited\n"
        "• Hashtags: #ECLearnix #conference\n"
        "• Follow the official LinkedIn page & like the conference post\n\n"
        "[Attach LinkedIn Post Screenshot Here Before Presentation]",
        border_color=PURPLE, fill_color=LIGHT_PURPLE, title_size=15, body_size=13, title_color=PURPLE,
    )

    add_card(
        s15, 7.95, 1.85, 4.55, 3.85,
        "Thank You! Questions?",
        "Unified Phishing and Email Spam Detection System Using Machine Learning\n\n"
        "Corresponding Author:\n"
        "Sumanth Mohan\n"
        "sumanthmohan877@gmail.com\n\n"
        "Dept. of CSE, Malnad College of Engineering, Hassan, Karnataka, India",
        border_color=NAVY, fill_color=LIGHT_BG, title_size=16, body_size=12, title_color=NAVY,
    )

    add_textbox(s15, 7.3, 6.05, 5.2, 0.65, "Bonus Mark : 05", font_name=FONT_SERIF, size=26, color=PURPLE, align=PP_ALIGN.RIGHT)

    prs.save(OUT_PPT)
    print(f"Saved presentation: {OUT_PPT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
