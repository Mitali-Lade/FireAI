import pandas as pd

def detect_batch_anomalies(df:pd.DataFrame,baseline:dict|None=None)->list[dict]:
    alerts=[]; baseline=baseline or {}
    for col,expected in baseline.get("null_rates",{}).items():
        if col in df:
            if isinstance(expected,dict) and "agency" in df:
                for agency,group in df.groupby("agency",dropna=False):
                    observed=float(group[col].isna().mean()); base=float(expected.get(str(agency),0))
                    if observed>max(base*3,base+.02): alerts.append({"check":"null_rate_drift","column":col,"agency":str(agency),"observed":observed,"baseline":base,"detail":"Agency null rate exceeds baseline tolerance"})
            else:
                observed=float(df[col].isna().mean())
                if observed>max(expected*3,expected+.02): alerts.append({"check":"null_rate_drift","column":col,"observed":observed,"baseline":expected,"detail":"Null rate exceeds baseline tolerance"})
    for col,expected in baseline.get("category_rates",{}).items():
        if col in df:
            observed=df[col].fillna("<NULL>").value_counts(normalize=True).to_dict()
            changed=[k for k,v in observed.items() if abs(v-expected.get(k,0))>.25]
            if changed: alerts.append({"check":"category_distribution_drift","column":col,"categories":changed,"detail":"Category share shifted by >25 percentage points"})
    if "created_date" in df:
        raw=df.created_date.dropna().astype(str)
        parsed=pd.to_datetime(df.created_date,errors="coerce",utc=True)
        invalid=float(parsed.isna().mean())
        if invalid>.02: alerts.append({"check":"date_parse_rate","invalid_fraction":invalid,"detail":"More than 2% of dates are unparseable"})
        iso=int(raw.str.match(r"^\d{4}-\d{2}-\d{2}").sum())
        us=int(raw.str.match(r"^\d{2}/\d{2}/\d{4}").sum())
        if iso and us: alerts.append({"check":"date_format_switch","iso_rows":iso,"us_rows":us,"detail":"Multiple date formats detected in one batch"})
    return alerts
