import pandas as pd
from project_b.injector import inject
from project_b.detectors.rules import detect
from project_b.detectors.statistical import detect_batch_anomalies

def base():
 return pd.DataFrame([{"unique_key":str(i),"created_date":f"2023-01-{i+1:02d} 10:00:00","closed_date":f"2023-01-{i+2:02d} 10:00:00","agency":"NYPD","complaint_type":"Noise - Residential","descriptor":"Loud Music/Party","status":"Closed","resolution_description":"Resolved","borough":"BROOKLYN","incident_zip":"11201","latitude":40.7+i*.001,"longitude":-73.9} for i in range(10)])

def names(alerts): return {a["check"] for a in alerts}

def test_schema_corruption():
 for kind in ["drop_column","rename_column"]: assert "schema_missing_or_renamed" in names(detect(inject(base(),kind,.2)))
def test_type_and_coordinate_corruption():
 assert "type_change" in names(detect(inject(base(),"type_change",.2)))
 assert "coordinate_range_or_swap" in names(detect(inject(base(),"lat_lon_swapped",.2)))
def test_date_switch():
 assert "date_format_switch" in names(detect_batch_anomalies(inject(base(),"date_format_switch",.5)))
def test_duplicates():
 assert "exact_or_key_duplicate" in names(detect(inject(base(),"exact_duplicates",.2)))
 assert "near_duplicate_candidate" in names(detect(inject(base(),"near_duplicates",.2)))
def test_temporal_geo_semantic_privacy():
 for kind,expected in [("closed_before_created","closed_before_created"),("zip_borough_mismatch","zip_borough_mismatch_candidate"),("complaint_descriptor_mismatch","complaint_descriptor_mismatch"),("status_resolution_conflict","status_resolution_conflict"),("pii_text","possible_pii")]:
  assert expected in names(detect(inject(base(),kind,.2))),kind
def test_null_spike():
 assert detect_batch_anomalies(inject(base(),"null_spike",.8),{"null_rates":{"descriptor":0}})


def test_name_pii_pattern():
 df=base();df.loc[0,"resolution_description"]="My name is John Doe, please contact me"
 assert "possible_pii" in names(detect(df))

def test_llm_review_redacts_pii_before_send():
 from project_b.detectors.llm import review_semantic_alerts
 class Response: text='[]'
 class Models:
  seen=''
  def generate_content(self,**kwargs): self.seen=kwargs['contents'];return Response()
 class Client: pass
 client=Client();client.models=Models()
 df=base();df.loc[0,'complaint_type']='Noise - Residential';df.loc[0,'descriptor']='Pothole';df.loc[0,'resolution_description']='My name is John Doe call 212-555-0199 or test@example.com'
 review_semantic_alerts([{'check':'complaint_descriptor_mismatch'}],df,client)
 assert '[EMAIL_REDACTED]' in client.models.seen
 assert '[PHONE_REDACTED]' in client.models.seen
 assert '[NAME_REDACTED]' in client.models.seen
 assert 'John Doe' not in client.models.seen

def test_generic_llm_batch_redacts_pii():
 from project_b.detectors.llm import review_batch_with_llm
 class Response: text='{"detected":true,"affected_row_indices":[0],"rationale":"candidate","confidence":0.9}'
 class Models:
  seen=''
  def generate_content(self,**kwargs): self.seen=kwargs['contents'];return Response()
 class Client: pass
 client=Client();client.models=Models()
 df=base();df.loc[0,'resolution_description']='My name is Jane Doe; call 212-555-0101 or jane@example.com'
 result=review_batch_with_llm(df,'status_resolution_conflict',client)
 assert result['detected'] is True
 assert '[EMAIL_REDACTED]' in client.models.seen
 assert '[PHONE_REDACTED]' in client.models.seen
 assert '[NAME_REDACTED]' in client.models.seen
