# ModiFlow AI — Business Analysis

## 1. Executive Summary
ModiFlow AI is an intelligent intake copilot designed to streamline the loan modification application process. By adopting AI-driven document classification and data extraction, mortgage servicing teams can automate the initial triage of borrower packets, significantly reducing manual review times, catching missing documents early, and ensuring high-risk or urgent cases are prioritized immediately. 

This platform transforms an opaque, slow process into a fast, transparent workflow.

## 2. Problem Statement
Loan modification intake is overwhelmingly manual, repetitive, and error-prone. Loss mitigation analysts receive disjointed packets of documents (hardship letters, pay stubs, bank statements, tax returns) and must manually categorise, verify, and identify missing components. This leads to bottlenecks, delayed resolutions for distressed borrowers, and an increased risk of compliance violations or missed Service Level Agreements (SLAs).

## 3. Stakeholders
- **Loss Mitigation Analyst**: End-user who reviews borrower packets and makes next-step recommendations.
- **Operations Manager**: Oversees queue health, SLAs, and team throughput. 
- **Compliance / QC Analyst**: Monitors the accuracy of decisions, adherence to policy, and audit trails.
- **Borrower Support Team**: Communicates the status and required next steps to the borrower.

## 4. Current As-Is Process
1. Borrower submits a packet via email, portal, or mail.
2. Intake team manually opens each file.
3. Analyst identifies document types, typing the data manually into the servicing system.
4. Analyst cross-checks the items against a checklist.
5. If items are missing, the analyst holds the case and sends a request for more information.
6. The packet remains in pending status until the cycle repeats.
*(Average Intake Time: 25-40 minutes per packet)*

## 5. Future To-Be Process (With ModiFlow AI)
1. Borrower submits packet.
2. ModiFlow AI automatically captures, categorises, and extracts text.
3. The system assesses completeness and assigns a Priority Risk Score based on business rules.
4. The system recommends the next action (e.g., "Request missing payload" or "Proceed to review").
5. The Analyst reviews the AI’s summary on a single dashboard, verifies the flagged issues, and clicks to approve.
*(Estimated Intake Time: 10 minutes per packet)*

## 6. Pain Points
* **High handling times** for scanning documents.
* **Human error** missing specific required documents in a sea of PDFs.
* **Lack of prioritization** (a simple delay cannot be distinguished from an imminent foreclosure or severe catastrophe).
* **Poor auditability**.

## 7. Functional Requirements
* The system shall ingest PDF, PNG, and JPG files.
* The system shall classify document types (e.g., Hardship Letter, Pay Stub).
* The system shall extract predefined fields (Borrower Name, Loan Number, Income, Hardship Reason).
* The system shall assess packet completeness.
* The system shall generate a Priority Score.
* The system shall produce an Audit Trail of automated findings.

## 8. Non-Functional Requirements
* **Auditability**: Every AI action must log a timestamped event.
* **Explainability**: Rules driving the priority score must be visible to the user.
* **Performance**: Processing 5 documents should take <10 seconds.
* **Graceful Degradation**: If OCR fails, a manual review flag should be thrown rather than crashing the workflow.

## 9. Business Rules
* **Completeness**: A valid packet must contain at minimum: a Hardship letter, Income Proof, Mortgage Statement, and ID. Missing any of these deducts from the completeness score.
* **Priority Escalation**: Unpaid balance > $5,000, severe hardships (job loss, disaster, medical), or severe document gaps raise the priority bracket.

## 10. User Stories with Acceptance Criteria
1. **As a loss mitigation analyst, I want missing documents flagged automatically so I can reduce rework.**
   - *AC:* The Case Review dashboard prominently displays a red alert box detailing exactly which required documents (e.g., Pay Stub) were absent. 
2. **As an operations manager, I want high-risk cases prioritized so the team can meet SLAs.**
   - *AC:* The Case Queue defaults to pushing 'High Priority' tagged cases to the top, accompanied by a visual indicator.
3. **As a QC analyst, I want an audit trail so I can review why the system made a recommendation.**
   - *AC:* The Case Review page includes an 'Audit Trail' section timestamping every classification and extraction event.
4. **As an intake coordinator, I want to quickly upload multiple documents to a single case file.**
   - *AC:* The sidebar includes a multi-file uploader that packages UI components under a single `case_id`.
5. **As a business analyst, I want a dashboard of operations KPIs.**
   - *AC:* The Dashboard tab shows Total Cases, High Priority Counts, Average Completeness, and AI Confidence metrics.

## 11. KPIs / Success Metrics
* **Reduction in Intake Handling Time (AHT)** (Target: 60% reduction).
* **Missing Document Catch Rate** (Target: >95% accuracy).
* **Analyst Throughput** (Target: Increase of 150%).

## 12. Risks and Assumptions
* **Assumption**: Most documents are digitally native PDFs. 
* **Risk**: Low quality scanned documents will yield low OCR confidence, prompting more manual reviews. Mitigation: Ensure the UI clearly highlights 'low confidence' so the human remains in the loop.

## 13. Business Model Canvas
- **Customer Segments**: Mortgage Servicers, Loss Mitigation Ops.
- **Value Proposition**: Reduce intake triage time by 60%, drastically lower risk of delayed process, immediate actioning of high-risk accounts.
- **Key Activities**: Document parsing, data extraction, rules engineering.
- **Key Resources**: AI parsers, Python backend, rule engine.
- **Cost Structure**: Server hosting, optional LLM API costs.
- **Benefits / Outcomes**: Faster decisions for borrowers, massive OpEx reduction.

## 14. UAT Scenarios
- **Scenario A**: Upload a perfect packet. *Expected*: Completeness = 100, Action = "Proceed to full review."
- **Scenario B**: Upload without a Hardship Letter. *Expected*: Score drops, Action = "Request Hardship Explanation."
- **Scenario C**: Upload packet with Job Loss keywords. *Expected*: Priority Bucket pushed to 'High'.
