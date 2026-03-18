import json
from src.utils import Case

def generate_missing_doc_request(case: Case) -> str:
    """
    Generates a professional email template to request missing documents.
    """
    missing = case.required_docs_missing
    if not missing:
        return "All required documents are present. No action required."
        
    borrower_name = case.borrower_name if case.borrower_name and case.borrower_name != "Unknown" else "Borrower"
    
    reasons = {
        "Hardship Letter": "Explains your financial situation and the exact nature of your hardship.",
        "Pay Stub / Income Proof": "Verifies your present income to evaluate eligibility for modification programs.",
        "Mortgage Statement": "Confirms your current loan balance and delinquency status.",
        "Government ID": "Verifies identity to comply with regulatory security guidelines."
    }
    
    bullet_list = ""
    for req in missing:
        reason = reasons.get(req, "Required for standard processing.")
        bullet_list += f"- **{req}**: {reason}\n"
        
    template = f"""Subject: Additional Documents Required for Review - Case {case.case_id[:8]}

Dear {borrower_name},

We are processing your loss mitigation request. During our preliminary review, we identified that your application packet is incomplete. We require the following items to proceed:

{bullet_list}
Please submit the requested files at your earliest convenience to avoid delays in processing. If you have questions, please contact your designated analyst.

Thank you,
Loss Mitigation Operations
ModiFlow Servicing Team
"""
    return template

def export_case_json(case: Case) -> str:
    """
    Dumps the case to a formatted JSON string.
    """
    return json.dumps(case.__dict__, indent=4)

def export_case_report(case: Case) -> str:
    """
    Generates a flat text summary of the case for auditing and exports.
    """
    lines = [
        f"CASE REVIEW REPORT: {case.case_id}",
        "="*40,
        f"Borrower: {case.borrower_name}",
        f"Loan Number: {case.loan_number}",
        f"Address: {case.property_address}",
        f"Hardship Reason: {case.hardship_reason}",
        f"Delinquency Amount: ${case.delinquency_amount:,.2f}",
        "-"*40,
        "METRICS",
        f"Completeness Score: {case.completeness_score}",
        f"Priority Score: {case.priority_score} ({case.priority_bucket})",
        f"SLA Status: {case.sla_status} ({case.case_age_days} days open)",
        "-"*40,
        "WORKFLOW STATUS",
        f"Analyst Status: {case.analyst_status}",
        f"Assigned To: {case.assigned_analyst}",
        f"Missing Docs: {', '.join(case.required_docs_missing) if case.required_docs_missing else 'None'}",
        f"Recommendation: {case.recommended_next_action}",
        "-"*40,
        "INCONSISTENCIES / ISSUES",
    ]
    if case.inconsistencies:
        for iss in case.inconsistencies:
            lines.append(f"[{iss.get('severity', 'Note')}] {iss.get('description', '')}")
    else:
        lines.append("None Detected.")
        
    lines.append("-" * 40)
    lines.append("NOTES")
    lines.append(case.analyst_notes or "No notes provided.")
        
    return "\n".join(lines)
