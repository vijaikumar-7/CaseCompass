import os
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime

@dataclass
class Document:
    doc_id: str
    case_id: str
    filename: str
    doc_type: str = "Unknown"
    extracted_text: str = ""
    extraction_confidence: float = 0.0
    parsed_fields: Dict[str, Any] = field(default_factory=dict)
    source_evidence: Dict[str, Any] = field(default_factory=dict)
    detected_issues: List[str] = field(default_factory=list)
    uploaded_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class Case:
    case_id: str
    borrower_name: str = ""
    loan_number: str = ""
    property_address: str = ""
    hardship_reason: str = ""
    delinquency_amount: float = 0.0
    documents_received: List[str] = field(default_factory=list)
    required_docs_missing: List[str] = field(default_factory=list)
    completeness_score: float = 0.0
    extraction_confidence_avg: float = 0.0
    priority_score: float = 0.0
    priority_bucket: str = "Low"
    recommended_next_action: str = ""
    score_explanation: List[str] = field(default_factory=list)
    inconsistencies: List[Dict[str, str]] = field(default_factory=list)
    analyst_status: str = "New"
    analyst_notes: str = ""
    assigned_analyst: str = "Unassigned"
    received_date: str = field(default_factory=lambda: datetime.now().isoformat())
    case_age_days: int = 0
    sla_status: str = "Healthy"
    last_generated_request: str = ""
    last_reviewed_at: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class AuditEvent:
    event_id: str
    case_id: str
    event_type: str
    description: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

def safe_float(val) -> float:
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0
