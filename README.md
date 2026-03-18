# CaseCompass — Loan Modification Intake Copilot

An AI-powered web application for mortgage servicing and loss mitigation teams, designed to drastically reduce the time it takes to review borrower hardship packets.

## Problem Statement
Loan modification intake is manual, repetitive, and error-prone. Analysts receive messy packets of documents and must manually figure out what documents were received, what is missing, and whether the case is urgent.

## Solution Overview
CaseCompass AI is an intake copilot that automatically:
1. Ingests PDFs and Images.
2. Classifies document types (Hardship Letter, IDs, Bank Statements).
3. Extracts key criteria (Hardship Reason, Delinquency Amount).
4. Assigns completeness and priority risk scores.
5. Recommends the next best action for the analyst.

## Key Features
* **AI Data Extraction**: Uses heuristics and parsing layers to process unstructured documents.
* **Rules Engine**: Transparent scoring system assigning priority and completeness risk.
* **Streamlit UI**: A clean, 5-tab application featuring Dashboards, Case Queues, and a deep-dive Case Review.
* **Synthetic Data Generator**: Comes packed with a 1-click generator to populate the system with 15 realistic demo cases.
* **Audit Trail**: Every automated action logs a timestamped business event for QC.

## Tech Stack
* **Frontend/UI**: Streamlit
* **Data Processing**: Pandas, NumPy
* **Extraction**: PyMuPDF (`fitz`), Regex/Heuristics
* **Database**: SQLite (local `modiflow.db`)

## Installation & Running Locally

1. **Clone the repository**
2. **Setup virtual environment (optional but recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Application**
   ```bash
   streamlit run app.py
   ```

## How to Demo
1. Run `streamlit run app.py`.
2. In the sidebar, click **"🚀 Load Demo Cases"**. This will generate 15 synthetic cases.
3. Explore the **Dashboard** to see the macro-view of operations.
4. Go to **Case Queue** to filter high-priority files.
5. Dive into **Case Review** to see exactly how the AI parsed the documents and made recommendations.

## Future Improvements
* Add Vision Models (GPT-4V / Claude) for complex handwritten hardship letters.
* Introduce an interactive chat-bot directly on the Case Review screen ("Is there proof of disability in this packet?").
* Integrate directly into a Servicing System of Record (e.g., Black Knight/ICE MSP).
