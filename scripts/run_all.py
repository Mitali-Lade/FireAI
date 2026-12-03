from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from project_a.tax_engine.models import TaxInput
from project_a.tax_engine.calculator import compare
from project_b.injector import inject
from project_b.detectors.hybrid import run
import pandas as pd

x=TaxInput(annual_salary=1800000,financial_year="2024-25",age=30)
print("PROJECT A demo:",compare(x))
rows=[{"unique_key":str(i),"created_date":f"2023-01-{i+1:02d}","closed_date":f"2023-01-{i+2:02d}","agency":"NYPD","complaint_type":"Noise - Residential","descriptor":"Loud Music/Party","status":"Closed","resolution_description":"Resolved","borough":"BROOKLYN","incident_zip":"11201","latitude":40.7,"longitude":-73.9} for i in range(10)]
df=inject(pd.DataFrame(rows),"pii_text",.2)
print("PROJECT B demo:",run(df))
