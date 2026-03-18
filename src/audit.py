import uuid
from datetime import datetime
from src.utils import AuditEvent
from src.storage import save_audit_event

def log_event(case_id: str, event_type: str, description: str):
    """
    Logs an audit event for a given case.
    """
    event = AuditEvent(
        event_id=str(uuid.uuid4()),
        case_id=case_id,
        event_type=event_type,
        description=description,
        timestamp=datetime.now().isoformat()
    )
    save_audit_event(event)
