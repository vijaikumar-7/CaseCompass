from typing import List, Dict, Any
from src.utils import Case, Document

def detect_inconsistencies(case: Case, docs: List[Document]) -> List[Dict[str, str]]:
    """
    Analyzes case data and extracted documents to find business-rule inconsistencies.
    Returns: List of dicts with 'field', 'severity', and 'description'.
    """
    issues = []
    
    # Property Address
    addresses = set()
    for doc in docs:
        if doc.parsed_fields.get("property_address"):
            addresses.add(str(doc.parsed_fields.get("property_address")).strip().lower())
            
    if len(addresses) > 1:
        issues.append({
            "field": "property_address",
            "severity": "Critical",
            "description": f"Found {len(addresses)} conflicting property addresses across submitted documents."
        })
        
    # Borrower Name mismatch
    names = set()
    for doc in docs:
        name = doc.parsed_fields.get("borrower_name")
        if name and str(name).strip():
            names.add(str(name).strip().lower())
            
    if len(names) > 1:
        issues.append({
            "field": "borrower_name",
            "severity": "Critical",
            "description": "Borrower name mismatch detected. Multiple names found across documents."
        })
        
    # Missing Loan Number when other fields are populated
    loan_nums = [doc.parsed_fields.get("loan_number") for doc in docs if doc.parsed_fields.get("loan_number")]
    if not loan_nums and docs:
        issues.append({
            "field": "loan_number",
            "severity": "Warning",
            "description": "No loan number detected in any submitted document."
        })
        
    # Duplicate doc types (e.g. multiple hardship letters)
    doc_type_counts = {}
    for doc in docs:
        dt = doc.doc_type
        if dt != "Unknown":
            doc_type_counts[dt] = doc_type_counts.get(dt, 0) + 1
            
    for dt, count in doc_type_counts.items():
        if count > 1:
            issues.append({
                "field": "document_upload",
                "severity": "Info",
                "description": f"Multiple documents classified as '{dt}' ({count} found)."
            })
            
    # Conflicting delinquency amounts
    delqs = set()
    for doc in docs:
        amt = doc.parsed_fields.get("delinquency_amount")
        if amt is not None and float(amt) > 0:
            delqs.add(float(amt))
            
    if len(delqs) > 1:
        issues.append({
            "field": "delinquency_amount",
            "severity": "Critical",
            "description": f"Conflicting delinquency amounts extracted: {', '.join(f'${d:,.2f}' for d in delqs)}"
        })
        
    # Low confidence anomaly
    low_conf_docs = [doc.filename for doc in docs if doc.extraction_confidence < 0.60]
    if low_conf_docs:
        issues.append({
            "field": "extraction_ocr",
            "severity": "Warning",
            "description": f"Very low OCR confidence on documents: {', '.join(low_conf_docs)}."
        })
        
    return issues
