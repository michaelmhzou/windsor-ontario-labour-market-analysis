# Windsor CMA and Ontario | Power BI

[Download the editable project](Labour.zip) · [Power Query and DAX](Labour.SemanticModel/model.bim) · [Source analysis](../README.md)

## Open the report

1. Download **Labour.zip** from the private GitHub repository using the download button. Extract the whole folder.
2. Open **Labour.pbip** in Power BI Desktop on Windows. Keep both neighbouring folders beside it. If prompted, enable Power BI Project support and restart Desktop.
3. Select **Home → Refresh** to load the included data. Use **File → Save As** to keep a PBIX copy. No login, raw data path or GitHub token is needed inside Power BI.

## Latest conditions

Select the last month of a three-month window. Clear the selection to see the latest period. Cards compare the unemployment rates, their difference and Windsor's employment and participation rates. The chart retains up to twelve windows. These seasonally adjusted averages overlap, so successive points share two months of data.

![Data preview of rolling estimates](rolling.png)

## Annual trends

Select a year to compare employment with population growth. Both Windsor series start at 100 in 2019. A line at 115 means growth of 15% from that series' own baseline. Compare 2020, 2023 and 2025 to explore the downturn, rebound and subsequent slowdown.

![Data preview of annual estimates](annual.png)

## How to read the figures

- The teal strip shows changes in counts from a year earlier. The last table column shows the change in the unemployment rate in percentage points. A blank means no comparable prior period is loaded. Separately rounded counts can differ by 100.
- Ontario includes Windsor CMA. Employment measures residents with work. Counts in the model are people. Published rates are converted from percentage units to fractions for Power BI.
- Annual and Rolling each have one row per area and period. AnnualPick and RollingPick are disconnected selector tables. MAX on the selector sets a cutoff, so earlier dates remain on the chart. Multiple selections use the latest. DAX filters by period and geography instead of summing rates.
- Example checks for the December 2026 vintage: 2023 annual unemployment was 6.2% in Windsor and 5.6% in Ontario. In 2025 the corresponding rates were 9.7% and 7.7%. For September–November 2026 they were 8.9% and 7.2%. Later revisions are possible.

## Refresh and verification

GitHub Actions rebuilds the embedded Power Query tables, previews and ZIP from the validated extract. Download the updated ZIP for new releases. Refresh in an existing offline copy only reloads that copy's data. The two previews are generated from the data in Python. They are illustrative, not Power BI screenshots. The monthly job does not publish to the Power BI service.

From the repository root, after running the analysis, run `python src/powerbi.py`, `python src/preview.py` and `python src/package_report.py`. The last step checks the report references and ZIP. Verify slicers and DAX in Power BI Desktop before distributing a saved PBIX.

Source: Statistics Canada Labour Force Survey, tables [14-10-0459-01](https://doi.org/10.25318/1410045901-eng), [14-10-0461-01](https://doi.org/10.25318/1410046101-eng) and [14-10-0327-01](https://doi.org/10.25318/1410032701-eng).