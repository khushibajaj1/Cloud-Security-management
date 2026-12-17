"""Generate the SYNTHETIC cloud-security findings dataset used in this project.

Why synthetic: real findings data (account names, resources, owners) is private.
The misconfiguration types below are realistic, CIS-benchmark-style checks across
AWS, Azure and GCP; every number is made up. A fixed random seed makes the
output identical on every run.

Snapshot date is 2026-12-15 with exactly 286 active findings, 18 of them Critical.

Writes to data/raw/: accounts.csv, rules.csv, findings.csv
"""
from datetime import date, timedelta

import numpy as np
import pandas as pd

from .config import RAW

SEED = 2026
START = date(2026, 1, 1)
AS_OF = date(2026, 12, 15)

# resolved findings, active findings (sums: 1,234 resolved + 286 active = 1,520)
COUNTS = {"Critical": (96, 18), "High": (310, 62), "Medium": (470, 120), "Low": (358, 86)}
SLA_DAYS = {"Critical": 3, "High": 7, "Medium": 30, "Low": 90}
MEDIAN_DAYS = {"Critical": 3.5, "High": 8.0, "Medium": 24.0, "Low": 65.0}
ENV_SPEED = {"Prod": 0.8, "Shared": 0.9, "Staging": 1.0, "Dev": 1.4}
ENV_WEIGHT = {"Prod": 3.0, "Shared": 1.6, "Staging": 1.2, "Dev": 0.7}

# account_id, account_name, cloud, environment, owner_team
ACCOUNTS = [
    ("AWS-01", "aws-prod-payments", "AWS", "Prod", "Payments-Dev"),
    ("AWS-02", "aws-prod-web", "AWS", "Prod", "Web-Dev"),
    ("AWS-03", "aws-prod-data", "AWS", "Prod", "Data-Engineering"),
    ("AWS-04", "aws-prod-core", "AWS", "Prod", "Platform"),
    ("AWS-05", "aws-staging-web", "AWS", "Staging", "Web-Dev"),
    ("AWS-06", "aws-staging-payments", "AWS", "Staging", "Payments-Dev"),
    ("AWS-07", "aws-dev-sandbox", "AWS", "Dev", "DevOps"),
    ("AWS-08", "aws-dev-ml", "AWS", "Dev", "ML-Platform"),
    ("AWS-09", "aws-shared-services", "AWS", "Shared", "Platform"),
    ("AWS-10", "aws-security-tooling", "AWS", "Shared", "Security-Ops"),
    ("AZ-01", "az-prod-erp", "Azure", "Prod", "ERP-Team"),
    ("AZ-02", "az-prod-crm", "Azure", "Prod", "Web-Dev"),
    ("AZ-03", "az-prod-analytics", "Azure", "Prod", "Data-Engineering"),
    ("AZ-04", "az-staging-erp", "Azure", "Staging", "ERP-Team"),
    ("AZ-05", "az-dev-apps", "Azure", "Dev", "DevOps"),
    ("AZ-06", "az-dev-data", "Azure", "Dev", "Data-Engineering"),
    ("AZ-07", "az-hr-systems", "Azure", "Prod", "HR-IT"),
    ("AZ-08", "az-shared-network", "Azure", "Shared", "IT-Infrastructure"),
    ("GCP-01", "gcp-prod-ml", "GCP", "Prod", "ML-Platform"),
    ("GCP-02", "gcp-prod-mobile", "GCP", "Prod", "Web-Dev"),
    ("GCP-03", "gcp-staging-mobile", "GCP", "Staging", "Web-Dev"),
    ("GCP-04", "gcp-dev-ml", "GCP", "Dev", "ML-Platform"),
    ("GCP-05", "gcp-data-lake", "GCP", "Prod", "Data-Engineering"),
    ("GCP-06", "gcp-shared-ops", "GCP", "Shared", "IT-Infrastructure"),
]
TEAMS = sorted({a[4] for a in ACCOUNTS})

