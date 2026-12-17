# Power BI dashboard: build guide (about 60 minutes)

Everything the dashboard needs is already prepared: clean data files, DAX measures (`measures.dax`) and a theme (`theme.json`). You only assemble it in Power BI Desktop (Windows).

Files you will load (in `data/processed/`): `findings_enriched.csv` and `calendar.csv`.

---

## Step 1: Load the data

1. Open **Power BI Desktop** and close the welcome screen.
2. Click **Home** → **Get data** → **Text/CSV**.
3. Pick `data/processed/findings_enriched.csv` → click **Transform Data**.
4. In the Power Query window, click the small icon at the left of each column header to check the type:
   - `detected_date`, `resolved_date` → **Date**
   - `resolution_days`, `age_days`, `days_open`, `sla_days`, `internet_exposed`, `sensitive_data`, `is_overdue`, `overdue_days`, `priority_score`, `severity_points` → **Whole Number**
   - `sla_met` → **Decimal Number**
   - If a pop-up asks "Replace current?", click **Replace current**.
5. In the **Queries** pane on the left, right-click `findings_enriched` → **Rename** → type `Findings` → Enter.
6. Click **New Source** (top ribbon) → **Text/CSV** → pick `calendar.csv` → **OK**. Set `date` to **Date** type. Rename this query to `DimDate`.
7. Click **Close & Apply** (top left).

## Step 2: Build the data model

1. Click the **Model view** icon on the far-left bar (third icon, linked boxes).
2. Drag `date` from **DimDate** onto `detected_date` in **Findings**. Double-click the line → check **One to many** (DimDate to Findings), cross-filter **Single** → **OK**. This is the active relationship.
3. Drag `date` from **DimDate** onto `resolved_date` in **Findings**. Power BI creates a **dashed line** (inactive relationship). Leave it dashed. This is the one `Resolved In Period` uses.
4. Mark the date table: in the **Data** pane right-click **DimDate** → **Mark as date table** → pick `date` → **OK**.
5. Fix sort orders:
   - Expand **DimDate** → click `month_name` → **Column tools** tab → **Sort by column** → `month_num`.
   - Expand **Findings** → click `age_bucket` → no sort column exists, so in step 7 you'll sort that chart manually.

## Step 3: Add the measures

1. Open `measures.dax` in any text editor.
2. In Power BI: **Home** → **New measure**. The formula bar opens. Press **Ctrl+A**, paste ONE measure (the whole block for `Open Backlog`), press **Enter**.
3. Repeat for every measure in the file. Pasting one at a time is required. Skip lines that start with `//`.
4. Set formats: click a measure in the Data pane → **Measure tools** tab → **Format**:
   - `Resolution Target Met %`, `Remediation Progress %`, `Overdue %` → **Percentage**, 0 decimals.
   - `Avg Resolution Time (Days)` → **Decimal number**, 1 decimal.

## Step 4: Apply the theme

**View** tab → **Themes** dropdown → **Browse for themes** → pick `powerbi/theme.json` → **Open**.

## Step 5: Page 1 "Security Overview"

Right-click the page tab at the bottom → **Rename page** → `Security Overview`.

How to add any visual: click empty canvas → click the visual's icon in the **Visualizations** pane (hover to read its name) → tick the fields in the **Data** pane or drag them into the field boxes.

Layout:

1. **Title**: **Insert** → **Text box** → type `Cloud Security Posture Dashboard` → size 24, bold. Put it across the top.
2. **Five cards** in a row: `Active Findings`, `Critical Findings`, `Avg Resolution Time (Days)`, `Resolution Target Met %`, `Accounts With Critical Issues`. (Card icon: box with "123".) For each card: select it → **Format visual** (paint-roller) → **General** → **Title** on → type the label.
3. **New vs resolved** (clustered column and line chart): click the **Line and clustered column chart** icon.
   - **X-axis**: `year_month` from **DimDate**
   - **Column Y-axis**: `New Findings`, `Resolved In Period`
   - **Line Y-axis**: `Open Backlog`
