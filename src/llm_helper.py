import os
from openai import OpenAI

def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")

    return OpenAI(api_key=api_key)


def build_case_context(case_data, docs):
    doc_texts = []

    for d in docs:
        preview = (d.extracted_text or "")[:800]

        evidence_lines = []
        if d.source_evidence:
            for k, v in d.source_evidence.items():
                evidence_lines.append(
                    f"{k}: {v.get('value')} | {v.get('snippet')}"
                )

        doc_texts.append(f"""
Document: {d.doc_type}
Filename: {d.filename}
Confidence: {round(d.extraction_confidence * 100)}%

Evidence:
{chr(10).join(evidence_lines)}

Preview:
{preview}
""")

    context = f"""
CASE DATA
Borrower: {case_data.borrower_name}
Loan: {case_data.loan_number}
Address: {case_data.property_address}

Hardship: {case_data.hardship_reason}
Delinquency: {case_data.delinquency_amount}

Documents Received: {case_data.documents_received}
Missing Docs: {case_data.required_docs_missing}

Completeness Score: {case_data.completeness_score}
Priority Score: {case_data.priority_score}
Priority Bucket: {case_data.priority_bucket}

Recommended Action: {case_data.recommended_next_action}

SCORE EXPLANATION:
{chr(10).join(case_data.score_explanation or [])}

DOCUMENTS:
{chr(10).join(doc_texts)}
"""

    return context


def ask_packet(case_data, docs, question):
    client = get_client()
    context = build_case_context(case_data, docs)

    prompt = f"""
You are an AI assistant helping a mortgage analyst.

Use ONLY the data below. Do NOT invent anything.

{context}

Question:
{question}

Answer in this format:
1. Direct Answer
2. Why
3. Evidence
4. Uncertainty
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[{"role": "user", "content": prompt}],
    )

    return response.choices[0].message.content


def explain_decision(case_data, docs):
    client = get_client()
    context = build_case_context(case_data, docs)

    prompt = f"""
You are explaining a mortgage case decision.

Use ONLY the data below. Do NOT invent anything.

{context}

Explain clearly:

1. Case Summary
2. Why Priority is this level
3. Why Completeness is this level
4. Missing / Blocking items
5. Recommended next step
6. Any uncertainty
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[{"role": "user", "content": prompt}],
    )

    return response.choices[0].message.content