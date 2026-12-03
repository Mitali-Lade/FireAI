from .rules import detect
from .statistical import detect_batch_anomalies

def run(df,baseline=None,llm_review=None):
    rule_alerts=detect(df); stats=detect_batch_anomalies(df,baseline)
    semantic=[a for a in rule_alerts if a["check"] in {"complaint_descriptor_mismatch","status_resolution_conflict"}]
    llm_result=llm_review(semantic,df) if llm_review and semantic else []
    return {"rule_alerts":rule_alerts,"statistical_alerts":stats,"llm_review":llm_result}
