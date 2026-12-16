from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

OUT_DIR = Path(r"d:\Spam and Threat Detection\scratch\ppt_assets")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_architecture_diagram():
    fig, ax = plt.subplots(figsize=(11.5, 5.6), dpi=240)
    ax.set_xlim(0, 100)
    ax.set_ylim(-2.2, 56)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#F5F7FA", ec="#334155", lw=1.5, title_color="#0F172A", fs_t=9.5, fs_b=8.0):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.6,rounding_size=1.2",
            facecolor=fc, edgecolor=ec, linewidth=lw,
        )
        ax.add_patch(rect)
        if body:
            ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="top", fontsize=fs_t, fontweight="bold", color=title_color)
            ax.text(x + w / 2, y + h / 2 - 1.3, body, ha="center", va="center", fontsize=fs_b, color="#1E293B", linespacing=1.3)
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs_t, fontweight="bold", color=title_color)

    def arrow(x1, y1, x2, y2, ls="-", color="#334155"):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5, linestyle=ls, mutation_scale=13),
        )

    # Top inputs
    box(6, 47.5, 34, 6.2, "Browser Input", "Active-tab URL (Chrome Extension)", fc="#EEF2FF", ec="#4F46E5", title_color="#3730A3")
    box(60, 47.5, 34, 6.2, "Email Input", "Dashboard / Web App / FastAPI", fc="#EEF2FF", ec="#4F46E5", title_color="#3730A3")

    # Module 1 & Module 2
    box(
        4, 28.5, 38, 15.2,
        "Module 1: URL / Phishing Classifier",
        "• 13 URL structural features (incl. WHOIS age)\n"
        "• 3 pHash brand features (17 logos, Hamming ≤ 10)\n"
        "• 5 page-content lexicon & TF-IDF features\n"
        "Stack: XGBoost + Random Forest → RF meta-learner\n"
        "Output: P(phishing), Safe / Phishing",
        fc="#F8FAFC", ec="#0284C7", title_color="#0369A1", fs_b=7.7,
    )
    box(
        58, 28.5, 38, 15.2,
        "Module 2: Email Classifier",
        "• TF-IDF (250 unigrams & bigrams)\n"
        "• 4 keyword-density & word-count features\n"
        "Stack: Multinomial Naive Bayes + XGBoost → RF meta\n"
        "Classes: Legitimate / Spam / Phishing\n"
        "(Malware verdict via keyword heuristic)",
        fc="#F8FAFC", ec="#7C3AED", title_color="#6D28D9", fs_b=7.7,
    )

    # Embedded URL check between Module 2 and Module 1 / Threat Intel
    box(
        44.2, 31.5, 11.6, 9.2,
        "Embedded URLs",
        "IP host,\nshortener,\nentropy ≥ 4.5",
        fc="#FFF7ED", ec="#EA580C", title_color="#C2410C", fs_t=8.5, fs_b=7.4,
    )

    # Threat intel box
    box(
        4, 15.5, 42, 8.8,
        "Threat-Intelligence Cross-Check",
        "VirusTotal v3 + Google Safe Browsing API\nHit escalates verdict to Phishing (confidence 1.0)",
        fc="#FEF2F2", ec="#DC2626", title_color="#991B1B", fs_b=8.0,
    )

    # Fusion rules
    box(
        18, 4.5, 64, 8.2,
        "Rule-Based Fusion Layer (6 Ordered Rules)",
        "Combines embedded-URL red flags + email class probabilities + threat-intel hits\n"
        "Verdict: Legitimate / Spam / Phishing / Malware (or Safe / Phishing)  •  Action: safe / review / block",
        fc="#ECFDF5", ec="#059669", title_color="#065F46", fs_b=8.0,
    )

    # Explanation layer
    box(
        22, -0.2, 56, 3.6,
        "Explanation Layer (Groq-Hosted LLM): Plain-English Reason + Recommended Action",
        "",
        fc="#F3E8FF", ec="#7030A0", title_color="#581C87", fs_t=8.6,
    )

    # Arrows
    arrow(23, 47.5, 23, 44.3)
    arrow(77, 47.5, 77, 44.3)
    arrow(58, 36.1, 56.2, 36.1)
    arrow(44.2, 36.1, 42.4, 36.1, ls="--", color="#EA580C")
    arrow(23, 28.5, 23, 24.9)
    arrow(50, 31.5, 34, 24.9, ls="--", color="#EA580C")
    arrow(25, 15.5, 34, 13.1)
    arrow(77, 28.5, 68, 13.1)
    arrow(50, 4.5, 50, 3.6)

    plt.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "architecture_diagram.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_url_chart():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.2, 5.2), dpi=240, gridspec_kw={"height_ratios": [1.15, 1]})
    fig.patch.set_facecolor("white")

    # Top: URL CV comparison (Table 7)
    models = ["Random Forest", "XGBoost", "Stacking\n(System)", "Logistic\nRegression"]
    acc = [92.6, 92.4, 90.9, 86.6]
    f1 = [93.4, 93.2, 91.9, 88.0]
    x = np.arange(len(models))
    w = 0.34

    b1 = ax1.bar(x - w / 2, acc, w, label="Accuracy (%)", color="#0070C0")
    b2 = ax1.bar(x + w / 2, f1, w, label="F1-Score (%)", color="#7030A0")
    ax1.set_ylim(75, 104)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=8.5)
    ax1.set_ylabel("Score (%)", fontsize=8.5)
    ax1.set_title("URL Classifier: Repeated 5-Fold CV (900 URLs, 15 folds)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax1.legend(loc="upper right", ncol=2, fontsize=8, frameon=True)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.1f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    # Bottom: Ablation (Table 8)
    abl_labels = ["All 21\nFeatures", "No Domain\nAge", "No HTTPS\nUse", "Neither\n(Structure Only)"]
    abl_acc = [90.9, 86.3, 83.9, 77.6]
    abl_fpr = [10.9, 22.6, 25.9, 23.3]
    x2 = np.arange(len(abl_labels))

    b3 = ax2.bar(x2 - w / 2, abl_acc, w, label="Accuracy (%)", color="#059669")
    b4 = ax2.bar(x2 + w / 2, abl_fpr, w, label="False Positive Rate (%)", color="#DC2626")
    ax2.set_ylim(0, 118)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(abl_labels, fontsize=8.5)
    ax2.set_ylabel("Rate (%)", fontsize=8.5)
    ax2.set_title("URL Feature Ablation (Stacked Model, 15 folds)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax2.legend(loc="upper right", ncol=2, fontsize=8, frameon=True)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in list(b3) + list(b4):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    plt.tight_layout(pad=1.0)
    fig.savefig(OUT_DIR / "url_cv_ablation.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_email_chart():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.2, 5.2), dpi=240, gridspec_kw={"height_ratios": [1, 1.05]})
    fig.patch.set_facecolor("white")

    # Top: Email CV comparison (Table 10)
    models = ["Stacking\n(System)", "TF-IDF +\nLogReg", "TF-IDF +\nNaive Bayes"]
    acc = [83.0, 79.8, 69.3]
    mf1 = [82.8, 79.5, 68.3]
    x = np.arange(len(models))
    w = 0.32

    b1 = ax1.bar(x - w / 2, acc, w, label="Accuracy (%)", color="#0070C0")
    b2 = ax1.bar(x + w / 2, mf1, w, label="Macro-F1 (%)", color="#7030A0")
    ax1.set_ylim(55, 95)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=8.5)
    ax1.set_ylabel("Score (%)", fontsize=8.5)
    ax1.set_title("Email Classifier: Repeated 5-Fold CV (480 Emails, 3 Classes)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax1.legend(loc="upper right", fontsize=8, frameon=True)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.7, f"{h:.1f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    # Bottom: Hold-out per-class metrics (Table 9)
    classes = ["Legitimate", "Spam", "Phishing"]
    prec = [90.9, 94.1, 69.6]
    rec = [93.8, 50.0, 100.0]
    f1 = [92.3, 65.3, 82.1]
    x2 = np.arange(len(classes))
    w3 = 0.24

    b3 = ax2.bar(x2 - w3, prec, w3, label="Precision (%)", color="#0284C7")
    b4 = ax2.bar(x2, rec, w3, label="Recall (%)", color="#EA580C")
    b5 = ax2.bar(x2 + w3, f1, w3, label="F1-Score (%)", color="#059669")
    ax2.set_ylim(0, 124)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(classes, fontsize=8.5)
    ax2.set_ylabel("Score (%)", fontsize=8.5)
    ax2.set_title("Email Hold-out Per-Class Breakdown (96 Messages)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax2.legend(loc="upper center", fontsize=7.8, ncol=3, frameon=True)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in list(b3) + list(b4) + list(b5):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.4, f"{h:.1f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    plt.tight_layout(pad=1.0)
    fig.savefig(OUT_DIR / "email_cv_holdout.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    make_architecture_diagram()
    make_url_chart()
    make_email_chart()
    print("Generated all PPT charts successfully.")
