# ModiFlow AI — Demo Script & Pitch

## 1. The 90-Second Pitch
**"Good afternoon everyone. We are excited to present ModiFlow AI.** 

**The Problem:** Loan modification intake is currently broken. When a borrower is in distress, they scramble to send in hardship letters, pay stubs, and tax returns. The operations team receives this messy packet and spends upwards of 30 minutes manually opening, reading, typing data, and checking off checklists just to figure out what's missing. That’s 30 minutes of operational delay for every single application, bleeding money and frustrating borrowers in crisis.

**The Solution:** ModiFlow AI is an intake copilot that instantly reads the borrower packet, understands the document types, extracts key data, models case priority, and acts as a digital analyst. 

**The Value:** Instead of opening 6 PDFs to realise a pay stub is missing, ModiFlow tells the analyst immediately: *'This case is missing income proof, but escalate it immediately because the hardship letter cites a medical emergency.'* It cuts intake time from 25 minutes to 10 minutes, saving servicers thousands of hours while keeping humans perfectly in the loop."

---

## 2. The 2-Minute Demo Walkthrough

### Step 1: The Operations Dashboard
*Click on the **Dashboard** Tab.*
> "Here is our Operations Manager view. Right off the bat, we're not flying blind. I can see my total cases, how many are 'High Priority', our average packet completeness, and what documents borrowers are mostly failing to submit. Right now, Bank Statements are our biggest bottleneck."

### Step 2: The Queue & Triage
*Click on the **Case Queue** Tab.*
> "Let's look at the analyst's queue. Usually, it's first-in-first-out, which is dangerous if someone is facing imminent foreclosure. Our system uses a rules-engine on top of the AI extraction to tag priorities. Let's filter by 'High Priority'."

### Step 3: Copilot Case Review
*Click on the **Case Review** Tab. Select an Incomplete / High Priority Case.*
> "I'm going to jump into this case. Notice the UI. The Copilot is front and center. I immediately see the **Recommended Action**, which is *'Request missing income proof'*."
> "Our AI read the ingested documents and determined: The hardship is 'Job Loss', delinquency is high, but the completeness score took a massive hit because they forgot their pay stubs. I didn't have to open a single PDF to know this."

### Step 4: Explainability & Audit Trail
*Scroll down to the Documents and Audit Trail.*
> "Importantly, we aren't a black box. If I want to verify, I can expand the 'Hardship Letter' tab to see the exact text the AI extracted. Below, we have an immutable **Audit Trail** showing exactly when the system classified documents and generated the priority score. For QC analysts, this is gold."

### Step 5: Transparency
*Click on the **Rules & Audit** Tab.*
> "Finally, we maintain strict adherence to business logic. The AI doesn't underwrite. The AI feeds our transparent rules engine. You can see exactly why an application lost completeness points or gained priority points."

### Step 6: Closing
> "With ModiFlow AI, we built an end-to-end framework applying AI safely, saving operational time, and keeping the focus where it belongs: helping the borrower."

---

## 3. Key Talking Points for Judges
* **Business Value**: "We tracked ROI immediately. Saving 15 minutes per case at standard servicer volumes represents millions in OpEx savings."
* **AI Value**: "We used AI where it shines—unstructured data extraction—and kept traditional rule engines for the final 'decision' to maintain compliance and explainability."
* **BA Value**: "This wasn't just a coding exercise. We wrote full user stories, identified stakeholders, and built the specific KPIs our buyers would actually care about looking at."
* **Future Roadmap**: "With more time, we'd add an LLM chat module allowing the analyst to 'chat with the packet', and deep integration into a core banking system."
