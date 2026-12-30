# Windsor’s labour market in provincial context

[Explore the live dashboard](https://michaelmhzou.github.io/windsor-ontario-labour-market-analysis/) · [Tableau Public](https://public.tableau.com/app/profile/michael.zou5283/viz/Windsor-Labour-Portfolio/Windsorunemploymentgap) · [Open the two-page brief](report/analytical_briefing.pdf) · [Download Labour.pbix](powerbi/Labour.pbix) · [Get the latest project ZIP](powerbi/Labour.zip) · [Power BI guide](powerbi/README.md)

The [web dashboard](https://michaelmhzou.github.io/windsor-ontario-labour-market-analysis/) reads the validated observations from the main branch when opened. Select a rate, switch between annual and rolling estimates, and download the displayed history. If the feed is unavailable, a labelled December 2026 snapshot keeps the dashboard usable.

The **PBIX** opens directly in Power BI Desktop with December 2026 data loaded. The **ZIP** contains the editable project from the latest successful refresh. Extract it, open `Labour.pbip` and select **Home → Refresh**.

### Tableau Public · Windsor CMA and Ontario through November 2026

[Open all three Tableau dashboards](https://public.tableau.com/app/profile/michael.zou5283/viz/Windsor-Labour-Portfolio/Windsorunemploymentgap) · [Three-month averages](tableau/Labour-Rolling.png) · [Annual trends](tableau/Labour-Annual.png)

In September–November 2026, unemployment was **8.9% in Windsor CMA and 7.2% in Ontario**. The 1.7 percentage point gap was the largest of the 11 periods shown. Employment rates were 58.2% and 59.9%, respectively.

[![Unemployment gap by three-month period ending January to November 2026, with the two regional rates below](tableau/Labour-Gap.png)](https://public.tableau.com/app/profile/michael.zou5283/viz/Windsor-Labour-Portfolio/Windsorunemploymentgap)

**Try it.** Hover over a bar or a rate to highlight the same period in the other view. Select **2026-09** to see a 0.4 percentage point gap for July–September. Click blank chart space and set **Period** to **(All)** to restore the latest result. Use **Area** and **Period** on the trend tabs to narrow the comparison.

**How the KPI works.** For each period, Tableau subtracts Ontario's unemployment rate from Windsor CMA's using a separate conditional average for each geography. The card uses `{ EXCLUDE [Area] : MAX([Period]) }` to compare both rates for the latest selected period. Ontario includes Windsor CMA, so the rates are never added. Adjacent three-month windows share two months. The annual view keeps 2019–2025 estimates separate.

*Tableau uses a fixed Statistics Canada Labour Force Survey extract. See the source tables below. The repository refresh does not update Tableau Public.*

### Power BI report · December 2026 snapshot

[![Latest conditions for September–November 2026. Windsor CMA unemployment was 8.9% versus 7.2% in Ontario.](powerbi/desktop-2026-12/rolling.png)](powerbi/desktop-2026-12/rolling.png)

[View the annual trends page](powerbi/desktop-2026-12/annual.png) · [See the latest automated preview](powerbi/rolling.png)

The report images and PBIX preserve the December release. The estimates below update with GitHub Actions.

<!-- latest -->
## Latest estimates

**Sep 2026 – Nov 2026** · Seasonally adjusted three-month averages

| Area | Unemployment | Change from a year earlier | Employment rate | Participation |
|---|---:|---:|---:|---:|
| Ontario | 7.2% | -0.4 pp | 59.9% | 64.5% |
| Windsor CMA | 8.9% | +0.9 pp | 58.2% | 63.9% |

**Full year 2025** · Unemployment averaged 9.7% in Windsor CMA and 7.7% in Ontario.

[Monthly series](outputs/tables/rolling.csv) · [Annual series](outputs/tables/annual.csv) · [Refresh history](https://github.com/michaelmhzou/windsor-ontario-labour-market-analysis/actions/workflows/refresh.yml)

Changes are in percentage points (pp). The charts below follow the latest annual data. The December 2026 briefing and commentary remain fixed.
<!-- end latest -->

## December 2026 research brief

How did Windsor CMA compare with Ontario from 2019 to 2025? What changed in 2026?

[Read the two-page brief](report/analytical_briefing.pdf) · [Annual estimates](outputs/tables/annual.csv) · [Validation](outputs/validation_report.txt) · [AI assistance](AI-log.md)

Windsor recorded higher unemployment rates in every year. The gap widened from 0.7 points in 2019 to 2.0 in 2025, with a low of 0.6 in 2023. From 2023 to 2025, employment grew by 5,800 people while the labour force expanded by 15,900. A planner following employment alone would miss the accompanying increase in unemployment.

![Unemployment rates](outputs/figures/unemployment.png)

## Recovery depends on the measure

Employment exceeded 2019 levels in both areas in 2022. Ontario's employment rate had also recovered, while Windsor's took another year. By 2025 participation in Windsor had almost caught up with Ontario. Among labour force participants, a larger share remained unemployed.

![Employment and participation](outputs/figures/rates.png)

Over six years Windsor employment grew 14.7% against 13.7% for the population aged 15+. Ontario recorded 11.0% and 13.8%. Calculate spreads before rounding. Ontario includes Windsor. These are residents, not positions located within municipal limits.

![Growth since 2019](outputs/figures/growth.png)

## Separate 2026 update

[Rolling estimates](report/snapshot/tables/rolling_2026.csv) compare each 2026 window with the same months a year earlier. September–November unemployment rates were 8.9% in Windsor (+0.9 points) and 7.2% in Ontario (−0.4). Adjacent windows share two months. Do not average them into an annual estimate or treat them as independent. No significance tests or causal claims.

## Automatic updates

GitHub Actions checks the three tables on the 12th of each month at 09:30 Toronto time. Use Actions → Refresh labour market → Run workflow for an extra check. Failed checks leave GitHub's last successful outputs intact. A publication delay may leave the latest period unchanged. Each rolling comparison matches the same ending month one year earlier. Annual observations start in 2019 and monthly inputs in January 2025.

## Reproduce from the project root

Use Python 3.12–3.14 in a virtual environment. The snapshot was run with Python 3.14 for analysis and a separate Python environment for document creation. The commands below install both sets of dependencies together.

~~~sh
python -m pip install -r requirements.txt
python src/run.py
python src/brief.py
~~~

The dated briefing uses frozen tables and figures in report/snapshot. The annual and rolling outputs extend through the latest available periods. The original project ZIP includes the original archives. Git ignores raw data. Without local archives, run.py requests them automatically. Use --download only in a separate copy to obtain revised releases. If StatCan returns a browser validation page, open each table below, select Download options, CSV Download entire table and confirm the ZIP download. Place each original eight-digit -eng.zip archive in data/raw and rerun. Compare the hashes with [the original manifest](snapshot.txt). Unpacked CSV files are regenerated. The brief is a fixed edition with numeric checks. Review all prose and update checks for a new vintage. Word is an editable companion. Use the PDF for the intended pagination.

## Data and scope at the December 2026 baseline

Statistics Canada Labour Force Survey, downloaded 26 December 2026. Source notes are in each archive's metadata CSV. Data adapted under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence).

| Table | Available in snapshot | Selection |
|---|---|---|
| [14-10-0461-01](https://doi.org/10.25318/1410046101-eng) | 2011–2025 | Windsor, Ontario (2021S0503559), 2019–2025 |
| [14-10-0327-01](https://doi.org/10.25318/1410032701-eng) | 1976–2025 | Ontario (2021A000235), 2019–2025 |
| [14-10-0459-01](https://doi.org/10.25318/1410045901-eng) | Jan 2011–Nov 2026 | Both, Estimate, Seasonally adjusted, Jan 2025–Nov 2026 |

Both annual tables use Total - Gender and 15 years and over. The switch from sex to gender in 2022 does not split the total. Windsor CMA includes surrounding municipalities. The 2021 Standard Geographical Classification applies throughout this period. The rolling table covers ages 15+ without a demographic split. Seasonal factors can be revised. Use one vintage throughout. Local estimates can be more variable. Suppressed values and flags stop the build for review. Nothing is imputed.

## Walk through the calculations

1. [DuckDB SQL](sql/labour_market_analysis.sql) uses a common table expression (WITH) to name intermediate rows. UNION ALL BY NAME stacks files by column name and keeps duplicates visible for validation. PIVOT turns seven indicator rows into one record per region and period. Python checks uniqueness on the original long rows before accepting that result.
2. PARTITION BY restarts each series at the geography boundary. ORDER BY period makes LAG return the prior year. A blank 2019 change means there is no earlier observation in scope. FIRST_VALUE supplies the 2019 denominator. Each index equals 100 times the level divided by its baseline.
3. A self-join matches Windsor and Ontario for the same year. [Gaps](outputs/tables/gaps.csv) subtract Ontario from Windsor. ER, PR and UR denote employment, participation and unemployment rates. Changes in counts are thousands of people. Rate differences are percentage points. Growth spread is employment growth minus population growth in points.
4. [Python checks](src/run.py) reconcile counts within 0.1 thousand and rates within 0.05 points. The unemployed include available jobseekers and qualifying temporary layoffs or imminent job starts. The labour force includes employed and unemployed people. The population denominator covers the LFS working-age population.
5. Try 2025 by hand. Windsor had 238.1 thousand employed and 25.5 thousand unemployed. Their sum of 263.6 differs from the published 263.7 by 0.1 because counts round independently. Divide 25.5 by 263.7 for 9.7% unemployment. Divide 263.7 and 238.1 by 408.8 for 64.5% participation and 58.2% employment. Use the published denominator throughout.

[Processed observations](data/processed/observations.csv) preserve vector identifiers and quality fields. [Chart code](src/charts.py) renders the figures. [Brief code](src/brief.py) checks headline values against the tables before rendering.
