from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT_PATH = Path(r"d:\Spam and Threat Detection\UNIFIED_PHISHING_AND_EMAIL_SPAM_DETECTION_ABSTRACT.docx")


def add_run(p, text, *, size=11, bold=False, italic=False, superscript=False, color=RGBColor(0, 0, 0)):
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.superscript = superscript
    run.font.color.rgb = color
    return run


def main():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(10)
    add_run(
        p_title,
        "Unified Phishing and Email Spam Detection System Using Machine Learning",
        size=15,
        bold=True,
    )

    # Authors
    authors = [
        ("Ritish Sharma", "1"),
        ("Sumanth Mohan", "2"),
        ("Tejaswi B N", "3"),
        ("Jeevan Y R", "4"),
        ("Mr. Keerthi K. S.", "5"),
    ]
    p_authors = doc.add_paragraph()
    p_authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_authors.paragraph_format.space_before = Pt(0)
    p_authors.paragraph_format.space_after = Pt(8)
    for idx, (name, sup) in enumerate(authors):
        if idx > 0:
            add_run(p_authors, ", ", size=11)
        add_run(p_authors, name, size=11, bold=True)
        add_run(p_authors, sup, size=11, bold=True, superscript=True)

    # Affiliations
    affiliations = [
        ("1", "UG Scholar, Dept. of CSE, Malnad College of Engineering, Hassan, Karnataka, India"),
        ("2", "UG Scholar, Dept. of CSE, Malnad College of Engineering, Hassan, Karnataka, India"),
        ("3", "UG Scholar, Dept. of CSE, Malnad College of Engineering, Hassan, Karnataka, India"),
        ("4", "UG Scholar, Dept. of CSE, Malnad College of Engineering, Hassan, Karnataka, India"),
        ("5", "Assistant Professor (Project Guide), Dept. of CSE, Malnad College of Engineering, Hassan, Karnataka, India"),
    ]
    for idx, (sup, text) in enumerate(affiliations):
        p_aff = doc.add_paragraph()
        p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_aff.paragraph_format.space_before = Pt(0)
        p_aff.paragraph_format.space_after = Pt(2 if idx < len(affiliations) - 1 else 6)
        p_aff.paragraph_format.line_spacing = 1.15
        add_run(p_aff, sup, size=10, italic=True, superscript=True)
        add_run(p_aff, " " + text, size=10, italic=True)

    # Emails
    emails = [
        ("1", "sharmaritish144@gmail.com"),
        ("2", "sumanthmohan877@gmail.com"),
        ("3", "tejaswibn.992005@gmail.com"),
        ("4", "jeevanyryr@gmail.com"),
        ("5", "keerthi.k.s@gmail.com"),
    ]
    p_email = doc.add_paragraph()
    p_email.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_email.paragraph_format.space_before = Pt(0)
    p_email.paragraph_format.space_after = Pt(14)
    for idx, (sup, email) in enumerate(emails):
        if idx > 0:
            add_run(p_email, ", ", size=10, italic=True)
        add_run(p_email, sup, size=10, italic=True, superscript=True)
        add_run(p_email, email, size=10, italic=True)

    # ABSTRACT heading
    p_abs_head = doc.add_paragraph()
    p_abs_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs_head.paragraph_format.space_before = Pt(4)
    p_abs_head.paragraph_format.space_after = Pt(6)
    add_run(p_abs_head, "ABSTRACT", size=12, bold=True)

    # Abstract body
    abstract_text = (
        "Phishing websites and spam emails remain persistent cybersecurity threats because modern campaigns "
        "combine deceptive links, social engineering, and brand impersonation, while conventional detectors "
        "process URLs and emails in isolation. In this work, a unified, explainable machine learning system "
        "is developed and evaluated to analyze both threats behind a single FastAPI interface, accessible "
        "through a Chrome extension, a Streamlit dashboard, and a web application. The URL classifier "
        "integrates 21 structural, perceptual-hash visual similarity (17-logo library), and page-content "
        "features in a stacked XGBoost and Random Forest ensemble, while the email classifier combines "
        "TF-IDF and keyword-density features in a stacked Multinomial Naive Bayes and XGBoost ensemble "
        "across Legitimate, Spam, and Phishing classes (with a heuristic Malware rule). Embedded email "
        "links are automatically screened, verdicts are cross-checked against VirusTotal and Google Safe "
        "Browsing via rule-based fusion, and a Groq-hosted large language model generates plain-English "
        "explanations and recommended actions. Evaluated via repeated 5-fold cross-validation, the URL "
        "stack achieves 90.9% accuracy (91.9% F1-score, 0.944 ROC-AUC) on 900 URLs—where single XGBoost "
        "and Random Forest models perform comparably and ablation highlights reliance on HTTPS use and "
        "domain age—while the email stack reaches 83.0% accuracy (82.8% macro-F1) on 480 emails. Future "
        "work will address larger domain-grouped datasets, live page rendering for visual and content "
        "evaluation, trained malware classification, and end-to-end latency and usability testing."
    )
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_before = Pt(0)
    p_abs.paragraph_format.space_after = Pt(8)
    p_abs.paragraph_format.line_spacing = 1.15
    add_run(p_abs, abstract_text, size=11)

    # Keywords
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(0)
    p_kw.paragraph_format.space_after = Pt(0)
    add_run(p_kw, "Keywords—", size=11, bold=True, italic=True)
    add_run(
        p_kw,
        "Phishing detection, email spam classification, machine learning, natural language processing, "
        "explainable AI, XGBoost, threat intelligence, cybersecurity",
        size=11,
        italic=True,
    )

    doc.save(OUT_PATH)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    main()
