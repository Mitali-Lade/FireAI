import pandas as pd,pytest
from project_b.injector import inject
from project_b.detectors.rules import detect
from project_b.detectors.statistical import detect_batch_anomalies

@pytest.fixture
def sample():
 return pd.DataFrame([{"unique_key":str(i),"created_date":f"2023-01-{i+1:02d} 10:00:00","closed_date":f"2023-01-{i+2:02d} 10:00:00","agency":"NYPD","complaint_type":"Noise - Residential","descriptor":"Loud Music/Party","status":"Closed","resolution_description":"The police responded and closed the incident","borough":"BROOKLYN","incident_zip":"11201","latitude":40.7+i*.001,"longitude":-73.9} for i in range(10)])
@pytest.mark.parametrize("problem",["drop_column","rename_column","type_change","date_format_switch","lat_lon_swapped","exact_duplicates","near_duplicates","null_spike","closed_before_created","zip_borough_mismatch","complaint_descriptor_mismatch","status_resolution_conflict","pii_text"])
def test_injector_is_repeatable(sample,problem):
 a=inject(sample,problem,.2,11);b=inject(sample,problem,.2,11)
 assert a.equals(b)
 assert len(a)>=len(sample)
def test_rules_detect_common_corruption(sample):
 for problem in ["closed_before_created","lat_lon_swapped","pii_text","complaint_descriptor_mismatch","status_resolution_conflict","drop_column","rename_column"]:
  alerts=detect(inject(sample,problem,.2,11))
  assert alerts,problem
def test_stats_detect_null_spike(sample):
 df=inject(sample,"null_spike",.8)
 assert detect_batch_anomalies(df,{"null_rates":{"descriptor":0.0}})
