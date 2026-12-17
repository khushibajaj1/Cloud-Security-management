"""Step 3: KPIs, statistics, charts and written insights.

Everything written (charts, reports/insights.md, the findings block in README.md)
is computed from data/processed/, so it always matches the data.
"""
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .config import IMAGES, PROC, REPORTS, ROOT
from .generate_data import AS_OF

SEV_ORDER = ["Critical", "High", "Medium", "Low"]
SEV_COLORS = {"Critical": "#D62728", "High": "#FF7F0E", "Medium": "#E6B800", "Low": "#1F77B4"}
CLOUD_COLORS = {"AWS": "#FF9900", "Azure": "#0078D4", "GCP": "#34A853"}
BLUE = "#1F77B4"
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 12, "axes.titleweight": "bold"})


def load():
    df = pd.read_csv(PROC / "findings_enriched.csv", parse_dates=["detected_date", "resolved_date"])
    trend = pd.read_csv(PROC / "monthly_trend.csv")
    return df, trend


def kpis(df):
    active = df[df["status_group"] == "Active"]
    resolved = df[df["status_group"] == "Resolved"]
    crit = active[active["severity"] == "Critical"]
    return {
        "total": len(df), "active": len(active), "critical": len(crit),
        "resolved": len(resolved),
        "mttr": resolved["resolution_days"].mean(),
        "sla_met": resolved["sla_met"].mean(),
        "crit_accounts": crit["account_id"].nunique(),
        "accounts": df["account_id"].nunique(),
        "overdue": int(active["is_overdue"].sum()),
        "unassigned": int((active["owner"] == "Unassigned").sum()),
        "remediation": len(resolved) / len(df),
    }


# ------------------------------------------------------------------ charts
def stacked(ax, table, colors):
    bottom = np.zeros(len(table))
    for s in SEV_ORDER:
        ax.bar(table.index, table[s], bottom=bottom, color=colors[s], label=s)
        bottom += table[s].to_numpy()
    return bottom


def charts(df, trend):
    active = df[df["status_group"] == "Active"]
    resolved = df[df["status_group"] == "Resolved"]

    # 1 new vs resolved + backlog
    fig, ax = plt.subplots(figsize=(9, 4))
    x = np.arange(len(trend))
    ax.bar(x - 0.2, trend["new_findings"], 0.4, color="#D62728", label="New")
    ax.bar(x + 0.2, trend["resolved_findings"], 0.4, color="#2CA02C", label="Resolved")
    ax.set_xticks(x, [m[5:] for m in trend["year_month"]])
    ax.set_xlabel("Month (2026; December runs to the 15th)"); ax.set_ylabel("Findings per month")
    ax2 = ax.twinx()
    ax2.plot(x, trend["open_backlog_end"], color="black", lw=2, marker="o", ms=4, label="Open backlog")
    ax2.set_ylabel("Open backlog"); ax2.spines["right"].set_visible(True)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left")
    ax.set_title("New vs resolved findings and the open backlog")
    fig.tight_layout(); fig.savefig(IMAGES / "new_vs_resolved.png"); plt.close(fig)

    # 2 active findings by cloud x severity
    t = active.groupby(["cloud", "severity"]).size().unstack(fill_value=0).reindex(columns=SEV_ORDER, fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 4))
    totals = stacked(ax, t, SEV_COLORS)
    for i, v in enumerate(totals):
        ax.text(i, v + 2, int(v), ha="center", fontsize=9)
    ax.set_title("Active findings by cloud and severity"); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(IMAGES / "active_by_cloud_severity.png"); plt.close(fig)

    # 3 resolution time vs SLA
    g = resolved.groupby("severity").agg(mttr=("resolution_days", "mean"), sla=("sla_days", "first")).reindex(SEV_ORDER)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(g.index, g["mttr"], color=[SEV_COLORS[s] for s in g.index], label="Average days to resolve")
    ax.scatter(g.index, g["sla"], color="black", marker="_", s=900, linewidths=2.5, label="SLA target", zorder=3)
    for i, v in enumerate(g["mttr"]):
        ax.text(i, v * 1.08, f"{v:.1f}", ha="center", fontsize=9)
    ax.set_yscale("log"); ax.set_ylabel("Days (log scale)")
    ax.set_title("Mean time to resolve vs SLA target"); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(IMAGES / "resolution_vs_sla.png"); plt.close(fig)

    # 4 recurring misconfigurations
    rec = df.groupby("rule_title").agg(findings=("finding_id", "count"), accounts=("account_id", "nunique"),
                                       cloud=("cloud", "first")).sort_values("findings").tail(10)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(rec.index, rec["findings"], color=[CLOUD_COLORS[c] for c in rec["cloud"]])
    for i, (n, a) in enumerate(zip(rec["findings"], rec["accounts"])):
        ax.text(n + 1, i, f"{n}  ({a} accounts)", va="center", fontsize=8)
    ax.margins(x=0.25); ax.set_title("Top 10 recurring misconfigurations (colour = cloud)")
    fig.tight_layout(); fig.savefig(IMAGES / "recurring_misconfigurations.png"); plt.close(fig)

    # 5 riskiest accounts
    risk = active.groupby(["account_name", "cloud"])["severity_points"].sum().reset_index()
    risk = risk.sort_values("severity_points").tail(8)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(risk["account_name"], risk["severity_points"], color=[CLOUD_COLORS[c] for c in risk["cloud"]])
    ax.set_xlabel("Risk points of active findings (Critical 10, High 5, Medium 2, Low 1)")
    ax.set_title("Riskiest accounts")
    fig.tight_layout(); fig.savefig(IMAGES / "riskiest_accounts.png"); plt.close(fig)

    # 6 aging of active findings
    order = ["0-7 days", "8-30 days", "31-90 days", "90+ days"]
    t = active.groupby(["age_bucket", "severity"]).size().unstack(fill_value=0)
    t = t.reindex(index=order, columns=SEV_ORDER, fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 4))
    stacked(ax, t, SEV_COLORS)
    ax.set_title("How long active findings have been open"); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(IMAGES / "active_aging.png"); plt.close(fig)

    # 7 ISO 27001 controls
    iso = active.groupby("iso_control").size().sort_values()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(iso.index, iso.values, color=BLUE)
    ax.set_title("Active findings by ISO 27001:2022 control (indicative)")
    fig.tight_layout(); fig.savefig(IMAGES / "iso_controls.png"); plt.close(fig)


