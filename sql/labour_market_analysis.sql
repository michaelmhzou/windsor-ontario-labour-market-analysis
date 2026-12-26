CREATE TEMP TABLE selected AS
WITH source_rows AS (
    SELECT *, '14100461' AS source FROM read_csv('data/raw/14100461.csv',all_varchar=true)
    WHERE GEO='Windsor, Ontario'
    UNION ALL BY NAME
    SELECT *, '14100327' AS source FROM read_csv('data/raw/14100327.csv',all_varchar=true)
    WHERE GEO='Ontario'
    UNION ALL BY NAME
    SELECT *, '14100459' AS source FROM read_csv('data/raw/14100459.csv',all_varchar=true)
    WHERE GEO IN ('Ontario','Windsor, Ontario')
)
SELECT REF_DATE AS period, GEO AS region, DGUID, source, VECTOR,
       "Labour force characteristics" AS metric, UOM, SCALAR_FACTOR,
       STATUS,SYMBOL,TERMINATED, "VALUE"::DOUBLE AS estimate
FROM source_rows
WHERE ((Gender='Total - Gender' AND "Age group"='15 years and over'
        AND REF_DATE >= '2019' AND length(REF_DATE)=4)
    OR (Statistics='Estimate' AND "Data type"='Seasonally adjusted'
        AND REF_DATE >= '2025-01' AND length(REF_DATE)=7))
AND metric IN ('Population','Labour force','Employment','Unemployment',
               'Unemployment rate','Participation rate','Employment rate');
COPY (SELECT * FROM selected ORDER BY ALL) TO 'data/processed/observations.csv' (HEADER);
CREATE TEMP TABLE panel AS
PIVOT selected ON metric USING first(estimate) GROUP BY period,region;
COPY (
 WITH comparisons AS (
 SELECT a.period,a.region,a.* EXCLUDE(period,region),
  round(100*a.Employment/first_value(a.Employment) OVER w,4) AS employment_index,
  round(100*a.Population/first_value(a.Population) OVER w,4) AS population_index,
  round(a.Employment-lag(a.Employment) OVER w,1) AS employment_change,
  round(a.Population-lag(a.Population) OVER w,1) AS population_change,
  round(a."Labour force"-lag(a."Labour force") OVER w,1) AS labour_force_change,
  round(a.Unemployment-lag(a.Unemployment) OVER w,1) AS unemployment_change,
  round(a."Employment rate"-lag(a."Employment rate") OVER w,1) AS er_change_pp,
  round(a."Participation rate"-lag(a."Participation rate") OVER w,1) AS pr_change_pp,
  round(a."Unemployment rate"-lag(a."Unemployment rate") OVER w,1) AS ur_change_pp
 FROM panel a WHERE length(period)=4
 WINDOW w AS (PARTITION BY region ORDER BY period))
 SELECT *,round(employment_index-population_index,4) AS growth_spread_pp
 FROM comparisons ORDER BY region,period
) TO 'outputs/tables/annual.csv' (HEADER);
COPY (
 SELECT w.period,round(w."Unemployment rate"-o."Unemployment rate",1) AS ur_gap_pp,
 round(w."Employment rate"-o."Employment rate",1) AS er_gap_pp,
 round(w."Participation rate"-o."Participation rate",1) AS pr_gap_pp
 FROM panel w JOIN panel o USING(period)
 WHERE w.region='Windsor, Ontario' AND o.region='Ontario' AND length(w.period)=4
 ORDER BY period
) TO 'outputs/tables/gaps.csv' (HEADER);
COPY (SELECT a.*,round(a."Unemployment rate"-b."Unemployment rate",1) AS yoy_ur_pp
 FROM panel a JOIN panel b ON a.region=b.region AND b.period=CAST(CAST(left(a.period,4) AS INT)-1 AS VARCHAR)||right(a.period,3)
 WHERE length(a.period)=7 AND a.period >= '2026-01' ORDER BY a.period,a.region)
 TO 'outputs/tables/rolling.csv' (HEADER);
