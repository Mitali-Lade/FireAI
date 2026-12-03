import re
import pandas as pd
from pandas.api.types import is_numeric_dtype, is_string_dtype
from project_b.schema import REQUIRED_COLUMNS
EMAIL=r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"
PHONE=r"\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b"
NAME=r"\b(?:my name is|contact|attn:?|name:)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}\b"

def detect(df:pd.DataFrame)->list[dict]:
    alerts=[]
    missing=REQUIRED_COLUMNS-set(df.columns)
    if missing: alerts.append({"check":"schema_missing_or_renamed","rows":len(df),"detail":f"Missing columns: {sorted(missing)}"})
    for col in ("latitude","longitude"):
        if col in df:
            nonnull=df[col].notna(); numeric=pd.to_numeric(df[col],errors="coerce")
            if (nonnull & numeric.isna()).any(): alerts.append({"check":"type_change","column":col,"rows":int((nonnull&numeric.isna()).sum()),"detail":"Non-numeric coordinate values"})
            elif nonnull.any() and is_string_dtype(df[col].dtype) and not is_numeric_dtype(df[col].dtype):
                alerts.append({"check":"type_change","column":col,"rows":int(nonnull.sum()),"detail":"Numeric field arrived with a string dtype"})
    if "created_date" in df:
        parsed=pd.to_datetime(df.created_date,errors="coerce",utc=True)
        if parsed.isna().any(): alerts.append({"check":"date_parse_failure","rows":int(parsed.isna().sum()),"detail":"Created date cannot be parsed"})
    if {"created_date","closed_date"}<=set(df.columns):
        c=pd.to_datetime(df.created_date,errors="coerce",utc=True); d=pd.to_datetime(df.closed_date,errors="coerce",utc=True)
        bad=d.notna()&c.notna()&(d<c)
        if bad.any(): alerts.append({"check":"closed_before_created","rows":int(bad.sum()),"detail":"Closed timestamp precedes created timestamp"})
    if {"latitude","longitude"}<=set(df.columns):
        lat=pd.to_numeric(df.latitude,errors="coerce"); lon=pd.to_numeric(df.longitude,errors="coerce")
        bad=lat.notna()&lon.notna()&((lat.abs()>90)|(lon.abs()>180)|((lat.abs().between(70,75))&(lon.abs().between(40,46))))
        if bad.any(): alerts.append({"check":"coordinate_range_or_swap","rows":int(bad.sum()),"detail":"Coordinates outside latitude/longitude ranges; possible swap"})
    if "unique_key" in df:
        dup=df.unique_key.duplicated(keep=False)
        if dup.any(): alerts.append({"check":"exact_or_key_duplicate","rows":int(dup.sum()),"detail":"Repeated unique_key"})
    if {"agency","complaint_type","descriptor","created_date"}<=set(df.columns):
        temp=df.copy(); temp["_ts"]=pd.to_datetime(temp.created_date,errors="coerce",utc=True)
        keys=[c for c in ("agency","complaint_type","descriptor","incident_zip") if c in temp]
        ordered=temp.dropna(subset=["_ts"]).sort_values("_ts")
        deltas=ordered.groupby(keys,dropna=False)["_ts"].diff().dt.total_seconds()
        near=int(deltas.between(0,300).sum())
        if near: alerts.append({"check":"near_duplicate_candidate","rows":near,"detail":"Same categorical signature within five minutes; review for near-duplicate"})
    for col in ("descriptor","resolution_description"):
        if col in df:
            s=df[col].fillna("").astype(str)
            pii=s.str.contains(EMAIL,case=False,regex=True)|s.str.contains(PHONE,case=False,regex=True)|s.str.contains(NAME,case=False,regex=True)
            if pii.any(): alerts.append({"check":"possible_pii","column":col,"rows":int(pii.sum()),"detail":"Email or phone-like pattern detected"})
    if {"complaint_type","descriptor"}<=set(df.columns):
        mismatch=(df.complaint_type.fillna("").str.contains("Noise",case=False)&df.descriptor.fillna("").str.contains("Pothole",case=False))
        if mismatch.any(): alerts.append({"check":"complaint_descriptor_mismatch","rows":int(mismatch.sum()),"detail":"Known incompatible Noise/Pothole pairing"})
    if {"status","resolution_description"}<=set(df.columns):
        contradiction=(df.status.fillna("").str.lower().eq("closed")&df.resolution_description.fillna("").str.contains("unresolved|no action taken",case=False,regex=True))
        if contradiction.any(): alerts.append({"check":"status_resolution_conflict","rows":int(contradiction.sum()),"detail":"Closed status conflicts with unresolved resolution text"})
    if {"borough","incident_zip"}<=set(df.columns):
        # Deliberately limited high-confidence ZIP prefixes; not a complete NYC ZIP reference table.
        z=df.incident_zip.fillna("").astype(str).str[:3]; b=df.borough.fillna("").str.upper()
        likely=(b.eq("MANHATTAN")&z.isin(["112","103","104","110"])) | (b.eq("BROOKLYN")&z.isin(["100","101","102","104","105"]))
        if likely.any(): alerts.append({"check":"zip_borough_mismatch_candidate","rows":int(likely.sum()),"detail":"ZIP prefix conflicts with borough heuristic; verify against authoritative ZIP reference"})
    return alerts
