"""Download a reproducible 2023 slice from NYC Open Data Socrata API."""
import hashlib,json,os
from datetime import datetime,timezone
from pathlib import Path
import httpx,pandas as pd
DATASET="erm2-nwe9"
URL=f"https://data.cityofnewyork.us/resource/{DATASET}.json"
SELECT="unique_key,created_date,closed_date,agency,complaint_type,descriptor,status,resolution_description,borough,incident_zip,latitude,longitude"

def download_2023(output="project_b/data/nyc_311_2023.csv",limit=50000):
    params={"$select":SELECT,"$where":"created_date >= '2023-01-01T00:00:00' AND created_date < '2024-01-01T00:00:00'","$limit":limit,"$order":"created_date,unique_key"}
    rows=[]; offset=0
    with httpx.Client(timeout=120,headers={"User-Agent":"rules-vs-llms-research/1.0"}) as c:
        while True:
            page=dict(params);page["$offset"]=offset
            r=c.get(URL,params=page);r.raise_for_status(); batch=r.json();rows.extend(batch)
            if len(batch)<limit: break
            offset+=limit
    df=pd.DataFrame(rows); path=Path(output);path.parent.mkdir(parents=True,exist_ok=True);df.to_csv(path,index=False)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    manifest={"dataset":DATASET,"query":params,"retrieved_at":datetime.now(timezone.utc).isoformat(),"rows":len(df),"sha256":digest,"output":str(path)}
    path.with_suffix(".manifest.json").write_text(json.dumps(manifest,indent=2))
    return manifest
if __name__=="__main__": print(download_2023())
