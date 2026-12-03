"""Profile a pinned NYC 311 CSV and report observed quality issues with examples."""
import json
import re
from pathlib import Path

import pandas as pd

from project_b.schema import REQUIRED_COLUMNS

EMAIL = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
PHONE = re.compile(r"\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b")
NAME = re.compile(r"\b(?:my name is|contact|attn:?|name:)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}\b")


def _examples(df, mask, columns, limit=5):
    if not mask.any():
        return []
    keep = [c for c in columns if c in df.columns]
    return df.loc[mask, keep].head(limit).fillna("").astype(str).to_dict(orient="records")


def profile(path):
    df = pd.read_csv(path, low_memory=False)
    missing = sorted(REQUIRED_COLUMNS - set(df.columns))
    issues = {}
    issues["missing_required_columns"] = {
        "count": len(missing), "columns": missing
    }

    if "unique_key" in df:
        dup = df.unique_key.duplicated(keep=False)
        issues["duplicate_unique_keys"] = {
            "count": int(dup.sum()),
            "examples": _examples(df, dup, ["unique_key", "created_date", "agency"])
        }

    if "created_date" in df:
        created = pd.to_datetime(df.created_date, errors="coerce", utc=True)
        parse_fail = created.isna() & df.created_date.notna()
        raw = df.created_date.dropna().astype(str)
        iso = raw.str.match(r"^\d{4}-\d{2}-\d{2}").sum()
        us = raw.str.match(r"^\d{2}/\d{2}/\d{4}").sum()
        issues["created_date_parse_failures"] = {
            "count": int(parse_fail.sum()),
            "examples": _examples(df, parse_fail, ["unique_key", "created_date"])
        }
        issues["mixed_created_date_formats"] = {
            "count": int(bool(iso and us)), "iso_rows": int(iso), "us_rows": int(us)
        }

    if {"created_date", "closed_date"} <= set(df.columns):
        created = pd.to_datetime(df.created_date, errors="coerce", utc=True)
        closed = pd.to_datetime(df.closed_date, errors="coerce", utc=True)
        bad = closed.notna() & created.notna() & (closed < created)
        issues["closed_before_created"] = {
            "count": int(bad.sum()),
            "examples": _examples(df, bad, ["unique_key", "created_date", "closed_date", "agency"])
        }

    for col in ("descriptor", "resolution_description"):
        if col not in df:
            continue
        values = df[col].fillna("").astype(str)
        pii = values.str.contains(EMAIL) | values.str.contains(PHONE) | values.str.contains(NAME)
        issues[f"possible_pii_{col}"] = {
            "count": int(pii.sum()),
            "examples": _examples(df, pii, ["unique_key", col])
        }

    if {"latitude", "longitude"} <= set(df.columns):
        lat = pd.to_numeric(df.latitude, errors="coerce")
        lon = pd.to_numeric(df.longitude, errors="coerce")
        swapped = lat.notna() & lon.notna() & (
            (lat.abs() > 90) | (lon.abs() > 180) |
            ((lat.abs().between(70, 75)) & (lon.abs().between(40, 46)))
        )
        issues["coordinate_range_or_swap_candidates"] = {
            "count": int(swapped.sum()),
            "examples": _examples(df, swapped, ["unique_key", "latitude", "longitude", "borough"])
        }

    if {"complaint_type", "descriptor"} <= set(df.columns):
        mismatch = (
            df.complaint_type.fillna("").astype(str).str.contains("Noise", case=False)
            & df.descriptor.fillna("").astype(str).str.contains("Pothole", case=False)
        )
        issues["known_complaint_descriptor_mismatch_candidates"] = {
            "count": int(mismatch.sum()),
            "examples": _examples(df, mismatch, ["unique_key", "complaint_type", "descriptor"])
        }

    if {"status", "resolution_description"} <= set(df.columns):
        conflict = (
            df.status.fillna("").astype(str).str.lower().eq("closed")
            & df.resolution_description.fillna("").astype(str).str.contains(
                "unresolved|no action taken", case=False, regex=True
            )
        )
        issues["known_status_resolution_conflict_candidates"] = {
            "count": int(conflict.sum()),
            "examples": _examples(df, conflict, ["unique_key", "status", "resolution_description"])
        }

    if {"borough", "incident_zip"} <= set(df.columns):
        z = df.incident_zip.fillna("").astype(str).str[:3]
        b = df.borough.fillna("").astype(str).str.upper()
        candidate = (
            (b.eq("MANHATTAN") & z.isin(["112", "103", "104", "110"])) |
            (b.eq("BROOKLYN") & z.isin(["100", "101", "102", "104", "105"]))
        )
        issues["zip_borough_heuristic_candidates"] = {
            "count": int(candidate.sum()),
            "examples": _examples(df, candidate, ["unique_key", "borough", "incident_zip"])
        }

    null_counts = df.isna().sum()
    out = {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "missing_required_columns": missing,
        "null_counts": {k: int(v) for k, v in null_counts.items()},
        "null_rates": {k: round(float(v / max(len(df), 1)), 6) for k, v in null_counts.items()},
        "issues": issues,
        "limitations": [
            "Semantic and ZIP/borough results are conservative heuristic candidates, not adjudicated truth.",
            "A candidate count is not a confirmed data-quality defect without review.",
            "The exact downloaded CSV and its manifest SHA-256 should be retained with submitted results."
        ]
    }
    return out


if __name__ == "__main__":
    import sys
    result = profile(sys.argv[1])
    print(json.dumps(result, indent=2))
    Path("project_b/data/profile.json").write_text(json.dumps(result, indent=2))
