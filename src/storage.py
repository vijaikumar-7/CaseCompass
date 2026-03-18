import sqlite3
import json
import logging
from typing import List, Optional, Dict
from src.utils import Case, Document, AuditEvent

DB_FILE = "modiflow.db"

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        
        # In this MVP upgrade, we drop and recreate the synthetic tables 
        # to ensure the schema matches our new enterprise data model.
        cursor.execute("DROP TABLE IF EXISTS cases")
        cursor.execute("DROP TABLE IF EXISTS documents")
        cursor.execute("DROP TABLE IF EXISTS audit_events")
        
        cursor.execute('''
        CREATE TABLE cases (
            case_id TEXT PRIMARY KEY,
            borrower_name TEXT,
            loan_number TEXT,
            property_address TEXT,
            hardship_reason TEXT,
            delinquency_amount REAL,
            documents_received TEXT,
            required_docs_missing TEXT,
            completeness_score REAL,
            extraction_confidence_avg REAL,
            priority_score REAL,
            priority_bucket TEXT,
            recommended_next_action TEXT,
            score_explanation TEXT,
            inconsistencies TEXT,
            analyst_status TEXT,
            analyst_notes TEXT,
            assigned_analyst TEXT,
            received_date TEXT,
            case_age_days INTEGER,
            sla_status TEXT,
            last_generated_request TEXT,
            last_reviewed_at TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        ''')

        cursor.execute('''
        CREATE TABLE documents (
            doc_id TEXT PRIMARY KEY,
            case_id TEXT,
            filename TEXT,
            doc_type TEXT,
            extracted_text TEXT,
            extraction_confidence REAL,
            parsed_fields TEXT,
            source_evidence TEXT,
            detected_issues TEXT,
            uploaded_at TEXT
        )
        ''')

        cursor.execute('''
        CREATE TABLE audit_events (
            event_id TEXT PRIMARY KEY,
            case_id TEXT,
            event_type TEXT,
            description TEXT,
            timestamp TEXT
        )
        ''')
        conn.commit()

def save_case(case: Case):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO cases VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 
                ?, ?, ?, ?, ?
            )
        ''', (
            case.case_id,
            case.borrower_name,
            case.loan_number,
            case.property_address,
            case.hardship_reason,
            case.delinquency_amount,
            json.dumps(case.documents_received),
            json.dumps(case.required_docs_missing),
            case.completeness_score,
            case.extraction_confidence_avg,
            case.priority_score,
            case.priority_bucket,
            case.recommended_next_action,
            json.dumps(case.score_explanation),
            json.dumps(case.inconsistencies),
            case.analyst_status,
            case.analyst_notes,
            case.assigned_analyst,
            case.received_date,
            case.case_age_days,
            case.sla_status,
            case.last_generated_request,
            case.last_reviewed_at,
            case.created_at,
            case.updated_at
        ))
        conn.commit()

def get_case(case_id: str) -> Optional[Case]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cases WHERE case_id = ?', (case_id,))
        row = cursor.fetchone()
        if row:
            return Case(
                case_id=row['case_id'],
                borrower_name=row['borrower_name'],
                loan_number=row['loan_number'],
                property_address=row['property_address'],
                hardship_reason=row['hardship_reason'],
                delinquency_amount=row['delinquency_amount'],
                documents_received=json.loads(row['documents_received'] or '[]'),
                required_docs_missing=json.loads(row['required_docs_missing'] or '[]'),
                completeness_score=row['completeness_score'],
                extraction_confidence_avg=row['extraction_confidence_avg'],
                priority_score=row['priority_score'],
                priority_bucket=row['priority_bucket'],
                recommended_next_action=row['recommended_next_action'],
                score_explanation=json.loads(row['score_explanation'] or '[]'),
                inconsistencies=json.loads(row['inconsistencies'] or '[]'),
                analyst_status=row['analyst_status'],
                analyst_notes=row['analyst_notes'],
                assigned_analyst=row['assigned_analyst'],
                received_date=row['received_date'],
                case_age_days=row['case_age_days'],
                sla_status=row['sla_status'],
                last_generated_request=row['last_generated_request'],
                last_reviewed_at=row['last_reviewed_at'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
    return None

def get_all_cases() -> List[Case]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cases')
        rows = cursor.fetchall()
        cases = []
        for row in rows:
            cases.append(Case(
                case_id=row['case_id'],
                borrower_name=row['borrower_name'],
                loan_number=row['loan_number'],
                property_address=row['property_address'],
                hardship_reason=row['hardship_reason'],
                delinquency_amount=row['delinquency_amount'],
                documents_received=json.loads(row['documents_received'] or '[]'),
                required_docs_missing=json.loads(row['required_docs_missing'] or '[]'),
                completeness_score=row['completeness_score'],
                extraction_confidence_avg=row['extraction_confidence_avg'],
                priority_score=row['priority_score'],
                priority_bucket=row['priority_bucket'],
                recommended_next_action=row['recommended_next_action'],
                score_explanation=json.loads(row['score_explanation'] or '[]'),
                inconsistencies=json.loads(row['inconsistencies'] or '[]'),
                analyst_status=row['analyst_status'],
                analyst_notes=row['analyst_notes'],
                assigned_analyst=row['assigned_analyst'],
                received_date=row['received_date'],
                case_age_days=row['case_age_days'],
                sla_status=row['sla_status'],
                last_generated_request=row['last_generated_request'],
                last_reviewed_at=row['last_reviewed_at'],
                created_at=row['created_at'],
                updated_at=row['updated_at']
            ))
        return cases

def save_document(doc: Document):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO documents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            doc.doc_id,
            doc.case_id,
            doc.filename,
            doc.doc_type,
            doc.extracted_text,
            doc.extraction_confidence,
            json.dumps(doc.parsed_fields),
            json.dumps(doc.source_evidence),
            json.dumps(doc.detected_issues),
            doc.uploaded_at
        ))
        conn.commit()

def get_documents_for_case(case_id: str) -> List[Document]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM documents WHERE case_id = ?', (case_id,))
        rows = cursor.fetchall()
        docs = []
        for row in rows:
            docs.append(Document(
                doc_id=row['doc_id'],
                case_id=row['case_id'],
                filename=row['filename'],
                doc_type=row['doc_type'],
                extracted_text=row['extracted_text'],
                extraction_confidence=row['extraction_confidence'],
                parsed_fields=json.loads(row['parsed_fields'] or '{}'),
                source_evidence=json.loads(row['source_evidence'] or '{}'),
                detected_issues=json.loads(row['detected_issues'] or '[]'),
                uploaded_at=row['uploaded_at']
            ))
        return docs

def save_audit_event(event: AuditEvent):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO audit_events VALUES (?, ?, ?, ?, ?)
        ''', (
            event.event_id,
            event.case_id,
            event.event_type,
            event.description,
            event.timestamp
        ))
        conn.commit()

def get_audit_trail(case_id: str) -> List[AuditEvent]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM audit_events WHERE case_id = ? ORDER BY timestamp ASC', (case_id,))
        rows = cursor.fetchall()
        events = []
        for row in rows:
            events.append(AuditEvent(
                event_id=row['event_id'],
                case_id=row['case_id'],
                event_type=row['event_type'],
                description=row['description'],
                timestamp=row['timestamp']
            ))
        return events

def clear_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM cases')
        cursor.execute('DELETE FROM documents')
        cursor.execute('DELETE FROM audit_events')
        conn.commit()

# Run initialization on import
init_db()
