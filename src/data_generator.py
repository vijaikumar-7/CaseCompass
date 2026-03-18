import os
import random
import uuid
import json
from datetime import datetime
from faker import Faker
from src.utils import Case, Document, AuditEvent
from src.storage import save_case, save_document, save_audit_event
from src.classifier import classify_document
from src.extractor import extract_fields
from src.scoring import score_case
from src.audit import log_event

fake = Faker()

def generate_random_documents(case_id: str, case_scenario: str) -> list[Document]:
    docs = []
    
    # Decide what documents to include based on scenario
    doc_types = []
    if case_scenario == 'complete_high_risk':
        doc_types = ['Hardship Letter', 'Pay Stub', 'Mortgage Statement', 'Drivers License', 'Hospital Bill']
    elif case_scenario == 'missing_income':
        doc_types = ['Hardship Letter', 'Mortgage Statement', 'Passport']
    elif case_scenario == 'missing_hardship':
        doc_types = ['Pay Stub', 'Mortgage Statement', 'Government ID']
    elif case_scenario == 'complete_low_risk':
        doc_types = ['Hardship Letter', 'W2 Tax Return', 'Bank Statement', 'Drivers License', 'Mortgage Statement']
    else: # random
        pool = ['Hardship Letter', 'Pay Stub', 'Tax Return', 'Mortgage Statement', 'Bank Statement', 'Government ID', 'Utility Bill']
        doc_types = random.sample(pool, k=random.randint(2, 5))
        
    for dt in doc_types:
        filename = f"{dt.replace(' ', '_').lower()}_{random.randint(100, 999)}.pdf"
        
        doc_id = str(uuid.uuid4())
        
        # Fake extracted text depending on dt
        text = ""
        if 'Hardship' in dt:
            text = f"To whom it may concern,\nI am writing to request a modification. I recently experienced {fake.sentence()}.\nBorrower: {fake.name()}"
            if case_scenario == 'complete_high_risk':
                text = "I am requesting a modification due to severe JOB LOSS and medical emergencies. I cannot pay my past due amount of $8000. Name: " + fake.name()
        elif 'Pay' in dt or 'Tax' in dt:
            text = f"Gross Income: ${random.randint(1000, 6000)}\nNet Pay: ${random.randint(800, 5000)}"
        elif 'Mortgage' in dt:
            text = f"Mortgage Statement\nLoan Number: {fake.bban()}\nPast Due: ${random.randint(500, 10000)}\nProperty Address: {fake.address()}"
        elif 'ID' in dt or 'License' in dt or 'Passport' in dt:
            text = f"Driver License\nName: {fake.name()}\nDOB: {fake.date_of_birth()}"
        else:
            text = f"Standard document text for {dt}. Address: {fake.address()}."
            
        doc = Document(
            doc_id=doc_id,
            case_id=case_id,
            filename=filename,
            doc_type="Unknown", # Will be classified later
            extracted_text=text,
            extraction_confidence=round(random.uniform(0.7, 0.99), 2),
            uploaded_at=datetime.now().isoformat()
        )
        docs.append(doc)
        
    return docs

def process_synthetic_case(case_scenario: str) -> Case:
    case_id = str(uuid.uuid4())
    raw_docs = generate_random_documents(case_id, case_scenario)
    
    # Initialize Case
    case = Case(
        case_id=case_id,
        analyst_status="New"
    )
    
    docs_received = set()
    total_conf = 0
    all_fields = {}
    
    log_event(case_id, "CASE_CREATED", f"System generated synthetic case for scenario: {case_scenario}")
    
    for doc in raw_docs:
        # Classify
        doc.doc_type = classify_document(doc.filename, doc.extracted_text)
        docs_received.add(doc.doc_type)
        log_event(case_id, "DOC_CLASSIFIED", f"Classified {doc.filename} as {doc.doc_type}")
        
        # Extract
        extracted, evidence = extract_fields(doc.extracted_text, doc.doc_type)
        doc.parsed_fields = extracted
        doc.source_evidence = evidence
        log_event(case_id, "FIELDS_EXTRACTED", f"Extracted {len(extracted)} fields from {doc.filename}")
        
        # Merge fields into case (naive merge)
        for k, v in extracted.items():
            all_fields[k] = v
            
        total_conf += doc.extraction_confidence
        save_document(doc)
        
    # Populate Case
    case.documents_received = list(docs_received)
    case.extraction_confidence_avg = total_conf / len(raw_docs) if raw_docs else 0.0
    
    case.borrower_name = all_fields.get('borrower_name', fake.name())
    case.loan_number = all_fields.get('loan_number', fake.bban())
    case.property_address = all_fields.get('property_address', fake.address().replace('\n', ', '))
    case.hardship_reason = all_fields.get('hardship_reason', "Unknown")
    case.delinquency_amount = float(all_fields.get('delinquency_amount', random.randint(500, 10000)))
    
    from src.inconsistency import detect_inconsistencies
    case.inconsistencies = detect_inconsistencies(case, raw_docs)
    
    # Score Case
    case = score_case(case)
    log_event(case_id, "CASE_SCORED", f"Generated Completeness: {case.completeness_score}, Priority: {case.priority_score} ({case.priority_bucket})")
    
    save_case(case)
    return case

def generate_demo_data(num_cases: int = 15):
    scenarios = ['complete_high_risk'] * 3 + ['missing_income'] * 4 + ['missing_hardship'] * 3 + ['complete_low_risk'] * 5
    random.shuffle(scenarios)
    for i in range(min(num_cases, len(scenarios))):
        process_synthetic_case(scenarios[i])
