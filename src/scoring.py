from src.utils import Case
from src.rules_manager import load_rules
from datetime import datetime

def score_case(case: Case) -> Case:
    """
    Calculates completeness_score, priority_score, priority_bucket, 
    recommended action, and textual explanations based on case data and dynamic rules.
    """
    rules = load_rules()
    req_docs = rules.get("required_documents", [])
    penalties = rules.get("completeness_penalties", {})
    weights = rules.get("priority_weights", {})
    thresholds = rules.get("thresholds", {})
    severe_kws = rules.get("severe_hardship_keywords", [])
    
    received = case.documents_received
    explanations = []
    
    # 1. Check Missing Docs
    missing = []
    has_income_proof = any(doc_type in ['Pay Stub / Income Proof', 'Tax Return'] for doc_type in received)
    
    for req in req_docs:
        if req == 'Pay Stub / Income Proof':
            if not has_income_proof:
                missing.append(req)
        else:
            if not any(req in doc_type for doc_type in received):
                missing.append(req)
                
    case.required_docs_missing = missing
    
    # 2. Completeness Score
    completeness = 100.0
    explanations.append("### Completeness Score:")
    for req in req_docs:
        if req in missing:
            pen = penalties.get(req, 0)
            completeness += pen
            explanations.append(f"- Missing {req.lower()}: {pen}")
        else:
            explanations.append(f"- {req} present: 0")
            
    if case.extraction_confidence_avg < thresholds.get("low_confidence_threshold", 0.70):
        completeness -= 10
        explanations.append(f"- Low overall packet confidence: -10")
        
    case.completeness_score = max(0.0, completeness)
    explanations.append(f"**Final Completeness Score: {int(case.completeness_score)}**")
    explanations.append("")
    
    # 3. Priority Score
    priority = float(weights.get("base_score", 20))
    explanations.append("### Priority Score:")
    reason_lower = str(case.hardship_reason).lower()
    
    if any(sev in reason_lower for sev in severe_kws): 
        boost = weights.get("severe_hardship_boost", 20)
        priority += boost
        explanations.append(f"- Severe hardship keyword detected: +{boost}")
        
    if case.delinquency_amount > thresholds.get("high_delinquency_amount", 5000):
        boost = weights.get("high_delinquency_boost", 20)
        priority += boost
        explanations.append(f"- Delinquency amount > ${thresholds.get('high_delinquency_amount', 5000):,}: +{boost}")
        
    if len(missing) > 1:
        boost = weights.get("missing_multiple_docs_boost", 20)
        priority += boost
        explanations.append(f"- Multiple required docs missing: +{boost}")
        
    if case.extraction_confidence_avg < thresholds.get("low_confidence_threshold", 0.60):
        boost = weights.get("low_confidence_boost", 10)
        priority += boost
        explanations.append(f"- Extraction confidence below threshold: +{boost}")
        
    if len(missing) == 0:
        red = weights.get("complete_packet_reduction", -10)
        priority += red
        explanations.append(f"- Packet complete and consistent: {red}")
        
    case.priority_score = max(0.0, min(100.0, priority))
    explanations.append(f"**Final Priority Score: {int(case.priority_score)}**")
    explanations.append("")
    
    # 4. priority Bucket
    if case.priority_score >= 70:
        case.priority_bucket = "High"
    elif case.priority_score >= 40:
        case.priority_bucket = "Medium"
    else:
        case.priority_bucket = "Low"
        
    # 5. Recommendation
    explanations.append("### Recommended Action:")
    if 'Hardship Letter' in missing:
        case.recommended_next_action = "Request hardship explanation"
        explanations.append("- Request hardship explanation")
    elif 'Pay Stub / Income Proof' in missing:
        case.recommended_next_action = "Request income documentation"
        explanations.append("- Request income documentation")
    elif 'Mortgage Statement' in missing:
        case.recommended_next_action = "Request current mortgage statement"
        explanations.append("- Request current mortgage statement")
    elif case.extraction_confidence_avg < thresholds.get("low_confidence_threshold", 0.70):
        case.recommended_next_action = "Manual review needed (low OCR confidence)"
        explanations.append("- Escalate for manual review")
    elif len(missing) == 0 and case.priority_bucket == "High":
        case.recommended_next_action = "Escalate for urgent analyst review"
        explanations.append("- Escalate for urgent analyst review")
    elif len(missing) == 0:
        case.recommended_next_action = "Proceed to full review"
        explanations.append("- Proceed to full review")
    else:
        case.recommended_next_action = f"Request missing docs: {', '.join(missing)}"
        explanations.append(f"- Request {', '.join(missing)}")
        
    case.score_explanation = explanations
    
    # 6. SLA and Aging calculate
    try:
        # received_date should be an ISO string 
        rec_dt = datetime.fromisoformat(case.received_date)
        delta = datetime.now() - rec_dt
        case.case_age_days = delta.days
    except Exception:
        case.case_age_days = 0
        
    sla = rules.get("sla_days", {"healthy_max": 2, "watch_max": 5})
    if case.case_age_days <= sla.get("healthy_max", 2):
        case.sla_status = "Healthy"
    elif case.case_age_days <= sla.get("watch_max", 5):
        case.sla_status = "Watch"
    else:
        case.sla_status = "Overdue"

    return case
