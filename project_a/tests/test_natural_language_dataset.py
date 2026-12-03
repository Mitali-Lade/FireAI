import json

def test_exactly_50_plain_language_cases():
 cases=json.load(open("project_a/data/natural_language_cases.json",encoding="utf-8"))
 assert len(cases)==50
 assert any("Meri" in c["text"] or "Mera" in c["text"] for c in cases)
 assert any("don't know" in c["text"] or "no idea" in c["text"] for c in cases)
