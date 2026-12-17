"""Step 2: join the raw tables and add the fields the dashboards need.

Outputs (data/processed/):
    findings_enriched.csv  one row per finding (account + rule details, ages, SLA flags, priority score)
    monthly_trend.csv      new vs resolved findings and open backlog per month
    calendar.csv           one row per day (date table for Power BI / Tableau)
"""
import pandas as pd

from .config import PROC, RAW
from .generate_data import AS_OF, SLA_DAYS

SEVERITY_POINTS = {"Critical": 10, "High": 5, "Medium": 2, "Low": 1}   # account risk score
SEVERITY_WEIGHT = {"Critical": 100, "High": 60, "Medium": 25, "Low": 5}  # finding priority score


def age_bucket(days):
    if days <= 7:
        return "0-7 days"
    if days <= 30:
        return "8-30 days"
    if days <= 90:
        return "31-90 days"
    return "90+ days"


def enrich():
    f = pd.read_csv(RAW / "findings.csv", parse_dates=["detected_date", "resolved_date"])
    a = pd.read_csv(RAW / "accounts.csv")
    r = pd.read_csv(RAW / "rules.csv")
    as_of = pd.Timestamp(AS_OF)

    df = (f.merge(a, on="account_id", how="left")
            .merge(r[["rule_id", "title", "service", "category", "iso_control", "severity"]], on="rule_id", how="left")
            .rename(columns={"title": "rule_title", "service": "resource_type", "cloud": "cloud"}))
    df["status_group"] = df["status"].map(lambda s: "Resolved" if s == "Resolved" else "Active")
    df["severity_points"] = df["severity"].map(SEVERITY_POINTS)
    df["sla_days"] = df["severity"].map(SLA_DAYS)

    resolved = df["status_group"] == "Resolved"
    df["resolution_days"] = (df["resolved_date"] - df["detected_date"]).dt.days.where(resolved)
    df["age_days"] = (as_of - df["detected_date"]).dt.days.where(~resolved)
    df["days_open"] = df["resolution_days"].fillna(df["age_days"])
    df["sla_met"] = (df["resolution_days"] <= df["sla_days"]).astype(float).where(resolved)
    df["is_overdue"] = ((df["age_days"] > df["sla_days"]) & ~resolved).astype(int)
    df["overdue_days"] = (df["age_days"] - df["sla_days"]).clip(lower=0).where(~resolved).fillna(0).astype(int)
    df["age_bucket"] = df["age_days"].map(lambda d: age_bucket(d) if pd.notna(d) else "")
    df["detected_month"] = df["detected_date"].dt.strftime("%Y-%m")
    df["resolved_month"] = df["resolved_date"].dt.strftime("%Y-%m").fillna("")

    # Priority score: severity, boosted when internet-exposed and/or holding sensitive data, and when past SLA
    boost = 1 + 0.5 * df["internet_exposed"] + 0.5 * df["sensitive_data"]
    df["priority_score"] = (df["severity"].map(SEVERITY_WEIGHT) * boost
                            * (1 + 0.25 * df["is_overdue"])).round(0).astype(int)

    cols = ["finding_id", "account_id", "account_name", "cloud", "environment", "owner_team",
            "rule_id", "rule_title", "resource_type", "category", "iso_control", "severity", "severity_points",
            "status", "status_group", "owner", "resource_id", "internet_exposed", "sensitive_data",
            "detected_date", "resolved_date", "detected_month", "resolved_month",
            "resolution_days", "age_days", "days_open", "age_bucket", "sla_days", "sla_met",
            "is_overdue", "overdue_days", "priority_score"]
    return df[cols]


def monthly_trend(df):
    months = pd.period_range("2026-01", "2026-12", freq="M")
    rows = []
    for m in months:
        start, end = m.start_time, min(m.end_time.normalize(), pd.Timestamp(AS_OF))
        new = int(((df["detected_date"] >= start) & (df["detected_date"] <= m.end_time)).sum())
        res = int(((df["resolved_date"] >= start) & (df["resolved_date"] <= m.end_time)).sum())
        backlog = int(((df["detected_date"] <= end) & (df["resolved_date"].isna() | (df["resolved_date"] > end))).sum())
        rows.append({"month_start": start.strftime("%Y-%m-%d"), "year_month": str(m),
                     "new_findings": new, "resolved_findings": res, "open_backlog_end": backlog})
    return pd.DataFrame(rows)


def calendar():
    days = pd.date_range("2026-01-01", "2026-12-31")
    cal = pd.DataFrame({"date": days})
    cal["year"] = cal["date"].dt.year
    cal["quarter"] = "Q" + cal["date"].dt.quarter.astype(str)
    cal["month_num"] = cal["date"].dt.month
    cal["month_name"] = cal["date"].dt.strftime("%b")
    cal["year_month"] = cal["date"].dt.strftime("%Y-%m")
    cal["date"] = cal["date"].dt.strftime("%Y-%m-%d")
    return cal


def run():
    df = enrich()
    trend = monthly_trend(df.assign(detected_date=pd.to_datetime(df["detected_date"]),
                                    resolved_date=pd.to_datetime(df["resolved_date"])))
    out = df.copy()
    out["detected_date"] = out["detected_date"].dt.strftime("%Y-%m-%d")
    out["resolved_date"] = out["resolved_date"].dt.strftime("%Y-%m-%d").fillna("")
    out.to_csv(PROC / "findings_enriched.csv", index=False)
    trend.to_csv(PROC / "monthly_trend.csv", index=False)
    calendar().to_csv(PROC / "calendar.csv", index=False)
    active = int((df["status_group"] == "Active").sum())
    print(f"[prepare] findings_enriched.csv: {len(df)} rows, {active} active; backlog at year end "
          f"= {int(trend['open_backlog_end'].iloc[-1])}")
    return df, trend


if __name__ == "__main__":
    run()
