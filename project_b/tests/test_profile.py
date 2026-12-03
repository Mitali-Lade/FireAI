import pandas as pd
from project_b.profile import profile


def test_profile_reports_observed_counts_and_examples(tmp_path):
    df = pd.DataFrame([
        {
            "unique_key": "1", "created_date": "2023-01-02 10:00:00",
            "closed_date": "2023-01-01 10:00:00", "agency": "NYPD",
            "complaint_type": "Noise - Residential", "descriptor": "Pothole",
            "status": "Closed", "resolution_description": "Call 212-555-0199",
            "borough": "MANHATTAN", "incident_zip": "11201",
            "latitude": 40.7, "longitude": -73.9,
        },
        {
            "unique_key": "1", "created_date": "2023-01-02 10:00:00",
            "closed_date": "2023-01-03 10:00:00", "agency": "NYPD",
            "complaint_type": "Noise - Residential", "descriptor": "Loud Music",
            "status": "Closed", "resolution_description": "Resolved",
            "borough": "BROOKLYN", "incident_zip": "11201",
            "latitude": 40.7, "longitude": -73.9,
        },
    ])
    path = tmp_path / "sample.csv"
    df.to_csv(path, index=False)
    result = profile(path)
    assert result["rows"] == 2
    assert result["issues"]["duplicate_unique_keys"]["count"] == 2
    assert result["issues"]["closed_before_created"]["count"] == 1
    assert result["issues"]["possible_pii_resolution_description"]["count"] == 1
    assert result["issues"]["known_complaint_descriptor_mismatch_candidates"]["count"] == 1
    assert result["issues"]["zip_borough_heuristic_candidates"]["count"] == 1
