"""
Create a friendly one-page PDF progress report for each student, written for
PARENTS and TUTORS (no statistics jargon).

Run:  python src/parent_reports.py                  # every student
      python src/parent_reports.py --student S001   # just one
      python src/parent_reports.py --data data/my_real_sessions.csv

Output: outputs/parent_reports/<student_id>_report.pdf
Privacy: reports for real children should be shared only with their own
parent/guardian. The folder is git-ignored so it never reaches GitHub.
"""
import argparse
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "parent_reports"
NAVY, TEAL, ORANGE, GREY = "#1F3A5F", "#2A9D8F", "#E76F51", "#8D99AE"


def prepare(df):
    df = df.copy()
    df["improvement"] = df.post_quiz_score - df.pre_quiz_score
    df["self_catch_rate"] = np.where(df.mistakes_made > 0,
                                     df.mistakes_self_identified / df.mistakes_made.replace(0, np.nan), np.nan)
    return df


def summarise(d):
    return dict(
        sessions=len(d),
        engagement=d.engagement_score.mean(),
        improvement=d.improvement.mean(),
        questions=d.questions_asked.mean(),
        practice=d.practice_minutes.mean(),
        confidence=d.confidence_before.mean(),
        catch=d.self_catch_rate.mean(),
    )


def insights(d, me, cls):
    """Turn numbers into plain-English observations and suggestions."""
    good, grow = [], []

    if me["improvement"] >= cls["improvement"] + 1:
        good.append(f"Learns well in sessions: scores rise by about {me['improvement']:.0f} points per session, above the group average.")
    elif me["improvement"] < cls["improvement"] - 1:
        grow.append("Score gains per session are a little below the group average. This is a signal to adjust how we teach, not a judgement of ability.")

    # Does this child respond to chunking?
    ch = d[d.explanation_style == "chunked"].improvement
    wh = d[d.explanation_style == "whole"].improvement
    if len(ch) >= 2 and len(wh) >= 2:
        diff = ch.mean() - wh.mean()
        if diff >= 3:
            good.append(f"Does noticeably better when ideas are broken into small steps (+{diff:.0f} points). We will keep teaching new topics this way.")

    if me["questions"] < cls["questions"] - 0.8:
        grow.append("Asks fewer questions than most. At home, try 'what part felt confusing?' rather than 'did you understand?'; it makes asking feel safe.")
    elif me["questions"] > cls["questions"] + 0.8:
        good.append("Asks plenty of questions, a strong sign of active engagement.")

    if me["practice"] < cls["practice"] - 5:
        grow.append(f"Practice time ({me['practice']:.0f} min) is below average. Short, regular practice (15-20 minutes most days) works better than long, rare sessions.")
    elif me["practice"] > cls["practice"] + 5:
        good.append("Puts in strong practice time, and it shows in the results.")

    if not np.isnan(me["catch"]) and me["catch"] < 0.5:
        grow.append("Often misses their own mistakes. Ask them to 'check one answer like a teacher' before showing it to you.")
    elif not np.isnan(me["catch"]) and me["catch"] >= 0.7:
        good.append("Good at spotting their own mistakes, which is a skill that boosts confidence and independence.")

    if me["confidence"] < 2.6:
        grow.append("Confidence is on the lower side. Celebrate effort and small wins, and let them try before you help.")
    if len(d) >= 4:
        first, last = d.sort_values("session_no").engagement_score.iloc[:3].mean(), d.sort_values("session_no").engagement_score.iloc[-3:].mean()
        if last - first >= 0.7:
            good.append("Engagement has been rising over recent sessions.")
        elif first - last >= 0.7:
            grow.append("Engagement has dipped recently. Worth a chat about what feels hard or boring right now.")

    if not good:
        good.append("Attends regularly and is building a base to grow from.")
    if not grow:
        grow.append("No major concerns. Keep up the current routine.")
    return good[:4], grow[:4]


def fig_to_image(fig, w_cm, h_cm):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=170)
    plt.close(fig)
    buf.seek(0)
    return Image(buf, width=w_cm * cm, height=h_cm * cm)