# rule_id, cloud, service, title, severity, category, ISO 27001:2022 Annex A control (indicative),
# internet exposure possible, data related, frequency weight
RULES = [
    ("R01", "AWS", "S3", "S3 bucket allows public read access", "Critical", "Data protection", "A.8.3", True, True, 3.0),
    ("R02", "AWS", "S3", "S3 bucket default encryption disabled", "Medium", "Data protection", "A.8.24", False, True, 6.0),
    ("R03", "AWS", "IAM", "Root account has no MFA enabled", "Critical", "Identity", "A.8.5", False, False, 0.6),
    ("R04", "AWS", "IAM", "IAM user without MFA", "High", "Identity", "A.8.5", False, False, 7.0),
    ("R05", "AWS", "EC2", "Security group allows SSH (22) from 0.0.0.0/0", "High", "Network", "A.8.20", True, False, 6.0),
    ("R06", "AWS", "EC2", "Security group allows RDP (3389) from 0.0.0.0/0", "Critical", "Network", "A.8.20", True, False, 2.0),
    ("R07", "AWS", "RDS", "RDS instance is publicly accessible", "Critical", "Data protection", "A.8.3", True, True, 1.5),
    ("R08", "AWS", "CloudTrail", "CloudTrail not enabled in all regions", "High", "Logging & monitoring", "A.8.15", False, False, 2.0),
    ("R09", "AWS", "EBS", "EBS volume is not encrypted", "Medium", "Data protection", "A.8.24", False, True, 7.0),
    ("R10", "AWS", "IAM", "Access key not rotated in 90 days", "Medium", "Identity", "A.5.17", False, False, 8.0),
    ("R11", "AWS", "VPC", "VPC flow logs are disabled", "Low", "Logging & monitoring", "A.8.15", False, False, 6.0),
    ("R12", "AWS", "Lambda", "Lambda function has administrator-level permissions", "High", "Identity", "A.8.2", False, False, 3.0),
    ("R13", "Azure", "Storage", "Storage account allows public blob access", "Critical", "Data protection", "A.8.3", True, True, 2.5),
    ("R14", "Azure", "Storage", "Secure transfer (HTTPS) not required", "Medium", "Data protection", "A.8.24", False, True, 5.0),
    ("R15", "Azure", "Network", "NSG allows any inbound to management ports", "High", "Network", "A.8.20", True, False, 4.0),
    ("R16", "Azure", "SQL", "SQL server auditing is disabled", "Medium", "Logging & monitoring", "A.8.15", False, False, 5.0),
    ("R17", "Azure", "KeyVault", "Key Vault soft delete is disabled", "Medium", "Configuration", "A.8.9", False, False, 4.0),
    ("R18", "Azure", "Compute", "VM disks are not encrypted", "Medium", "Data protection", "A.8.24", False, True, 5.0),
    ("R19", "Azure", "Entra ID", "MFA not enforced for administrators", "Critical", "Identity", "A.8.5", False, False, 1.0),
    ("R20", "Azure", "Monitor", "Activity log retention below 90 days", "Low", "Logging & monitoring", "A.8.15", False, False, 5.0),
    ("R21", "GCP", "Storage", "Cloud Storage bucket is publicly accessible", "Critical", "Data protection", "A.8.3", True, True, 2.0),
    ("R22", "GCP", "Compute", "Firewall rule allows SSH from 0.0.0.0/0", "High", "Network", "A.8.20", True, False, 4.0),
    ("R23", "GCP", "IAM", "Service account key not rotated in 90 days", "Medium", "Identity", "A.5.17", False, False, 6.0),
    ("R24", "GCP", "Cloud SQL", "Cloud SQL instance has a public IP", "High", "Data protection", "A.8.3", True, True, 2.5),
    ("R25", "GCP", "Logging", "Audit logging not enabled for all services", "High", "Logging & monitoring", "A.8.15", False, False, 2.0),
    ("R26", "GCP", "Compute", "VM uses default service account with full access", "High", "Identity", "A.8.2", False, False, 3.0),
    ("R27", "GCP", "BigQuery", "BigQuery dataset is publicly accessible", "Critical", "Data protection", "A.8.3", True, True, 1.0),
    ("R28", "GCP", "Compute", "Disk not encrypted with customer-managed keys", "Low", "Data protection", "A.8.24", False, True, 4.0),
]