# ------------------------------------------------------------------ insights
def pfmt(p):
    return "< 0.001" if p < 0.001 else f"= {p:.3f}"


def build_insights(df, trend):
    k = kpis(df)
    active = df[df["status_group"] == "Active"]
    resolved = df[df["status_group"] == "Resolved"]
    crit = active[active["severity"] == "Critical"]
    out = []
    src = ("⚠️ **Synthetic data:** generated by `src/generate_data.py` (fixed seed) from realistic AWS, Azure and "
           "GCP misconfiguration types. All figures are made up and illustrate the analysis, not a real organisation.")

    out.append(f"**Snapshot ({AS_OF:%d %b %Y}).** {k['active']} active findings, {k['critical']} of them Critical, "
               f"spread over {k['accounts']} cloud accounts. {k['crit_accounts']} accounts hold at least one active "
               f"Critical finding.")

    first, last = trend.iloc[0], trend.iloc[-1]
    out.append(f"**The backlog keeps growing.** {int(trend['new_findings'].sum()):,} findings were detected in 2026 and "
               f"{int(trend['resolved_findings'].sum()):,} resolved, so the open backlog rose from "
               f"{int(first['open_backlog_end'])} at the end of January to {int(last['open_backlog_end'])} now. "
               f"Findings are being closed ({100 * k['remediation']:.0f}% remediation rate) but not as fast as new ones appear.")

    m = resolved.groupby("severity").agg(mttr=("resolution_days", "mean"), met=("sla_met", "mean")).reindex(SEV_ORDER)
    out.append(f"**Resolution speed.** Mean time to resolve is {k['mttr']:.1f} days overall; Critical findings take "
               f"{m.loc['Critical', 'mttr']:.1f} days against a 3-day target, with {100 * m.loc['Critical', 'met']:.0f}% "
               f"fixed within target. Across all severities {100 * k['sla_met']:.0f}% of resolved findings met their target.")

    out.append(f"**Overdue work.** {k['overdue']} of {k['active']} active findings ({100 * k['overdue'] / k['active']:.0f}%) "
               f"are already past their target date. {int(crit['is_overdue'].sum())} of the {len(crit)} Critical findings "
               f"are overdue, and the oldest has been open for {int(crit['age_days'].max())} days.")

    byc = active.groupby("cloud").size().sort_values(ascending=False)
    pts = active.groupby("cloud")["severity_points"].sum()
    share_c = 100 * byc.iloc[0] / k["active"]
    if pts.idxmax() == byc.index[0]:
        out.append(f"**By cloud.** {byc.index[0]} has the most active findings ({byc.iloc[0]}, {share_c:.0f}% of the "
                   f"total) and also carries the most risk points ({int(pts.max())}).")
    else:
        out.append(f"**By cloud.** {byc.index[0]} has the most active findings ({byc.iloc[0]}, {share_c:.0f}% of the "
                   f"total), while {pts.idxmax()} carries the most risk points ({int(pts.max())}).")

    rec = df.groupby(["rule_id", "rule_title"]).agg(n=("finding_id", "count"), accounts=("account_id", "nunique"),
                                                     severity=("severity", "first"))
    top3 = rec.sort_values("n", ascending=False).head(3)
    share = top3["n"].sum() / len(df)
    names = "; ".join(f"{t[1]} ({r.severity}, {int(r.n)} findings in {int(r.accounts)} accounts)"
                      for t, r in top3.iterrows())
    out.append(f"**Recurring misconfigurations.** The top 3 rules account for {100 * share:.0f}% of all findings: {names}. "
               f"Fixing these at the source (templates, guardrails) removes more noise than closing tickets one by one.")

    risk = active.groupby("account_name")["severity_points"].sum().sort_values(ascending=False)
    top = risk.head(3)
    out.append(f"**Riskiest accounts.** {', '.join(top.index)} hold {100 * top.sum() / risk.sum():.0f}% of all risk points "
               f"({100 * active['account_name'].isin(top.index).mean():.0f}% of active findings).")

    un = active[active["owner"] == "Unassigned"]
    asg = active[active["owner"] != "Unassigned"]
    if len(un) >= 5 and len(asg) >= 5:
        mw = stats.mannwhitneyu(un["age_days"], asg["age_days"], alternative="greater")
        verdict = ("and they have been open significantly longer" if mw.pvalue < 0.05
                   else "but they are not significantly older than assigned ones")
        out.append(f"**Ownership gap.** {len(un)} active findings ({100 * len(un) / k['active']:.0f}%) have no owner, "
                   f"{verdict} (median {un['age_days'].median():.0f} vs {asg['age_days'].median():.0f} days, "
                   f"Mann-Whitney p {pfmt(mw.pvalue)}). {int(un['severity'].isin(['Critical', 'High']).sum())} of them "
                   f"are Critical or High.")

    ratio = resolved["resolution_days"] / resolved["sla_days"]
    prod = ratio[resolved["environment"] == "Prod"]
    nonprod = ratio[resolved["environment"] != "Prod"]
    mw = stats.mannwhitneyu(prod, nonprod, alternative="less")
    verdict = ("Production findings are fixed significantly faster relative to their target than non-production ones"
               if mw.pvalue < 0.05 else "There is no significant speed difference between production and other environments")
    out.append(f"**Environments.** {verdict} (median {prod.median():.2f}x vs {nonprod.median():.2f}x of the SLA, "
               f"Mann-Whitney p {pfmt(mw.pvalue)}).")

    non_crit_exposed = active[(active["severity"] != "Critical") & (active["internet_exposed"] == 1)]
    top30 = active.sort_values("priority_score", ascending=False).head(30)
    quiet_crit = active[(active["severity"] == "Critical") & (active["internet_exposed"] == 0)
                        & (active["sensitive_data"] == 0)]
    pushed_down = int((~quiet_crit["finding_id"].isin(top30["finding_id"])).sum())
    txt = (f"**Prioritisation.** {len(non_crit_exposed)} active High/Medium/Low findings are exposed to the internet "
           f"(open management ports, public databases), yet a severity-only sort ranks them below every Critical finding. "
           f"A priority score (severity x internet exposure x data sensitivity x overdue) puts "
           f"{int((top30['severity'] != 'Critical').sum())} non-Critical findings into the top 30")
    if pushed_down:
        txt += f" and moves {pushed_down} unexposed Critical finding{'s' if pushed_down != 1 else ''} below them"
    out.append(txt + ", so the first fixes address real exposure.")

    iso = active.groupby("iso_control").size().sort_values(ascending=False)
    out.append(f"**Compliance view.** Most active findings map to ISO 27001:2022 control {iso.index[0]} "
               f"({iso.iloc[0]} findings), followed by {iso.index[1]} ({iso.iloc[1]}) and {iso.index[2]} ({iso.iloc[2]}). "
               f"The mapping is indicative, made by the author.")

    recs = []
    if len(crit) and crit["is_overdue"].sum():
        recs.append("Review every overdue Critical finding in a daily 15-minute triage until the count reaches zero.")
    if len(un):
        recs.append("Assign an owner to every unassigned Critical and High finding within one working day.")
    recs.append(f"Fix the top recurring rules at the source (infrastructure templates and policy guardrails) "
                f"instead of closing {int(top3['n'].sum())} individual findings.")
    if len(non_crit_exposed):
        recs.append("Rank the work queue by priority score, not severity alone.")
    return src, out, recs


def md_block(src, findings, recs):
    lines = [src, ""]
    lines += [f"{i}. {f}" for i, f in enumerate(findings, 1)]
    lines += ["", "**Recommendations**", ""] + [f"- {r}" for r in recs]
    return "\n".join(lines)


def write_reports(src, findings, recs):
    block = md_block(src, findings, recs)
    (REPORTS / "insights.md").write_text("# Key insights\n\n" + block + "\n", encoding="utf-8")
    readme = ROOT / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        pat = re.compile(r"(<!-- INSIGHTS:START -->)(.*?)(<!-- INSIGHTS:END -->)", re.S)
        if pat.search(text):
            readme.write_text(pat.sub(lambda m: f"{m.group(1)}\n{block}\n{m.group(3)}", text), encoding="utf-8")


def run():
    df, trend = load()
    charts(df, trend)
    src, findings, recs = build_insights(df, trend)
    write_reports(src, findings, recs)
    print("[analysis] charts saved to images/, insights written to reports/insights.md and README.md")
    return findings


if __name__ == "__main__":
    run()