def progress_chart(d):
    d = d.sort_values("session_no")
    fig, ax = plt.subplots(figsize=(6.2, 3))
    ax.plot(d.session_no, d.pre_quiz_score, marker="o", color=GREY, label="Before session")
    ax.plot(d.session_no, d.post_quiz_score, marker="o", color=TEAL, lw=2.2, label="After session")
    ax.fill_between(d.session_no, d.pre_quiz_score, d.post_quiz_score, color=TEAL, alpha=.12)
    ax.set_xlabel("Session"); ax.set_ylabel("Quiz score (0-100)")
    ax.set_title("Quiz scores across sessions", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xticks(d.session_no)
    ax.legend(frameon=False, loc="lower right")
    return fig_to_image(fig, 15.5, 7.4)


def compare_chart(me, cls):
    labels = ["Engagement\n(of 10)", "Questions\nper session", "Practice\n(min / 5)", "Self-spotted\nmistakes (of 10)"]
    mine = [me["engagement"], me["questions"], me["practice"] / 5, (me["catch"] if not np.isnan(me["catch"]) else 0) * 10]
    grp = [cls["engagement"], cls["questions"], cls["practice"] / 5, cls["catch"] * 10]
    x = np.arange(len(labels)); w = .36
    fig, ax = plt.subplots(figsize=(6.2, 3))
    ax.bar(x - w / 2, mine, w, color=TEAL, label="This student")
    ax.bar(x + w / 2, grp, w, color=GREY, label="Group average")
    ax.set_xticks(x, labels, fontsize=8)
    ax.set_title("How learning habits compare", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, max(max(mine), max(grp)) * 1.3)
    ax.legend(frameon=False, loc="upper right", ncol=2)
    return fig_to_image(fig, 15.5, 7.4)


def build_pdf(sid, df, cls, out_dir):
    d = df[df.student_id == sid]
    me = summarise(d)
    good, grow = insights(d, me, cls)
    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], textColor=colors.HexColor(NAVY), fontSize=22, alignment=0, spaceAfter=2)
    sub = ParagraphStyle("s", parent=ss["Normal"], textColor=colors.HexColor(GREY), fontSize=10)
    h = ParagraphStyle("h", parent=ss["Heading2"], textColor=colors.HexColor(NAVY), spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("b", parent=ss["Normal"], fontSize=10.5, leading=14)
    small = ParagraphStyle("sm", parent=ss["Normal"], fontSize=8, textColor=colors.HexColor(GREY), leading=10)

    story = [Paragraph("Learning Progress Report", title),
             Paragraph(f"Student: <b>{sid}</b> &nbsp;|&nbsp; Sessions analysed: <b>{me['sessions']}</b>", sub), Spacer(1, 8)]

    def card(label, value, note):
        l8 = ParagraphStyle("l8", parent=body, fontSize=8, leading=11, textColor=colors.HexColor(GREY))
        v17 = ParagraphStyle("v17", parent=body, fontSize=17, leading=23, textColor=colors.HexColor(NAVY))
        return [Paragraph(label, l8), Paragraph(f"<b>{value}</b>", v17), Paragraph(note, l8)]

    cards = Table([[
        card("AVG. IMPROVEMENT", f"+{me['improvement']:.1f} pts", f"group: +{cls['improvement']:.1f}"),
        card("ENGAGEMENT", f"{me['engagement']:.1f} / 10", f"group: {cls['engagement']:.1f}"),
        card("QUESTIONS / SESSION", f"{me['questions']:.1f}", f"group: {cls['questions']:.1f}"),
        card("PRACTICE", f"{me['practice']:.0f} min", f"group: {cls['practice']:.0f} min"),
    ]], colWidths=[4.3 * cm] * 4)
    cards.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .5, colors.HexColor("#D9E2EC")),
                               ("INNERGRID", (0, 0), (-1, -1), .5, colors.HexColor("#D9E2EC")),
                               ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F8FB")),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story += [cards, Spacer(1, 6), progress_chart(d), compare_chart(me, cls)]

    story.append(Paragraph("What is going well", h))
    story += [Paragraph(g, body, bulletText="+") for g in good]
    story.append(Paragraph("Where we can help more", h))
    story += [Paragraph(g, body, bulletText="-") for g in grow]
    story += [Spacer(1, 12), Paragraph(
        "These observations describe patterns in tutoring sessions and are meant to guide support, "
        "not to label a child. Scores vary from day to day, and a handful of sessions is a small sample.", small)]

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{sid}_report.pdf"
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                      topMargin=1.5 * cm, bottomMargin=1.2 * cm, title=f"Learning report {sid}").build(story)
    return path


def main(data, student):
    df = prepare(pd.read_csv(data))
    cls = summarise(df)
    ids = [student] if student else sorted(df.student_id.unique())
    for sid in ids:
        if sid not in set(df.student_id):
            raise SystemExit(f"No student '{sid}' in the data.")
        build_pdf(sid, df, cls, OUT)
    print(f"Created {len(ids)} report(s) in {OUT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "sample_sessions.csv"))
    ap.add_argument("--student", default=None)
    a = ap.parse_args()
    main(a.data, a.student)