def generate():
    rng = np.random.default_rng(SEED)
    accounts = pd.DataFrame(ACCOUNTS, columns=["account_id", "account_name", "cloud", "environment", "owner_team"])
    rules = pd.DataFrame(RULES, columns=["rule_id", "cloud", "service", "title", "severity", "category",
                                         "iso_control", "internet_exposure_possible", "sensitive_data_related",
                                         "frequency_weight"])
    acc_w = np.array([ENV_WEIGHT[e] * rng.uniform(0.7, 1.4) for e in accounts["environment"]])

    days = pd.date_range(START, AS_OF - timedelta(days=1))
    month_w = {1: .7, 2: .8, 3: 1.2, 4: 1.3, 5: 1.0, 6: .9, 7: .9, 8: 1.0, 9: 1.1, 10: 1.2, 11: 1.0, 12: .5}
    day_p = np.array([month_w[d.month] for d in days])
    day_p = day_p / day_p.sum()

    rows = []
    for sev, (n_res, n_act) in COUNTS.items():
        sev_rules = rules[rules["severity"] == sev]
        # Critical/High findings concentrate in a few accounts
        w = acc_w ** (2.0 if sev in ("Critical", "High") else 1.0)
        for status_kind, n in (("Resolved", n_res), ("Active", n_act)):
            acc_idx = rng.choice(len(accounts), size=n, p=w / w.sum())
            for ai in acc_idx:
                acc = accounts.iloc[ai]
                cand = sev_rules[sev_rules["cloud"] == acc["cloud"]]
                rule = cand.iloc[rng.choice(len(cand), p=cand["frequency_weight"] / cand["frequency_weight"].sum())]
                env = acc["environment"]

                if status_kind == "Resolved":
                    for _ in range(40):
                        det = days[rng.choice(len(days), p=day_p)].date()
                        rd = max(1, int(round(rng.lognormal(np.log(MEDIAN_DAYS[sev] * ENV_SPEED[env]), 0.7))))
                        if det + timedelta(days=rd) <= AS_OF:
                            break
                    else:
                        det = days[rng.choice(len(days), p=day_p)].date()
                        rd = max(1, (AS_OF - det).days)
                    resolved, status = det + timedelta(days=rd), "Resolved"
                    owner = acc["owner_team"] if rng.random() > 0.15 else rng.choice(TEAMS)
                else:
                    if sev == "Critical":
                        age = int(rng.integers(1, 11)) if rng.random() < 0.6 else int(rng.integers(11, 61))
                    else:
                        mean, cap = {"High": (25, 120), "Medium": (45, 200), "Low": (80, 300)}[sev]
                        age = int(min(max(1, rng.exponential(mean)), cap))
                    det, resolved = AS_OF - timedelta(days=age), None
                    status = "In Progress" if rng.random() < 0.4 else "Open"
                    if status == "Open" and rng.random() < 0.35:
                        owner = "Unassigned"
                    else:
                        owner = acc["owner_team"] if rng.random() > 0.15 else rng.choice(TEAMS)

                p_data = 0.65 if env == "Prod" else 0.3
                rows.append({
                    "account_id": acc["account_id"], "rule_id": rule["rule_id"],
                    "resource_id": f"{rule['service'].lower().replace(' ', '')}-{int(rng.integers(0, 16**6)):06x}",
                    "detected_date": det.isoformat(),
                    "resolved_date": resolved.isoformat() if resolved else "",
                    "status": status, "owner": owner,
                    "internet_exposed": int(bool(rule["internet_exposure_possible"]) and rng.random() < 0.8),
                    "sensitive_data": int(bool(rule["sensitive_data_related"]) and rng.random() < p_data),
                })

    findings = pd.DataFrame(rows).sort_values(["detected_date", "account_id", "rule_id"]).reset_index(drop=True)
    findings.insert(0, "finding_id", [f"F-{i:05d}" for i in range(1, len(findings) + 1)])
    return accounts, rules, findings


def write():
    accounts, rules, findings = generate()
    accounts.to_csv(RAW / "accounts.csv", index=False)
    rules.to_csv(RAW / "rules.csv", index=False)
    findings.to_csv(RAW / "findings.csv", index=False)
    active = findings[findings["status"] != "Resolved"]
    print(f"[generate] {len(findings)} findings, {len(active)} active "
          f"({int((active.merge(rules, on='rule_id')['severity'] == 'Critical').sum())} critical) "
          f"across {len(accounts)} accounts")
    return accounts, rules, findings


if __name__ == "__main__":
    write()
