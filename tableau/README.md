# Tableau dashboard: build guide (about 60 minutes)

Use **Tableau Public** (free, Windows/Mac): public.tableau.com → **Download the app** → install. Create a free Tableau Public account.

Data files (already created in `data/processed/`): `findings_enriched.csv` (main) and `monthly_trend.csv` (for the new-vs-resolved chart).

---

## Step 1: Connect the data

1. Open Tableau Public. On the left under **Connect** click **Text file**.
2. Pick `data/processed/findings_enriched.csv` → **Open**. The **Data Source** page opens.
3. Set data types (small icon above each column): `detected_date` and `resolved_date` → **Date**.
4. Add the second file: click **Data** (top menu) → **New Data Source** → **Text file** → `data/processed/monthly_trend.csv` → **Open**. Set `month_start` → **Date**.
5. Click **Sheet 1** at the bottom left. In the left **Data** pane, the dropdown at the top switches between the two sources.

## Step 2: Create calculated fields

Switch to the `findings_enriched` source. Open `calculated_fields.txt`. For each one: **Analysis** → **Create Calculated Field** → type the name → paste the formula → **OK**.

## Step 3: Build the sheets

Double-click a sheet tab at the bottom to rename it.

**Sheet "KPI Active"** (use the `findings_enriched` source)
1. Drag **Active Findings** to **Text** on the Marks card. Right-click the number to change the font size to 24+.
2. Duplicate the sheet (right-click tab → **Duplicate**) and swap the measure for each KPI: **Critical Findings**, **Avg Resolution Days**, **Resolution Target Met %** (right-click it in the Data pane → **Default Properties** → **Number Format** → **Percentage**), **Accounts With Critical Issues**.

**Sheet "New vs Resolved"** (use the `monthly_trend` source)
1. Drag **Month Start** to **Columns**, click its dropdown → pick **Month** (the discrete, blue one).
2. Drag **Measure Names** to **Color** and **Measure Values** to **Rows**.
3. In the **Measure Values** card on the right, right-click every measure except `new_findings` and `resolved_findings` → **Remove**.
4. Drag **open_backlog_end** to **Rows** (a second pane appears below). Change that pane's mark type to **Line**.

**Sheet "By Cloud"** (`findings_enriched`)
1. Drag **Cloud** to **Rows**, **Active Findings** to **Columns**.
2. Drag **Severity** to **Color**. Click **Color** → **Edit Colors** and assign Critical red, High orange, Medium yellow, Low blue.

**Sheet "Recurring Misconfigurations"**
1. Drag **Rule Title** to **Rows**, drag **Finding Id** to **Columns** and change it to **Count**.
2. Drag **Account Id** to **Label** and change it to **Count (Distinct)**.
3. Sort descending with the toolbar sort icon. Keep the top 10: right-click **Rule Title** on Rows → **Filter** → **Top** tab → **By field** → Top **10** by **Count of Finding Id**.

**Sheet "Riskiest Accounts"**
1. Drag **Account Name** to **Rows**, **Risk Points** to **Columns**, **Cloud** to **Color**.
2. Sort descending. Filter to the top 5 as in the previous sheet.

**Sheet "Remediation Progress"**
1. Drag **Severity** to **Rows**, **Finding Id** (Count) to **Columns**, **Status** to **Color**.
2. Right-click the **Count** axis → **Quick Table Calculation** → **Percent of Total** and set **Compute Using** → **Status**, so each bar shows 100%.

**Sheet "Findings Explorer"**
1. Drag these to **Rows**: **Finding Id**, **Rule Title**, **Severity**, **Cloud**, **Account Name**, **Environment**, **Owner**, **Status**, **Age Days**, **Priority Score**.
2. Sort by **Priority Score** descending (click the sort icon on the header).
3. Drag **Severity** to **Color** with the same colours as above.

**Sheet "Aging"**
1. Drag **Age Bucket** to **Columns**, **Active Findings** to **Rows**, **Severity** to **Color**.
2. Filter **Status Group** = **Active** (drag **Status Group** to **Filters**).

**Sheet "ISO Controls"**
1. Drag **Iso Control** to **Rows**, **Active Findings** to **Columns**. Sort descending.

## Step 4: Assemble the dashboards

**Dashboard 1: "Security Overview"**
1. Click the **New Dashboard** icon at the bottom (second icon next to the sheet tabs). Set **Size** (left panel) → **Fixed size** → `1400 x 900`.
2. Drag in: the five KPI sheets across the top (put them inside a **Horizontal** container: drag **Horizontal** from the left onto the canvas first), then New vs Resolved, By Cloud, Recurring Misconfigurations, Remediation Progress and Riskiest Accounts below.
3. Add filters: click a sheet → dropdown arrow at its top-right → **Filters** → **Cloud** and **Environment**. On each filter's dropdown choose **Apply to Worksheets** → **Selected Worksheets** and tick the sheets from `findings_enriched`. (The New vs Resolved sheet uses another data source and will not filter. That is expected.)
4. Make charts clickable: select a chart → click the funnel icon (**Use as Filter**).
5. Title: double-click the title area → `Cloud Security Posture Dashboard`.

**Dashboard 2: "Findings Explorer"**
1. New dashboard (`1400 x 900`). Drag in the Findings Explorer sheet.
2. Show filters for **Cloud**, **Account Name**, **Environment**, **Severity**, **Status**, **Owner**: click the sheet → dropdown arrow → **Filters** → pick each.

**Dashboard 3: "Risk and Compliance"** (optional)
1. New dashboard. Drag in Aging, ISO Controls and the KPI for Resolution Target Met %.

## Step 5: Navigation like the design (optional)

On Dashboard 1 click **Objects** at the bottom-left → drag **Navigation** onto the canvas → set **Destination** to the Findings Explorer dashboard and rename its label `View all findings`.

## Step 6: Publish and screenshot

1. **File** → **Save to Tableau Public As...** → sign in → name it → **Save**. Your browser opens the live dashboard.
2. Copy the URL and keep it. You will paste it into the root `README.md` (see `CHECKLIST.md`).
3. Screenshot: select the dashboard → **Dashboard** menu → **Export Image** → save as `tableau/dashboard.png`.
4. If your version also offers **Save to your computer**, save the `.twbx` in this folder too.
