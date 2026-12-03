import pandas as pd

def inject(df: pd.DataFrame, problem: str, rate: float=.01, seed: int=7) -> pd.DataFrame:
    """Return a corrupted copy. Use deterministic seed for repeatable detector evaluation."""
    out=df.copy(deep=True); n=max(1,int(len(out)*rate)); sample=out.sample(n=min(n,len(out)),random_state=seed).index
    if problem=="null_spike" and "agency" in out:
        agency=out.agency.value_counts().index[0]
        agency_idx=out.index[out.agency.eq(agency)]
        sample=out.loc[agency_idx].sample(n=max(1,int(len(agency_idx)*rate)),random_state=seed).index
    if problem=="exact_duplicates": out=pd.concat([out,out.loc[sample]],ignore_index=True)
    elif problem=="near_duplicates":
        dup=out.loc[sample].copy(); dup["created_date"]=pd.to_datetime(dup.created_date,errors="coerce")+pd.Timedelta(minutes=2); dup["unique_key"]=dup["unique_key"].astype(str)+"-near"; out=pd.concat([out,dup],ignore_index=True)
    elif problem=="lat_lon_swapped": out.loc[sample,["latitude","longitude"]]=out.loc[sample,["longitude","latitude"]].to_numpy()
    elif problem=="closed_before_created":
        # Keep the output compatible with datasets whose timestamp columns use
        # pandas StringDtype (including pandas versions that infer dtype="str").
        earlier = (pd.to_datetime(out.loc[sample, "created_date"], errors="coerce")
                   - pd.Timedelta(days=1))
        out.loc[sample, "closed_date"] = earlier.dt.strftime("%Y-%m-%d %H:%M:%S")
    elif problem=="null_spike": out.loc[sample,"descriptor"]=None
    elif problem=="type_change": out["latitude"]=out.latitude.astype(str)
    elif problem=="date_format_switch":
        half=out.index[len(out)//2:]; parsed=pd.to_datetime(out.loc[half,"created_date"],errors="coerce"); out.loc[half,"created_date"]=parsed.dt.strftime("%m/%d/%Y %H:%M:%S")
    elif problem=="drop_column": out=out.drop(columns=["descriptor"])
    elif problem=="rename_column": out=out.rename(columns={"descriptor":"problem_detail"})
    elif problem=="pii_text": out.loc[sample,"resolution_description"]="Please call me at 212-555-0199 or email user@example.com"
    elif problem=="status_resolution_conflict": out.loc[sample,"resolution_description"]="Issue remains unresolved; no action taken"; out.loc[sample,"status"]="Closed"
    elif problem=="zip_borough_mismatch": out.loc[sample,"borough"]="MANHATTAN"; out.loc[sample,"incident_zip"]="11201"
    elif problem=="complaint_descriptor_mismatch": out.loc[sample,"complaint_type"]="Noise - Residential"; out.loc[sample,"descriptor"]="Pothole"
    else: raise ValueError(f"Unknown problem: {problem}")
    return out