4. **Misconfigurations by cloud**: **Donut chart** → **Legend**: `cloud`, **Values**: `Active Findings`.
5. **Recurring misconfigurations**: **Clustered bar chart** → **Y-axis**: `rule_title`, **X-axis**: `Total Findings`. Select the visual → **Filters** pane → drag `rule_title` in → **Top N** → **Top**, **10**, **By value**: `Total Findings` → **Apply filter**.
6. **Remediation progress**: **100% stacked bar chart** → **Y-axis**: `severity`, **X-axis**: `Total Findings`, **Legend**: `status`.
7. **Riskiest accounts**: **Clustered bar chart** → **Y-axis**: `account_name`, **X-axis**: `Risk Points` → **Top N**: **Top 5** by `Risk Points`.
8. **Recent activity**: **Table** → columns `finding_id`, `rule_title`, `severity`, `account_name`, `detected_date`. Click the `detected_date` header twice to sort newest first. Filter `status_group` = `Active`.
9. **Slicers** along the left: `cloud`, `environment`. (Slicer icon: funnel-like box.)

Important: put **DimDate** fields (not `detected_date`) on the time axis, otherwise `Resolved In Period` and `Open Backlog` come out wrong.

## Step 6: Page 2 "Findings Explorer"

Click the **+** next to the page tab → rename to `Findings Explorer`.

1. **Six slicers** across the top: `cloud`, `account_name`, `environment`, `severity`, `status`, `owner`. For long ones (`account_name`, `owner`) open the slicer's **Format visual** → **Slicer settings** → **Style** → **Dropdown**.
2. **Table** below: columns `finding_id`, `rule_title`, `severity`, `cloud`, `account_name`, `environment`, `resource_id`, `owner`, `status`, `age_days`, `priority_score`.
   - Click the `priority_score` header twice so the highest scores come first.
   - Colour severity: select the table → **Format visual** → **Cell elements** → pick `severity` → **Background color** on → **fx** → **Format style: Rules** → add: `Critical` → red, `High` → orange, `Medium` → yellow, `Low` → blue.
3. Add a card with `Active Findings` so the filtered count is visible.

### Optional: "Critical findings" click-through from page 1
1. On this page set the `severity` slicer to **Critical**.
2. **View** tab → **Bookmarks** → **Add** → right-click the bookmark → **Rename** → `Critical findings`.
3. Go back to page 1 → **Insert** → **Buttons** → **Blank**. Place it over the `Critical Findings` card, select it → **Format button** → **Action** on → **Type**: **Bookmark** → **Bookmark**: `Critical findings`. Hold **Ctrl** and click the button to test.

## Step 7: Page 3 "Risk and Compliance"

Add a page named `Risk and Compliance`.

1. **Stacked column chart**: **X-axis**: `age_bucket`, **Y-axis**: `Active Findings`, **Legend**: `severity`. Filter `status_group` = `Active`. Sort the axis order by hand using the visual's **…** → **Sort axis**, or leave as is.
2. **Bar chart**: **Y-axis**: `iso_control`, **X-axis**: `Active Findings`. (This is the ISO 27001:2022 view.)
3. **Clustered column chart**: **X-axis**: `severity`, **Y-axis**: `Avg Resolution Time (Days)`.
4. **Cards**: `Overdue %`, `Unassigned Findings`, `Internet Exposed Findings`.
5. **Table**: `rule_title`, `severity`, `Active Findings`, `Accounts Affected`, sorted by `Active Findings` descending (recurring misconfigurations).

## Step 8: Save and screenshot

1. **File** → **Save as** → save in this folder as `Cloud_Posture_Dashboard.pbix`.
2. Go to page 1. Press **Windows key + Shift + S**, drag over the whole page, paste into **Paint** (Ctrl+V) → **File** → **Save as** → PNG → `powerbi/dashboard.png`. Repeat for page 2 as `powerbi/dashboard_page2.png`.
3. Follow `CHECKLIST.md` to switch on the "Dashboards" block in the root `README.md`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Resolved In Period` or `Open Backlog` is blank or wrong | Check the second relationship exists (dashed line) and the axis uses **DimDate** `year_month`. |
| Dates show as text | In Power Query set `detected_date`, `resolved_date` and `date` to **Date**. |
| Error "column not found" in a measure | Check table names are exactly `Findings` and `DimDate` (case-sensitive). |
| `Resolution Target Met %` looks too high | It only counts resolved findings, so `sla_met` is blank for active ones. That is correct. |
