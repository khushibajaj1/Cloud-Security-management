# cloud-posture-dashboard
## Problem statement
Cloud security engineers/ IT security team struggles to find critical risks fast and get them fixed because security information is scattered across multiple cloud accounts. As a result critical misconfigurations stay open for weeks while team focuses on low risk noise.
## User Persona

<table>
<tr>
<td><img src="persona.png" width="150"></td>
<td>
<b>Name:</b> Arohi Sharma<br>
<b>Age:</b> 30<br>
<b>Experience:</b> 6 years<br>
<b>Occupation:</b> Cloud Security Engineer<br>
<b>Workplace:</b> Mid-sized company
</td>
</tr>
</table>

> *"I want to know all the misconfigurations across all the cloud accounts effectively without checking each one by one."*
### About Arohi
Arohi is responsible for managing the security of cloud infrastructure in her organisation. She works across multiple cloud accounts and environments, monitors security risks and coordinates with the DevOps team to resolve vulnerabilities.
Even though she is technically skilled and has experience in this, she often struggles with broken security information, noisy alerts, and time required to identify issues that requires immediate attention.
### Goals
- Identify critical security risks before they become severe threats.
- Get a centralised view of all the security issues across all the cloud accounts.
- Reduce time spent on investigating, finding and resolving the issue.

### Frustrations
- Data is scattered across multiple cloud platforms.
- There is too much noise due to which critical risks get unnoticed at times and waste time resolving low risk issues.
- There is no clear ownership of who is going to fix which issue.

---

## Wireframes

[View the full design in Figma](https://www.figma.com/design/dKIG3Ys5QS6UGDXPQf5lmo/Untitled?node-id=43-2303&t=d44rIM2PBaxBmZoo-1)

### 1. Security Overview

A single view of risk across all cloud accounts.

![Security Overview](overview.png)

### 2. Findings Explorer

One place to view and filter all misconfigurations across accounts.

![Findings Explorer](findings.png)

### 3. Attack Path Investigation

Explains why a finding is dangerous and what the best fix is.

![Attack Path Investigation](attack_path.png)

####  Click flow

| When the user clicks | What opens |
|---|---|
| **Active Findings (286)** | **Findings Explorer** with all open findings, no filters applied |
| **Critical Findings (18)** | **Findings Explorer** with filters pre applied: Critical |
| A finding in that list | **Attack Path Investigation** for that finding |

## Documents
- [Write-up:](writeup.pdf)
- [Development Action Items](Development%20Action%20items.pdf)
