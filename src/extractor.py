import re
from typing import Dict, Any

def extract_fields(text: str, doc_type: str) -> tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Extracts structured fields from document text using regex and heuristics.
    Returns:
       fields: Dict of raw primitive values
       evidence: Dict tracking the extracted string chunk and confidence for UI display
    """
    fields = {}
    evidence = {}
    
    # regex patterns for values
    patterns = {
        'borrower_name': r"(?i)(?:Name|Borrower):\s*([a-zA-Z\s\.]+)",
        'loan_number': r"(?i)(?:Loan\s*(?:Number|#|No\.?)):\s*([A-Za-z0-9\-]+)",
        'property_address': r"(?i)(?:Property\s*Address|Address):\s*([0-9]+\s+[A-Za-z\s]+(?:Apt|Unit)?\s*[0-9]*\s*,?\s*[A-Za-z\s]+,?\s*[A-Z]{2}\s*[0-9]{5})",
        'monthly_gross_income': r"(?i)(?:Gross Income|Monthly Income|Pay):\s*\$?\s*([\d,]+\.?\d*)",
        'delinquency_amount': r"(?i)(?:Amount Past Due|Delinquency Amount|Past Due):\s*\$?\s*([\d,]+\.?\d*)"
    }
    
    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            val = match.group(1).strip()
            # Clean numeric strings
            if key in ('delinquency_amount', 'monthly_gross_income'):
                val = val.replace(',', '')
                try:
                    val = float(val)
                except ValueError:
                    val = 0.0
            
            # Additional safety on name
            if key == 'borrower_name':
                if len(val) <= 3 or val.lower().startswith("address"):
                    continue
                    
            fields[key] = val
            
            # Extract a window of text dynamically for evidence logic
            start_idx = max(0, match.start() - 20)
            end_idx = min(len(text), match.end() + 20)
            snippet = text[start_idx:end_idx].replace("\n", " ").strip()
            
            evidence[key] = {
                "value": str(val),
                "snippet": f"...{snippet}...",
                "confidence": 0.95 if doc_type != "Unknown" else 0.65
            }
            
    if doc_type == 'Hardship Letter':
        # Look for keywords to infer hardship
        text_lower = text.lower()
        hardship = ""
        kw_found = ""
        if 'loss' in text_lower and 'job' in text_lower or 'unemployed' in text_lower:
            hardship = 'Job Loss'
            kw_found = 'job' if 'job' in text_lower else 'unemployed'
        elif 'medical' in text_lower or 'hospital' in text_lower or 'illness' in text_lower:
            hardship = 'Medical Hardship'
            kw_found = 'medical' if 'medical' in text_lower else 'illness' if 'illness' in text_lower else 'hospital'
        elif 'divorce' in text_lower or 'separation' in text_lower:
            hardship = 'Divorce'
            kw_found = 'divorce' if 'divorce' in text_lower else 'separation'
        elif 'disaster' in text_lower or 'hurricane' in text_lower or 'flood' in text_lower:
            hardship = 'Natural Disaster'
            kw_found = 'disaster' if 'disaster' in text_lower else 'hurricane' if 'hurricane' in text_lower else 'flood'
        elif 'hours reduced' in text_lower or 'reduction' in text_lower:
            hardship = 'Reduction in Hours'
            kw_found = 'reduction' if 'reduction' in text_lower else 'hours reduced'
        else:
            # Fallback
            first_sentence = re.split(r'[.!?]', text)[0]
            hardship = first_sentence.strip()[:50] + "..." if first_sentence else "Unknown Hardship"
            kw_found = hardship[:10].lower()
            
        fields['hardship_reason'] = hardship
        
        # approximate the text snippet
        idx = text_lower.find(kw_found)
        if idx != -1:
            start_idx = max(0, idx - 30)
            end_idx = min(len(text), idx + 50)
            snippet = text[start_idx:end_idx].replace("\n", " ").strip()
        else:
            snippet = text[:60].replace("\n", " ")
            
        evidence['hardship_reason'] = {
            "value": hardship,
            "snippet": f"...{snippet}...",
            "confidence": 0.85
        }

    return fields, evidence
