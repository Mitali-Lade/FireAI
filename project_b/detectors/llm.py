"""Optional Gemini semantic review. Sends only prefiltered, minimized rows."""
import json,os,re
import pandas as pd
from dotenv import load_dotenv
load_dotenv()

def review_semantic_alerts(alerts,df,client=None):
    if not alerts:return []
    if client is None:
        from google import genai
        client=genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    cols=[c for c in ["complaint_type","descriptor","status","resolution_description"] if c in df]
    mask=pd.Series(False,index=df.index)
    if {"complaint_type","descriptor"}<=set(df):
        mask |= df.complaint_type.fillna("").str.contains("Noise",case=False) & df.descriptor.fillna("").str.contains("Pothole",case=False)
    if {"status","resolution_description"}<=set(df):
        mask |= df.status.fillna("").str.lower().eq("closed") & df.resolution_description.fillna("").str.contains("unresolved|no action taken",case=False,regex=True)
    candidates=df.loc[mask,cols].head(20).fillna("")
    sample=[]
    for row_id,row in candidates.iterrows():
        record={"source_row_index":str(row_id),**row.to_dict()}
        for field in ("descriptor","resolution_description"):
            if field in record:
                value=str(record[field])
                value=re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}","[EMAIL_REDACTED]",value,flags=re.I)
                value=re.sub(r"\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b","[PHONE_REDACTED]",value)
                value=re.sub(r"\b(?:my name is|contact|name:)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}\b","[NAME_REDACTED]",value,flags=re.I)
                record[field]=value
        sample.append(record)
    prompt="Review these NYC 311 semantic consistency candidates. Return JSON array with source_row_index, is_inconsistent, rationale, confidence. Do not infer personal data. Candidates="+json.dumps(sample)
    res=client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-3.8-flash"),contents=prompt,config={"response_mime_type":"application/json"})
    return json.loads(res.text)

PROBLEM_GUIDANCE={
 "schema":"Check whether required fields are missing or renamed. Use only column names and sample structure.",
 "type_change":"Check whether declared numeric/date fields have arrived as strings or incompatible types.",
 "date_format_switch":"Check whether timestamps in this batch use inconsistent formats.",
 "lat_lon_swapped":"Check whether latitude/longitude values appear swapped for NYC geography.",
 "exact_duplicates":"Check whether records are exact duplicates.",
 "near_duplicates":"Check whether records likely represent the same request with small timestamp/text changes.",
 "null_spike":"Check whether one agency has an unusual concentration of missing values.",
 "closed_before_created":"Check whether any closed timestamp precedes created timestamp.",
 "zip_borough_mismatch":"Check whether ZIP and borough appear geographically inconsistent.",
 "complaint_descriptor_mismatch":"Check semantic consistency between complaint type and descriptor.",
 "status_resolution_conflict":"Check whether status contradicts resolution description.",
 "pii_text":"Do not inspect raw PII. This check is intentionally disabled for LLM; use deterministic DLP rules."
}

def review_batch_with_llm(df,problem:str,client=None):
    """Generic experimental batch reviewer. PII problem is deliberately refused."""
    if problem not in PROBLEM_GUIDANCE: raise ValueError(f"Unknown problem: {problem}")
    if problem=="pii_text": raise ValueError("PII detection must remain in deterministic DLP; raw PII is never sent to Gemini")
    if client is None:
        from google import genai
        key=os.getenv("GEMINI_API_KEY")
        if not key: raise RuntimeError("Set GEMINI_API_KEY to run LLM review")
        client=genai.Client(api_key=key)
    cols=list(df.columns)
    sample=df.head(20).fillna("").to_dict(orient="records")
    for row in sample:
        for field in ("descriptor","resolution_description"):
            if field in row:
                value=str(row[field])
                value=re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}","[EMAIL_REDACTED]",value,flags=re.I)
                value=re.sub(r"\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b","[PHONE_REDACTED]",value)
                value=re.sub(r"\b(?:my name is|contact|name:)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}\b","[NAME_REDACTED]",value,flags=re.I)
                row[field]=value
    prompt=("Act as an independent data-quality reviewer. Return JSON {detected:boolean, affected_row_indices:[], "
      "rationale:string, confidence:number}. Do not invent rows or facts. "
      f"Problem={problem}. Guidance={PROBLEM_GUIDANCE[problem]}. Columns={cols}. Sample={json.dumps(sample)}")
    response=client.models.generate_content(model=os.getenv("GEMINI_MODEL","gemini-3.8-flash"),contents=prompt,
      config={"response_mime_type":"application/json"})
    result=json.loads(response.text)
    usage=getattr(response,"usage_metadata",None)
    result["usage"]={"prompt_tokens":getattr(usage,"prompt_token_count",0) or 0,
      "output_tokens":getattr(usage,"candidates_token_count",0) or 0}
    result["detector"]="llm_batch_review"
    result["problem_type"]=problem
    return result
