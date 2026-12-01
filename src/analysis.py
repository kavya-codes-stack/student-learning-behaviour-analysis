"""
Student Learning Behaviour Analysis - hypothesis testing + charts.

Run:  python src/analysis.py
      python src/analysis.py --data data/my_real_sessions.csv

Creates:
  outputs/figures/*.png       charts for each hypothesis
  outputs/results_summary.csv one row per hypothesis (stats + plain-English verdict)
  outputs/findings.md         readable summary you can paste into the README / send on
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
FIG = OUT / "figures"

NAVY, TEAL, ORANGE, GREY = "#1F3A5F", "#2A9D8F", "#E76F51", "#8D99AE"
plt.rcParams.update({
    "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 130,
})

REQUIRED = [
    "student_id", "session_no", "topic_difficulty", "explanation_style",
    "feedback_type", "confidence_before", "questions_asked", "practice_minutes",
    "mistakes_made", "mistakes_self_identified", "pre_quiz_score",
    "post_quiz_score", "engagement_score",
]


# ---------------------------------------------------------------- helpers
def load_data(path):
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"Your CSV is missing these columns: {missing}")
    df = df.dropna(subset=REQUIRED).copy()
    df["improvement"] = df["post_quiz_score"] - df["pre_quiz_score"]
    df["self_catch_rate"] = np.where(
        df["mistakes_made"] > 0,
        df["mistakes_self_identified"] / df["mistakes_made"].replace(0, np.nan),
        np.nan,
    )
    return df


def cohens_d(a, b):
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return (a.mean() - b.mean()) / pooled


def strength(r):
    r = abs(r)
    return "very weak" if r < .1 else "weak" if r < .3 else "moderate" if r < .5 else "strong"


def effect_label(d):
    d = abs(d)
    return "small" if d < .5 else "medium" if d < .8 else "large"


def p_text(p):
    return "p < 0.001" if p < .001 else f"p = {p:.3f}"


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- hypotheses
def h1_chunking(df):
    a = df.loc[df.explanation_style == "chunked", "improvement"]
    b = df.loc[df.explanation_style == "whole", "improvement"]
    t, p = stats.ttest_ind(a, b, equal_var=False)
    d = cohens_d(a, b)

    fig, ax = plt.subplots(figsize=(6, 4.2))
    means = [a.mean(), b.mean()]
    sems = [stats.sem(a), stats.sem(b)]
    ax.bar(["Broken into\nsmaller steps", "Explained\nall at once"], means,
           yerr=sems, capsize=6, color=[TEAL, GREY])
    for i, m in enumerate(means):
        ax.text(i, m + 0.6, f"{m:.1f}", ha="center", fontweight="bold")
    ax.set_ylabel("Average score improvement (points)")
    ax.set_title("H1: Does chunking improve understanding?")
    save(fig, "h1_chunking.png")

    sig = p < .05 and a.mean() > b.mean()
    return dict(
        id="H1", hypothesis="Breaking a concept into smaller explanations improves comprehension",
        test="Welch t-test on score improvement", statistic=round(t, 2), p_value=p,
        effect=f"Cohen's d = {d:.2f} ({effect_label(d)})",
        verdict="Supported" if sig else "Not supported",
        plain=(f"Sessions explained in smaller steps gained {a.mean():.1f} points on average vs "
               f"{b.mean():.1f} for all-at-once explanations (a {a.mean()-b.mean():+.1f} point difference, "
               f"{p_text(p)}, {effect_label(d)} effect)."),
        tip="Where a topic is hard, split it into 2-4 short steps and check understanding after each one.",
    )


def h2_confidence_questions(df):
    r, p = stats.spearmanr(df.confidence_before, df.questions_asked)
    fig, ax = plt.subplots(figsize=(6, 4.2))
    jitter = np.random.default_rng(1).normal(0, .04, len(df))
    ax.scatter(df.confidence_before + jitter, df.questions_asked, alpha=.45, color=NAVY, s=22)
    m, c = np.polyfit(df.confidence_before, df.questions_asked, 1)
    xs = np.linspace(df.confidence_before.min(), df.confidence_before.max(), 50)
    ax.plot(xs, m * xs + c, color=ORANGE, lw=2.5, label="Trend")
    ax.set_xlabel("Confidence before session (1 = low, 5 = high)")
    ax.set_ylabel("Questions asked")
    ax.set_title("H2: Confidence and asking questions")
    ax.legend(frameon=False)
    save(fig, "h2_confidence_questions.png")

    return dict(
        id="H2", hypothesis="More confident students ask more questions",
        test="Spearman rank correlation", statistic=round(r, 2), p_value=p,
        effect=f"rho = {r:.2f} ({strength(r)})",
        verdict="Supported" if (p < .05 and r > 0) else "Not supported",
        plain=(f"Confidence and number of questions asked show a {strength(r)} "
               f"{'positive' if r > 0 else 'negative'} link (rho = {r:.2f}, {p_text(p)}). "
               "Low-confidence students tend to stay quiet, so they may need questions invited gently."),
        tip="Invite questions in low-pressure ways (written, 'what would you ask a friend?') for quieter students.",
    )


def h3_practice(df):
    r, p = stats.pearsonr(df.practice_minutes, df.post_quiz_score)
    # controlling for starting level: partial effect via regression of improvement
    r2, p2 = stats.pearsonr(df.practice_minutes, df.improvement)
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.scatter(df.practice_minutes, df.improvement, alpha=.45, color=NAVY, s=22)
    m, c = np.polyfit(df.practice_minutes, df.improvement, 1)
    xs = np.linspace(df.practice_minutes.min(), df.practice_minutes.max(), 50)
    ax.plot(xs, m * xs + c, color=ORANGE, lw=2.5)
    ax.set_xlabel("Practice time in session (minutes)")
    ax.set_ylabel("Score improvement (points)")
    ax.set_title("H3: Practice and performance")
    save(fig, "h3_practice.png")

    bins = pd.cut(df.practice_minutes, [0, 20, 30, 40, 100], labels=["<20", "20-30", "30-40", "40+"])
    by_bin = df.groupby(bins, observed=True).improvement.mean()
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.bar(by_bin.index.astype(str), by_bin.values, color=TEAL)
    for i, v in enumerate(by_bin.values):
        ax.text(i, v + .4, f"{v:.1f}", ha="center", fontweight="bold")
    ax.set_xlabel("Practice minutes")
    ax.set_ylabel("Average improvement (points)")
    ax.set_title("H3: Improvement by practice band")
    save(fig, "h3_practice_bands.png")

    return dict(
        id="H3", hypothesis="More practice is associated with higher performance",
        test="Pearson correlation (practice minutes vs improvement)", statistic=round(r2, 2), p_value=p2,
        effect=f"r = {r2:.2f} ({strength(r2)}); r with final score = {r:.2f}",
        verdict="Supported" if (p2 < .05 and r2 > 0) else "Not supported",
        plain=(f"More practice time goes with bigger score gains (r = {r2:.2f}, {p_text(p2)}, {strength(r2)}). "
               f"Each extra 10 minutes is linked to about {m*10:+.1f} points of improvement. "
               "Association is not proof of cause: the students who practise more may also be more motivated."),
        tip="Short, regular practice beats one long block; aim for steady practice rather than cramming.",
    )


def h4_feedback(df):
    d2 = df.dropna(subset=["self_catch_rate"])
    a = d2.loc[d2.feedback_type == "immediate", "self_catch_rate"]
    b = d2.loc[d2.feedback_type == "delayed", "self_catch_rate"]
    u, p = stats.mannwhitneyu(a, b, alternative="greater")
    d = cohens_d(a, b)
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.bar(["Immediate\nfeedback", "Delayed\nfeedback"], [a.mean() * 100, b.mean() * 100],
           color=[TEAL, GREY])
    for i, v in enumerate([a.mean() * 100, b.mean() * 100]):
        ax.text(i, v + 1, f"{v:.0f}%", ha="center", fontweight="bold")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Mistakes the student spotted themselves (%)")
    ax.set_title("H4: Does immediate feedback help?")
    save(fig, "h4_feedback.png")

    return dict(
        id="H4", hypothesis="Immediate feedback helps students identify their mistakes",
        test="Mann-Whitney U (one-sided) on % of mistakes self-identified", statistic=round(u, 1), p_value=p,
        effect=f"Cohen's d = {d:.2f} ({effect_label(d)})",
        verdict="Supported" if (p < .05 and a.mean() > b.mean()) else "Not supported",
        plain=(f"With immediate feedback students spotted {a.mean()*100:.0f}% of their own mistakes vs "
               f"{b.mean()*100:.0f}% with delayed feedback ({p_text(p)}, {effect_label(d)} effect)."),
        tip="Correct work while the student is still thinking about the problem, then ask them to find the error first.",
    )


# ---------------------------------------------------------------- extras
def extra_engagement(df):
    cols = ["engagement_score", "confidence_before", "questions_asked", "practice_minutes",
            "topic_difficulty", "self_catch_rate", "improvement"]
    corr = df[cols].corr(method="spearman")
    labels = ["Engagement", "Confidence", "Questions", "Practice\nmin", "Difficulty",
              "Self-catch\nrate", "Improvement"]
    fig, ax = plt.subplots(figsize=(7, 5.6))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)), labels, rotation=45, ha="right")
    ax.set_yticks(range(len(cols)), labels)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center",
                    fontsize=8, color="white" if abs(corr.iloc[i, j]) > .5 else "black")
    ax.set_title("What goes together? (Spearman correlations)")
    fig.colorbar(im, ax=ax, shrink=.8)
    save(fig, "correlation_heatmap.png")
    return corr


def extra_regression(df):
    """Multiple regression: which factors matter MOST once others are held fixed?"""
    d = df.dropna(subset=["self_catch_rate"]).copy()
    X = pd.DataFrame({
        "Chunked explanation": (d.explanation_style == "chunked").astype(float),
        "Immediate feedback": (d.feedback_type == "immediate").astype(float),
        "Practice minutes (per 10)": d.practice_minutes / 10,
        "Confidence (per point)": d.confidence_before,
        "Topic difficulty (per level)": d.topic_difficulty,
    })
    y = d.improvement.values
    A = np.column_stack([np.ones(len(X)), X.values])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    dof = len(y) - A.shape[1]
    s2 = resid @ resid / dof
    se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
    t = beta / se
    pvals = 2 * stats.t.sf(np.abs(t), dof)
    r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
    res = pd.DataFrame({"factor": ["Intercept"] + list(X.columns), "effect_on_improvement": beta,
                        "std_error": se, "p_value": pvals}).iloc[1:]

    fig, ax = plt.subplots(figsize=(7, 4))
    order = res.sort_values("effect_on_improvement")
    colours = [TEAL if v > 0 else ORANGE for v in order.effect_on_improvement]
    ax.barh(order.factor, order.effect_on_improvement, xerr=1.96 * order.std_error,
            color=colours, capsize=4)
    ax.axvline(0, color="black", lw=.8)
    ax.set_xlabel("Change in score improvement (points), others held equal")
    ax.set_title(f"Biggest drivers of improvement (model R² = {r2:.2f})")
    save(fig, "regression_drivers.png")
    return res, r2


def student_growth_chart(df):
    g = df.groupby("session_no")[["pre_quiz_score", "post_quiz_score"]].mean()
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(g.index, g.pre_quiz_score, marker="o", color=GREY, label="Before session")
    ax.plot(g.index, g.post_quiz_score, marker="o", color=TEAL, label="After session")
    ax.fill_between(g.index, g.pre_quiz_score, g.post_quiz_score, color=TEAL, alpha=.12)
    ax.set_xlabel("Session number"); ax.set_ylabel("Average quiz score")
    ax.set_title("Class average: before vs after each session")
    ax.legend(frameon=False)
    save(fig, "class_progress.png")


# ---------------------------------------------------------------- main
def main(path):
    OUT.mkdir(exist_ok=True)
    df = load_data(path)
    print(f"Loaded {len(df)} sessions from {df.student_id.nunique()} students\n")

    results = [h1_chunking(df), h2_confidence_questions(df), h3_practice(df), h4_feedback(df)]
    corr = extra_engagement(df)
    reg, r2 = extra_regression(df)
    student_growth_chart(df)

    res_df = pd.DataFrame(results)
    res_df.to_csv(OUT / "results_summary.csv", index=False)
    corr.to_csv(OUT / "correlations.csv")
    reg.to_csv(OUT / "regression_drivers.csv", index=False)

    lines = ["# Findings\n",
             f"Based on **{len(df)} sessions** from **{df.student_id.nunique()} students**.\n"]
    for r in results:
        icon = "✅" if r["verdict"] == "Supported" else "❌"
        lines += [f"## {r['id']}: {r['hypothesis']}  {icon} {r['verdict']}",
                  r["plain"], f"\n*Teaching tip:* {r['tip']}\n",
                  f"![{r['id']}](figures/{[f for f in sorted(p.name for p in FIG.glob(r['id'].lower()+'_*.png'))][0]})\n"]
    lines += ["## Which factors matter most overall?",
              f"A combined model explains about {r2*100:.0f}% of the variation in improvement.\n",
              reg.assign(effect_on_improvement=reg.effect_on_improvement.round(2),
                         std_error=reg.std_error.round(2),
                         p_value=reg.p_value.map(p_text)).to_markdown(index=False)
              if hasattr(pd.DataFrame, "to_markdown") and _has_tabulate() else reg.round(3).to_string(index=False),
              "\n![drivers](figures/regression_drivers.png)\n",
              "> **Caution:** these are associations, not proof of cause. See the README for limits."]
    (OUT / "findings.md").write_text("\n".join(lines), encoding="utf-8")

    for r in results:
        print(f"{r['id']} [{r['verdict']}] {r['plain']}")
    print(f"\nCombined model R² = {r2:.2f}")
    print(f"\nDone. Open the '{OUT.name}' folder.")


def _has_tabulate():
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "sample_sessions.csv"))
    main(ap.parse_args().data)
