"""Embed validated CSV rows into the portable Power BI source model."""
import csv
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "powerbi/Labour.SemanticModel/model.bim"
FIELDS = {"Population":"Population", "Labour force":"Workforce", "Employment":"Employed",
          "Unemployment":"Jobless", "Employment rate":"ER", "Participation rate":"PR",
          "Unemployment rate":"UR"}
AREAS = {"Windsor, Ontario":"Windsor CMA","Ontario":"Ontario"}

def sources():
    with (ROOT/"data/processed/observations.csv").open(encoding="utf-8-sig") as f:
        values = {}
        for row in csv.DictReader(f):
            key = row["period"], AREAS[row["region"]]
            item = values.setdefault(key,{})
            field = FIELDS[row["metric"]]
            if field in item:
                raise ValueError("Duplicate observation")
            item[field] = float(row["estimate"])
    result = {}
    for name,length in [("Annual",4),("Rolling",7)]:
        periods = sorted({p for p,_ in values if len(p)==length})
        facts, selectors = [], []
        for p in periods:
            d = date.fromisoformat(p+("-01-01" if length==4 else "-01"))
            stamp = f"#datetime({d.year},{d.month},1,0,0,0)"
            selectors.append("{"+stamp+"}")
            for area in AREAS.values():
                item = values[p,area]
                nums = [str(item[f]/100 if f in ("UR","PR","ER") else round(item[f]*1000)) for f in FIELDS.values()]
                facts.append("{"+",".join([stamp,json.dumps(area)]+nums)+"}")
        for table,rows,types in [(name,facts,", Area=text, Population=Int64.Type, Workforce=Int64.Type, Employed=Int64.Type, Jobless=Int64.Type, ER=number, PR=number, UR=number"),(name+"Pick",selectors,"")]:
            result[table] = ["#table(type table [Period=datetime"+types+"], {",",\n".join(rows), "})"]
    return result

if __name__ == "__main__":
    model=json.loads(MODEL.read_text(encoding="utf-8"))
    inputs=sources()
    for table in model["model"]["tables"]:
        table["partitions"][0]["source"]["expression"]=inputs.pop(table["name"])
    if inputs:
        raise ValueError("Model is missing tables")
    MODEL.write_text(json.dumps(model,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
